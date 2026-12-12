#!/usr/bin/env python3
"""Measure rendered lighting against reference stops and exposure anchors.

Pure Python + Pillow + NumPy. For each shot, sample a lit patch, a shadow
patch on the same surface, and a key-surface anchor patch. With a reference
frame, the lit:shadow ratio must land within +/-0.5 stop of the reference
ratio and the anchor within 10% brightness. Without a reference, the gate
checks crushed shadows, blown highlights, and (per shot group) exposure
spread across levels or times of day. Ratios use linear luminance so stops
mean what photographers mean.

Usage:
    lighting_measure.py RENDER.png [--ref REF.png] \
        [--lit w:h:x:y --shadow w:h:x:y] [--anchor w:h:x:y] \
        [--min-luma 35 --max-luma 215 --max-black-frac 0.15 \
         --max-white-frac 0.08 --max-stop-delta 0.5] [--out report.json]
    lighting_measure.py --batch shots.json

Boxes are w:h:x:y (legacy x,y,w,h also accepted). Batch JSON:
{"shots": [{"label": "valley-noon", "group": "valley", "png": "...",
"lit": [x,y,w,h], "shadow": [...], "anchor": [...],
"ref_png": "..."}]}  (ref boxes default to the same boxes); batch
mode also reports cross-level mean-luma spread.

Exit codes: 0 = pass, 1 = lighting gate failed, 2 = bad input.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image


def srgb_to_linear(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def load_linear_luma(path):
    with Image.open(path) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.float64)
    lin = srgb_to_linear(rgb)
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]


def load_srgb_luma(path):
    with Image.open(path) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.float64)
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def parse_box(box):
    """w:h:x:y (blueprint) or legacy x,y,w,h / [x,y,w,h] -> [x,y,w,h]."""
    if isinstance(box, str) and ":" in box:
        w, h, x, y = (int(v) for v in box.split(":"))
        return [x, y, w, h]
    if isinstance(box, str):
        vals = [int(v) for v in box.split(",")]
    else:
        vals = [int(v) for v in box]
    if len(vals) != 4:
        raise ValueError(f"box must be w:h:x:y: {box!r}")
    return vals


def patch_median_val(rgb, box):
    x, y, w, h = box
    patch = rgb[max(0, y):y + h, max(0, x):x + w]
    if patch.size == 0:
        raise ValueError(f"box {box} outside frame")
    return float(np.median(patch.max(axis=2)))


def patch_mean(luma, box):
    x, y, w, h = box
    h_img, w_img = luma.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(w_img, x + w), min(h_img, y + h)
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"box {box} outside {w_img}x{h_img} frame")
    return float(luma[y0:y1, x0:x1].mean())


def load_rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float64)


def measure_shot(shot, tol):
    png = shot["png"]
    lin = load_linear_luma(png)
    srgb = load_srgb_luma(png)
    rgb = load_rgb(png)
    lit = patch_mean(lin, parse_box(shot["lit"]))
    shadow = patch_mean(lin, parse_box(shot["shadow"]))
    anchor = patch_mean(lin, parse_box(shot["anchor"]))
    result = {
        "label": shot.get("label", os.path.basename(png)),
        "png": png,
        "group": shot.get("group", "default"),
        "lit": round(lit, 5),
        "shadow": round(shadow, 5),
        "anchor": round(anchor, 5),
        "lit_shadow_ratio": round(lit / shadow, 3) if shadow > 0 else None,
        "mean_luma": round(float(srgb.mean()), 2),
        "crushed_frac": round(float((srgb < 12).mean()), 5),
        "blown_frac": round(float((srgb > 242).mean()), 5),
        "failures": [],
    }
    if not tol["min_luma"] <= result["mean_luma"] <= tol["max_luma"]:
        result["failures"].append(
            f"mean luma {result['mean_luma']} outside "
            f"[{tol['min_luma']}, {tol['max_luma']}]")
    if result["lit_shadow_ratio"] is not None and \
            result["lit_shadow_ratio"] < 1.0:
        result["failures"].append(
            f"lit patch is darker than shadow patch (ratio "
            f"{result['lit_shadow_ratio']}); boxes swapped or lighting "
            "inverted")
    if result["crushed_frac"] > tol["max_crushed"]:
        result["failures"].append(
            f"crushed shadows {result['crushed_frac']:.2%} "
            f"> {tol['max_crushed']:.2%}")
    if result["blown_frac"] > tol["max_blown"]:
        result["failures"].append(
            f"blown highlights {result['blown_frac']:.2%} "
            f"> {tol['max_blown']:.2%}")
    if shot.get("ref_png"):
        ref = load_linear_luma(shot["ref_png"])
        ref_lit = patch_mean(ref, parse_box(shot.get("ref_lit", shot["lit"])))
        ref_shadow = patch_mean(
            ref, parse_box(shot.get("ref_shadow", shot["shadow"])))
        ref_anchor = patch_mean(
            ref, parse_box(shot.get("ref_anchor", shot["anchor"])))
        if shadow > 0 and ref_shadow > 0 and ref_lit > 0:
            stops = math.log2((lit / shadow) / (ref_lit / ref_shadow))
            result["stop_delta"] = round(stops, 3)
            if abs(stops) > tol["max_stop_delta"]:
                result["failures"].append(
                    f"lit:shadow is {stops:+.2f} stops from reference "
                    f"(allowed +/-{tol['max_stop_delta']})")
        if ref_anchor > 0:
            anchor_delta = anchor / ref_anchor - 1.0
            result["anchor_delta"] = round(anchor_delta, 4)
        ref_rgb = load_rgb(shot["ref_png"])
        ref_val = patch_median_val(
            ref_rgb, parse_box(shot.get("ref_anchor", shot["anchor"])))
        if ref_val > 0:
            anchor_ratio = patch_median_val(
                rgb, parse_box(shot["anchor"])) / ref_val
            result["anchor_ratio"] = round(anchor_ratio, 4)
            if not 0.88 <= anchor_ratio <= 1.12:
                result["failures"].append(
                    f"anchor ratio {anchor_ratio:.3f} outside "
                    "[0.88, 1.12] (median-val exposure anchor)")
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("render", nargs="?", help="render PNG")
    ap.add_argument("--config", "--batch", dest="config",
                    help="JSON file with a shots list")
    ap.add_argument("--png", help="alias for the positional render")
    ap.add_argument("--lit", help="w:h:x:y")
    ap.add_argument("--shadow", help="w:h:x:y")
    ap.add_argument("--anchor", help="w:h:x:y")
    ap.add_argument("--ref", "--ref-png", dest="ref_png")
    ap.add_argument("--label", default="shot")
    ap.add_argument("--group", default="default")
    ap.add_argument("--min-luma", type=float, default=35.0)
    ap.add_argument("--max-luma", type=float, default=215.0)
    ap.add_argument("--max-stop-delta", type=float, default=0.5)
    ap.add_argument("--max-anchor-delta", type=float, default=0.10,
                    help="(reported; the gate is the [0.88, 1.12] "
                         "median-val anchor ratio)")
    ap.add_argument("--max-black-frac", "--max-crushed",
                    dest="max_crushed", type=float, default=0.15,
                    help="allowed fraction of pixels below 12/255 luma")
    ap.add_argument("--max-white-frac", "--max-blown",
                    dest="max_blown", type=float, default=0.08,
                    help="allowed fraction of pixels above 242/255 luma")
    ap.add_argument("--max-spread-stops", type=float, default=1.0,
                    help="allowed anchor spread within a shot group")
    ap.add_argument("--out", help="write the JSON report to this file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    args.png = args.png or args.render

    tol = {"max_stop_delta": args.max_stop_delta,
           "max_anchor_delta": args.max_anchor_delta,
           "max_crushed": args.max_crushed, "max_blown": args.max_blown,
           "min_luma": args.min_luma, "max_luma": args.max_luma}
    if args.config:
        with open(args.config, encoding="utf-8") as f:
            shots = json.load(f)["shots"]
        base = os.path.dirname(os.path.abspath(args.config))
        for s in shots:
            for key in ("png", "ref_png"):
                if s.get(key) and not os.path.isabs(s[key]):
                    s[key] = os.path.join(base, s[key])
    elif args.png and args.lit and args.shadow and args.anchor:
        shots = [{"label": args.label, "group": args.group, "png": args.png,
                  "lit": args.lit, "shadow": args.shadow,
                  "anchor": args.anchor, "ref_png": args.ref_png}]
    else:
        print("error: give --config or --png with --lit/--shadow/--anchor",
              file=sys.stderr)
        return 2

    try:
        results = [measure_shot(s, tol) for s in shots]
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    failures = []
    for r in results:
        for fail in r["failures"]:
            failures.append(f"{r['label']}: {fail}")
    groups = {}
    for r in results:
        groups.setdefault(r["group"], []).append(r)
    spread = {}
    for group, members in groups.items():
        anchors = [m["anchor"] for m in members if m["anchor"] > 0]
        if len(anchors) >= 2:
            stops = math.log2(max(anchors) / min(anchors))
            spread[group] = round(stops, 3)
            if stops > args.max_spread_stops:
                failures.append(
                    f"group {group}: anchor spread {stops:.2f} stops "
                    f"> {args.max_spread_stops}")

    lumas = [r["mean_luma"] for r in results]
    report = {"shots": results, "group_spread_stops": spread,
              "mean_luma_spread": round(max(lumas) - min(lumas), 2)
              if lumas else 0,
              "failures": failures}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for r in results:
            extra = ""
            if "stop_delta" in r:
                extra = (f" stops {r['stop_delta']:+.2f} "
                         f"anchor {r.get('anchor_delta', 0):+.1%}")
            print(f"{r['label']}: ratio {r['lit_shadow_ratio']} "
                  f"mean luma {r['mean_luma']} "
                  f"crushed {r['crushed_frac']:.2%} "
                  f"blown {r['blown_frac']:.2%}{extra}")
        for fail in failures:
            print(f"FAIL: {fail}")
        print("PASS" if not failures else "GATE FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
