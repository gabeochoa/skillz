#!/usr/bin/env python3
"""Archive visual checkpoints and gate lookdev / perf-parity comparisons.

Pure Python + Pillow + NumPy. A run directory holds numbered checkpoints:

    <run>/c1/*.png  <run>/c2/*.png  ...  <run>/best.json

Run the game's capture command into the next checkpoint (or archive an
existing frames directory), record per-frame luma metrics, compare
against a baseline checkpoint, and in lookdev mode emit a side-by-side
contact sheet for a blind reviewer. In perf-parity mode the comparison
is a hard gate: a performance refactor must reproduce baseline pixels
within --max-mean-abs-diff (mean) and --max-px-diff (worst pixel).

Usage:
    look_checkpoint.py --run-dir /tmp/lookdev/<name> \
        --capture-cmd "<shell command writing PNGs into {out}>" \
        --mode lookdev|perf-parity [--baseline <run>/cB] \
        [--max-mean-abs-diff 0.5] [--max-px-diff 2.0]
    look_checkpoint.py --frames DIR --run-dir RUN --promote
    look_checkpoint.py --frames DIR --baseline DIR --no-archive \
        --mode perf-parity

Exit codes: 0 = pass / archived, 1 = perf-parity gate failed, 2 = bad input.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_luma(path):
    with Image.open(path) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.float64)
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2], rgb


def frame_metrics(path):
    luma, _ = load_luma(path)
    return {
        "file": os.path.basename(path),
        "width": int(luma.shape[1]),
        "height": int(luma.shape[0]),
        "mean_luma": round(float(luma.mean()), 3),
        "p5_luma": round(float(np.percentile(luma, 5)), 2),
        "p50_luma": round(float(np.percentile(luma, 50)), 2),
        "p95_luma": round(float(np.percentile(luma, 95)), 2),
        "p1_luma": round(float(np.percentile(luma, 1)), 2),
        "p99_luma": round(float(np.percentile(luma, 99)), 2),
        "crushed_frac": round(float((luma < 12).mean()), 5),
        "blown_frac": round(float((luma > 242).mean()), 5),
    }


def ssim_global(a, b):
    """Single-window SSIM on luma. Reported as a drift metric."""
    mu_a, mu_b = a.mean(), b.mean()
    var_a, var_b = a.var(), b.var()
    cov = float(((a - mu_a) * (b - mu_b)).mean())
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    num = (2 * mu_a * mu_b + c1) * (2 * cov + c2)
    den = (mu_a ** 2 + mu_b ** 2 + c1) * (var_a + var_b + c2)
    return float(num / den) if den else 1.0


def compare_pair(base_path, cur_path, tol):
    base_luma, base_rgb = load_luma(base_path)
    cur_luma, cur_rgb = load_luma(cur_path)
    if base_rgb.shape != cur_rgb.shape:
        return {"file": os.path.basename(cur_path), "error": "size mismatch "
                f"{base_rgb.shape[1]}x{base_rgb.shape[0]} vs "
                f"{cur_rgb.shape[1]}x{cur_rgb.shape[0]}"}
    diff = np.abs(base_rgb - cur_rgb)
    per_pixel = diff.max(axis=2)
    changed = (per_pixel > tol)
    return {
        "file": os.path.basename(cur_path),
        "mean_abs_diff": round(float(diff.mean()), 4),
        "p99_abs_diff": round(float(np.percentile(per_pixel, 99)), 3),
        "max_diff": int(diff.max()),
        "diff_frac": round(float(changed.mean()), 6),
        "ssim": round(ssim_global(base_luma, cur_luma), 6),
        "mean_luma_delta": round(float(cur_luma.mean() - base_luma.mean()), 3),
    }


def list_frames(directory):
    if not os.path.isdir(directory):
        return []
    return sorted(f for f in os.listdir(directory) if f.lower().endswith(".png"))


def next_checkpoint(run_dir):
    os.makedirs(run_dir, exist_ok=True)
    n = 1
    while os.path.isdir(os.path.join(run_dir, f"c{n}")):
        n += 1
    return n


def baseline_dir(args):
    if args.baseline:
        return args.baseline
    pointer = os.path.join(args.out, "best.json") if args.out else None
    if pointer and os.path.isfile(pointer):
        with open(pointer, encoding="utf-8") as f:
            best = json.load(f).get("checkpoint")
        if best:
            return os.path.join(args.out, best)
    return None


def git_head():
    try:
        proc = subprocess.run(["git", "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=5)
        return proc.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def contact_sheet(pairs, out_path, cell_w=480):
    """pairs: [(label, baseline_path_or_None, current_path)]."""
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    rows = []
    for label, base_path, cur_path in pairs:
        cells = []
        for path, tag in ((base_path, "best"), (cur_path, "current")):
            if path is None:
                continue
            with Image.open(path) as im:
                im = im.convert("RGB")
                scale = cell_w / im.width
                cell = im.resize((cell_w, max(1, int(im.height * scale))))
            bar = Image.new("RGB", (cell_w, 22), (24, 24, 24))
            ImageDraw.Draw(bar).text((6, 4), f"{label} [{tag}]",
                                     fill=(240, 240, 240), font=font)
            stacked = Image.new("RGB", (cell_w, cell.height + 22))
            stacked.paste(bar, (0, 0))
            stacked.paste(cell, (0, 22))
            cells.append(stacked)
        if cells:
            h = max(c.height for c in cells)
            row = Image.new("RGB", (cell_w * len(cells), h), (0, 0, 0))
            for i, c in enumerate(cells):
                row.paste(c, (i * cell_w, 0))
            rows.append(row)
    if not rows:
        return None
    sheet = Image.new("RGB", (max(r.width for r in rows),
                              sum(r.height for r in rows)), (0, 0, 0))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(out_path)
    return out_path


def diff_heatmap(pairs, out_path, cell_w=480):
    """Amplified 10x per-frame abs-diff heatmaps, stacked."""
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    rows = []
    for label, base_path, cur_path in pairs:
        if base_path is None:
            continue
        with Image.open(base_path) as a, Image.open(cur_path) as b:
            aa = np.asarray(a.convert("RGB"), dtype=np.float64)
            bb = np.asarray(b.convert("RGB"), dtype=np.float64)
        if aa.shape != bb.shape:
            continue
        heat = np.clip(np.abs(aa - bb) * 10, 0, 255).astype(np.uint8)
        im = Image.fromarray(heat)
        scale = cell_w / im.width
        cell = im.resize((cell_w, max(1, int(im.height * scale))))
        bar = Image.new("RGB", (cell_w, 22), (24, 24, 24))
        ImageDraw.Draw(bar).text((6, 4), f"{label} [10x diff]",
                                 fill=(240, 240, 240), font=font)
        stacked = Image.new("RGB", (cell_w, cell.height + 22))
        stacked.paste(bar, (0, 0))
        stacked.paste(cell, (0, 22))
        rows.append(stacked)
    if not rows:
        return None
    sheet = Image.new("RGB", (cell_w, sum(r.height for r in rows)),
                      (0, 0, 0))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(out_path)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--frames", help="directory of PNG frames to archive")
    ap.add_argument("--out", "--run-dir", dest="out",
                    help="run directory holding cN checkpoints")
    ap.add_argument("--capture-cmd",
                    help="command to run first; {out} is the checkpoint "
                         "dir, {frames} the --frames dir")
    ap.add_argument("--mode", choices=("lookdev", "perf-parity"),
                    default="lookdev")
    ap.add_argument("--baseline", help="baseline frames dir (default: best)")
    ap.add_argument("--no-archive", action="store_true",
                    help="compare only; do not write a new checkpoint")
    ap.add_argument("--promote", action="store_true",
                    help="mark the archived checkpoint as best-so-far")
    ap.add_argument("--max-mean-abs-diff", type=float, default=0.5,
                    help="perf-parity: allowed mean abs RGB diff (0-255)")
    ap.add_argument("--max-px-diff", type=float, default=2.0,
                    help="perf-parity: allowed worst-pixel abs diff")
    ap.add_argument("--tol", type=int, default=0,
                    help="per-channel diff above which a pixel counts "
                         "changed (for diff_frac reporting)")
    ap.add_argument("--max-diff-frac", type=float, default=1.0,
                    help="optional extra gate: changed-pixel fraction")
    ap.add_argument("--min-ssim", type=float, default=0.0,
                    help="optional extra gate: minimum global SSIM")
    ap.add_argument("--json", action="store_true", help="print JSON report")
    args = ap.parse_args(argv)

    if not args.no_archive and not args.out:
        print("error: --run-dir is required unless --no-archive",
              file=sys.stderr)
        return 2
    if args.no_archive and not args.frames:
        print("error: --no-archive requires --frames", file=sys.stderr)
        return 2
    if not args.frames and not args.capture_cmd:
        print("error: give --frames or --capture-cmd", file=sys.stderr)
        return 2

    base = baseline_dir(args)
    checkpoint = None
    work_dir = args.frames
    if not args.no_archive:
        n = next_checkpoint(args.out)
        checkpoint = f"c{n}"
        work_dir = os.path.join(args.out, checkpoint)
        os.makedirs(work_dir)
    if args.capture_cmd:
        out_dir = work_dir if checkpoint else args.frames
        cmd = args.capture_cmd.replace("{out}", out_dir) \
            .replace("{frames}", args.frames or out_dir)
        os.makedirs(out_dir, exist_ok=True)
        proc = subprocess.run(cmd, shell=True)
        if proc.returncode != 0:
            print(f"error: capture command failed ({proc.returncode}): {cmd}",
                  file=sys.stderr)
            return 2
    names = list_frames(work_dir if checkpoint and not args.frames
                        else args.frames)
    if not names:
        print("error: no PNG frames captured", file=sys.stderr)
        return 2
    if checkpoint and args.frames:
        for name in names:
            shutil.copy2(os.path.join(args.frames, name),
                         os.path.join(work_dir, name))

    report = {"mode": args.mode, "frames": names, "baseline": base,
              "checkpoint": checkpoint, "git_head": git_head(),
              "metrics": [], "comparisons": [], "failures": []}
    for name in names:
        report["metrics"].append(frame_metrics(os.path.join(work_dir, name)))

    if base:
        base_names = set(list_frames(base))
        for name in names:
            if name not in base_names:
                report["comparisons"].append(
                    {"file": name, "error": "no baseline frame"})
                if args.mode == "perf-parity":
                    report["failures"].append(f"{name}: no baseline frame")
                continue
            cmp_ = compare_pair(os.path.join(base, name),
                                os.path.join(work_dir, name), args.tol)
            report["comparisons"].append(cmp_)
            if args.mode == "perf-parity":
                if "error" in cmp_:
                    report["failures"].append(f"{name}: {cmp_['error']}")
                else:
                    if cmp_["mean_abs_diff"] > args.max_mean_abs_diff:
                        report["failures"].append(
                            f"{name}: mean abs diff "
                            f"{cmp_['mean_abs_diff']} > "
                            f"{args.max_mean_abs_diff}")
                    if cmp_["max_diff"] > args.max_px_diff:
                        report["failures"].append(
                            f"{name}: max pixel diff {cmp_['max_diff']} "
                            f"> {args.max_px_diff}")
                    if cmp_["diff_frac"] > args.max_diff_frac:
                        report["failures"].append(
                            f"{name}: {cmp_['diff_frac']:.4%} pixels "
                            f"differ (> {args.max_diff_frac:.4%})")
                    if cmp_["ssim"] < args.min_ssim:
                        report["failures"].append(
                            f"{name}: SSIM {cmp_['ssim']:.4f} "
                            f"< {args.min_ssim}")
        for name in sorted(base_names - set(names)):
            if args.mode == "perf-parity":
                report["failures"].append(f"{name}: missing from current")

    pairs = []
    for name in names:
        b = os.path.join(base, name) if base and \
            os.path.isfile(os.path.join(base, name)) else None
        pairs.append((name, b, os.path.join(work_dir, name)))
    if checkpoint:
        if base:
            sheet = contact_sheet(pairs, os.path.join(
                args.out, f"compare_{checkpoint}_vs_base.png"))
        else:
            sheet = contact_sheet(pairs, os.path.join(
                args.out, f"sheet_{checkpoint}.png"))
        report["sheet"] = sheet
        if args.mode == "perf-parity" and base:
            report["heatmap"] = diff_heatmap(pairs, os.path.join(
                args.out, f"diff_{checkpoint}.png"))

    if args.promote and checkpoint:
        with open(os.path.join(args.out, "best.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"checkpoint": checkpoint}, f, indent=1)
        report["promoted"] = checkpoint

    report["verdict"] = ("fail" if report["failures"] else
                         "pass" if args.mode == "perf-parity"
                         else "archived")
    if checkpoint:
        for fname in ("checkpoint.json", "metrics.json"):
            with open(os.path.join(work_dir, fname), "w",
                      encoding="utf-8") as f:
                json.dump(report, f, indent=1)

    if args.json:
        print(json.dumps(report, indent=1))
    else:
        where = checkpoint or "(compare only)"
        print(f"checkpoint {where}: {len(names)} frame(s), mode {args.mode}")
        for m in report["metrics"]:
            print(f"  {m['file']}: luma {m['mean_luma']:.1f} "
                  f"crushed {m['crushed_frac']:.2%} blown {m['blown_frac']:.2%}")
        for c in report["comparisons"]:
            if "error" in c:
                print(f"  vs best {c['file']}: {c['error']}")
            else:
                print(f"  vs best {c['file']}: mean {c['mean_abs_diff']} "
                      f"p99 {c['p99_abs_diff']} max {c['max_diff']} "
                      f"SSIM {c['ssim']:.4f}")
        if report.get("sheet"):
            print(f"  contact sheet: {report['sheet']}")
        if report.get("heatmap"):
            print(f"  diff heatmap: {report['heatmap']}")
        for fail in report["failures"]:
            print(f"FAIL: {fail}")
        print("PASS" if not report["failures"] else "GATE FAILED")
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
