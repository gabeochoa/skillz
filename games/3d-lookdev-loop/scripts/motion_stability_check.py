#!/usr/bin/env python3
"""Gate a rendered frame sequence for temporal stability defects.

Pure Python + Pillow + NumPy. Tile-based temporal analysis: per-pair
change is measured globally and on a 32x32 tile grid. A one-frame LOD
or impostor pop spikes one tile against its quieter neighbours while a
smooth multi-frame wind gust does not; stalled/duplicated frames and
frozen sequences are caught against the sequence median. A spacetime
strip image makes shimmer, seams, and pops visible at a glance.

Constants: TILE=32 px, GLOBAL_POP=2.0, LOCAL_POP=3.0,
TILE_FLOOR=0.002, STALL=0.25, SEAM_LIMIT=1.5, FROZEN=1e-4,
STATIC_LIMIT=2.5/255. Change values are mean abs RGB diffs in [0, 1].

Usage:
    motion_stability_check.py FRAMES_DIR PATTERN FIRST LAST OUT_DIR \
        [--rows 180,360,540] [--static-box x0,y0,x1,y1] \
        [--seams 12,24] [--expect-static]

PATTERN is a printf-style frame pattern ("f%04d.png") or a glob
("f*.png", sliced FIRST..LAST by sorted order). At least 4 frames are
required; 24+ recommended. Writes OUT_DIR/motion_check.json and
OUT_DIR/spacetime.png.

Exit codes: 0 = stable, 1 = instability found, 2 = bad args.
"""
import argparse
import fnmatch
import json
import os
import sys

import numpy as np
from PIL import Image

TILE = 32
GLOBAL_POP = 2.0
LOCAL_POP = 3.0
TILE_FLOOR = 0.002
STALL = 0.25
SEAM_LIMIT = 1.5
FROZEN = 1e-4
STATIC_LIMIT = 2.5 / 255.0


def load_rgb01(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0


def tile_means(change):
    h, w = change.shape[:2]
    th, tw = h // TILE, w // TILE
    if th == 0 or tw == 0:
        return change.mean(axis=(0, 1))[None, None]
    cropped = change[:th * TILE, :tw * TILE].mean(axis=2)
    return cropped.reshape(th, TILE, tw, TILE).mean(axis=(1, 3))


def spacetime(frames, paths, rows, out_path):
    """Stack 4px-tall scanline strips per frame, 6px dividers."""
    h, w = frames[0].shape[:2]
    rows = [r for r in rows if 0 <= r < h] or [h // 2]
    strips = []
    for r in rows:
        blocks = []
        for rgb in frames:
            strip = (np.clip(rgb[r:r + 1], 0, 1) * 255).astype(np.uint8)
            blocks.append(np.repeat(strip, 4, axis=0))
            blocks.append(np.full((6, w, 3), 40, dtype=np.uint8))
        strips.append(np.vstack(blocks[:-1]))
        strips.append(np.full((10, w, 3), 255, dtype=np.uint8))
    Image.fromarray(np.vstack(strips[:-1])).save(out_path)


def analyze(frames, args):
    failures = []
    changes = []
    means = []
    tiles = []
    for i in range(1, len(frames)):
        change = np.abs(frames[i] - frames[i - 1])
        changes.append(change)
        means.append(float(change.mean()))
        tiles.append(tile_means(change))
    means = np.array(means)
    tiles = np.stack(tiles)  # (pairs, th, tw)
    median = float(np.median(means)) if len(means) else 0.0
    tile_median = np.median(tiles, axis=0)
    active = tile_median > TILE_FLOOR
    ratio = tiles / np.maximum(tile_median, TILE_FLOOR)[None]

    local_pops = []
    still_spikes = []
    global_pops = []
    for i in range(len(means)):
        prev_i = max(i - 1, 0)
        next_i = min(i + 1, len(means) - 1)
        if 0 < i < len(means) - 1:
            quieter = np.minimum(ratio[prev_i], ratio[next_i])
            pop = active & (ratio[i] > LOCAL_POP) & \
                (ratio[i] > 2.0 * quieter)
            if pop.any():
                local_pops.append({
                    "pair": i + 1, "tiles": int(pop.sum()),
                    "max_ratio": round(float(ratio[i][pop].max()), 2)})
            still = (~active) & (tiles[i] > STATIC_LIMIT) & \
                (tiles[i] > 2.0 * np.minimum(tiles[prev_i],
                                             tiles[next_i]))
            if still.any():
                still_spikes.append({
                    "pair": i + 1, "tiles": int(still.sum()),
                    "max_change": round(float(tiles[i][still].max()), 5)})
            g_quieter = min(means[prev_i], means[next_i])
            if median > 0 and means[i] > GLOBAL_POP * median and \
                    means[i] > 2.0 * g_quieter:
                global_pops.append({"pair": i + 1,
                                    "mean": round(float(means[i]), 5)})

    seams = []
    for seam in args.seams:
        i = seam - 1  # pair index producing frame `seam`
        if 0 < i < len(means) - 1:
            neighbor = (means[i - 1] + means[i + 1]) / 2
            if means[i] > SEAM_LIMIT * neighbor:
                seams.append({"seam": seam,
                              "mean": round(float(means[i]), 5),
                              "neighbor_mean": round(float(neighbor), 5)})

    static_max = None
    if args.static_box:
        x0, y0, x1, y1 = args.static_box
        static_max = float(max(c[y0:y1, x0:x1].mean() for c in changes)) \
            if changes else 0.0

    if args.expect_static:
        if median > 5 * FROZEN:
            failures.append(
                f"static sequence moves: median change {median:.5f} "
                f"> {5 * FROZEN:.5f}")
        worst_tile = float(tiles.max()) if tiles.size else 0.0
        if worst_tile > STATIC_LIMIT:
            failures.append(
                f"static tile change {worst_tile:.5f} > "
                f"{STATIC_LIMIT:.5f}")
    else:
        if median < FROZEN:
            failures.append(
                f"frozen sequence: median change {median:.6f} "
                f"< {FROZEN}")
        stalled = [int(i + 1) for i, m in enumerate(means)
                   if m < STALL * median]
        if stalled:
            failures.append(
                f"stalled/duplicated frame(s) at pair(s) {stalled}: "
                f"change < {STALL} x median")
        if local_pops:
            failures.append(f"local tile pop(s): {local_pops}")
        if global_pops:
            failures.append(f"global pop(s): {global_pops}")
        if still_spikes:
            failures.append(f"still-tile spike(s): {still_spikes}")
        if seams:
            failures.append(f"seam pop(s): {seams}")
        if static_max is not None and static_max > STATIC_LIMIT:
            failures.append(
                f"static box change {static_max:.5f} > "
                f"{STATIC_LIMIT:.5f}")

    return {
        "frames": len(frames),
        "pair_means": [round(float(m), 6) for m in means],
        "median_change": round(median, 6),
        "active_tiles": int(active.sum()),
        "local_pops": local_pops,
        "global_pops": global_pops,
        "still_spikes": still_spikes,
        "seams": seams,
        "static_box_max": (round(static_max, 6)
                           if static_max is not None else None),
        "expect_static": bool(args.expect_static),
        "failures": failures,
    }


def resolve_frames(frames_dir, pattern, first, last):
    if "%" in pattern:
        return [os.path.join(frames_dir, pattern % i)
                for i in range(first, last + 1)]
    names = sorted(f for f in os.listdir(frames_dir)
                   if fnmatch.fnmatch(f.lower(), pattern.lower()))
    names = names[first:last + 1] if last >= first else names
    return [os.path.join(frames_dir, n) for n in names]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("frames_dir")
    ap.add_argument("pattern", help='printf pattern "f%%04d.png" or glob')
    ap.add_argument("first", type=int)
    ap.add_argument("last", type=int)
    ap.add_argument("out_dir")
    ap.add_argument("--rows", default="",
                    help="scanline rows for spacetime.png, comma list")
    ap.add_argument("--static-box", help="x0,y0,x1,y1 region that "
                                          "must not move")
    ap.add_argument("--seams", default="",
                    help="frame indices where segments join, comma list")
    ap.add_argument("--expect-static", action="store_true",
                    help="the sequence should be perfectly still")
    args = ap.parse_args(argv)
    args.rows = [int(v) for v in args.rows.split(",") if v.strip()]
    args.seams = [int(v) for v in args.seams.split(",") if v.strip()]
    if args.static_box:
        vals = [int(v) for v in args.static_box.split(",")]
        if len(vals) != 4:
            print("error: --static-box must be x0,y0,x1,y1",
                  file=sys.stderr)
            return 2
        args.static_box = vals

    if not os.path.isdir(args.frames_dir):
        print(f"error: not a directory: {args.frames_dir}",
              file=sys.stderr)
        return 2
    paths = resolve_frames(args.frames_dir, args.pattern,
                           args.first, args.last)
    if len(paths) < 4:
        print("error: need at least 4 frames", file=sys.stderr)
        return 2
    try:
        frames = [load_rgb01(p) for p in paths]
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    shape = frames[0].shape
    if any(f.shape != shape for f in frames):
        print("error: frame shapes differ", file=sys.stderr)
        return 2

    os.makedirs(args.out_dir, exist_ok=True)
    report = analyze(frames, args)
    report["files"] = [os.path.basename(p) for p in paths]
    spacetime_path = os.path.join(args.out_dir, "spacetime.png")
    spacetime(frames, paths, args.rows, spacetime_path)
    report["spacetime"] = spacetime_path
    with open(os.path.join(args.out_dir, "motion_check.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, indent=1)

    print(f"{len(frames)} frames: median change "
          f"{report['median_change']:.5f}, "
          f"local pops {len(report['local_pops'])}, "
          f"global pops {len(report['global_pops'])}, "
          f"seams {len(report['seams'])}")
    for fail in report["failures"]:
        print(f"FAIL: {fail}")
    print("PASS" if not report["failures"] else "GATE FAILED")
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
