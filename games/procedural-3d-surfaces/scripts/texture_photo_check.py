#!/usr/bin/env python3
"""Compare a rendered texture/surface against a reference or palette.

Pure Python + Pillow + NumPy. Judges whether a procedural surface
(bark, rock, plaster, leather, office wall) matches its target in the
ways a player can see, on a tile texture or close-up crop (not a
whole scene):

  tone        mean Rec.709 luma (tol +/-15), 5/25/50/75/95
              percentiles, near-black and highlight fraction ratios
  bands       per-band saturation over 7 fixed luminance bands
              (bands holding >=3% of pixels in both images)
  verticality gradient direction ratio |dx|/|dy| on a 900x596
              luminance resample (tol +/-0.45)
  scale       2D FFT radial peak bin (19 bins over 3..60 cycles per
              frame width, peak diff <= 1) and orientation peak
              (18 bins over 0..180 deg)

Usage:
    texture_photo_check.py RENDER.png REF.png OUT_DIR [--tol-json f]
    texture_photo_check.py --colour FRAME.png oak|pine|spruce|redwood|aspen|custom \
        [--box x0,y0,x1,y1] [--hue lo,hi --sat lo,hi --val lo,hi]

Writes OUT_DIR/side_by_side.png (760px tall render | 12px gap |
aspect-cropped ref, plus a 2.4x center-crop row) and
OUT_DIR/texture_check.json.

Exit codes: 0 = match within tolerances, 1 = mismatch, 2 = bad args.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BAND_EDGES = [(0, 0.08), (0.08, 0.20), (0.20, 0.35), (0.35, 0.50),
              (0.50, 0.65), (0.65, 0.80), (0.80, 1.01)]
COLOUR_PRESETS = {
    "oak": {"hue": (28, 46), "sat": (0.03, 0.26), "val": None},
    "ash": {"hue": (28, 46), "sat": (0.03, 0.26), "val": None},
    "pine": {"hue": (14, 28), "sat": (0.40, 0.66), "val": None},
    "redwood": {"hue": (10, 22), "sat": (0.45, 0.70), "val": None},
    "spruce": {"hue": None, "sat": (0.00, 0.10), "val": None},
    "aspen": {"hue": None, "sat": (0.00, 0.10), "val": (0.55, 1.00)},
}
DEFAULT_TOL = {"mean_lum": 15.0, "near_black_ratio": (0.4, 2.5),
               "highlight_ratio": (0.3, 3.0), "band_sat": 0.14,
               "verticality": 0.45, "peak_bin": 1, "orient_bin": 1}


def load_rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float64)


def luma(rgb):
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def rgb_to_hsv(rgb):
    rgb = rgb / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    diff = mx - mn
    hue = np.zeros_like(mx)
    mask = diff > 1e-9
    safe = np.where(mask, diff, 1)
    rc = np.where(mask, (mx - r) / safe, 0)
    gc = np.where(mask, (mx - g) / safe, 0)
    bc = np.where(mask, (mx - b) / safe, 0)
    hue = np.where(mask & (mx == r), (bc - gc) % 6, hue)
    hue = np.where(mask & (mx == g), rc - bc + 2, hue)
    hue = np.where(mask & (mx == b), gc - rc + 4, hue)
    sat = np.where(mx > 1e-9, diff / np.where(mx > 1e-9, mx, 1), 0)
    return (hue * 60) % 360, sat, mx


def resample_900x596(lu):
    im = Image.fromarray(np.clip(lu, 0, 255).astype(np.uint8))
    method = Image.BOX if im.width >= 900 else Image.BILINEAR
    return np.asarray(im.resize((900, 596), method), dtype=np.float64)


def fft_peaks(lu900):
    g = lu900 - lu900.mean()
    win = np.outer(np.hanning(596), np.hanning(900))
    power = np.abs(np.fft.fftshift(np.fft.fft2(g * win))) ** 2
    yy, xx = np.mgrid[0:596, 0:900]
    fx = (xx - 450) / 900.0
    fy = (yy - 298) / 596.0
    r = np.sqrt(fx ** 2 + fy ** 2) * 900.0
    band = (r > 3) & (r < 60)
    bins = np.linspace(3, 60, 20)
    radial = []
    for i in range(19):
        m = band & (r >= bins[i]) & (r < bins[i + 1])
        radial.append(float(power[m].mean()) if m.any() else 0.0)
    peak_bin = int(np.argmax(radial))
    angle = (np.degrees(np.arctan2(fy, fx)) % 180)
    orient = []
    for i in range(18):
        m = band & (angle >= i * 10) & (angle < (i + 1) * 10)
        orient.append(float(power[m].sum()) if m.any() else 0.0)
    orient_bin = int(np.argmax(orient))
    period = 900.0 / float(bins[peak_bin] + (bins[1] - bins[0]) / 2)
    return {"peak_bin": peak_bin, "orient_bin": orient_bin,
            "period_px": round(period, 2)}


def analyze(rgb):
    lu = luma(rgb)
    _hue, sat, _val = rgb_to_hsv(rgb)
    lu01 = lu / 255.0
    bands = []
    for lo, hi in BAND_EDGES:
        m = (lu01 >= lo) & (lu01 < hi)
        bands.append({"frac": round(float(m.mean()), 4),
                      "sat": round(float(sat[m].mean()), 4)
                      if m.any() else None})
    lu900 = resample_900x596(lu)
    dx = np.abs(np.diff(lu900, axis=1)).mean()
    dy = np.abs(np.diff(lu900, axis=0)).mean()
    result = {
        "mean_lum": round(float(lu.mean()), 2),
        "percentiles": {f"p{p}": round(float(np.percentile(lu, p)), 1)
                        for p in (5, 25, 50, 75, 95)},
        "near_black_frac": round(float((lu < 12).mean()), 5),
        "highlight_frac": round(float((lu > 204).mean()), 5),
        "bands": bands,
        "verticality": round(float(dx / (dy + 1e-9)), 3),
    }
    result.update(fft_peaks(lu900))
    return result


def frac_ratio(render_frac, ref_frac, lo, hi):
    if ref_frac <= 0:
        return render_frac < 0.01
    return lo <= render_frac / ref_frac <= hi


def compare(render, ref, tol):
    failures = []
    if abs(render["mean_lum"] - ref["mean_lum"]) > tol["mean_lum"]:
        failures.append(
            f"mean luma off by "
            f"{abs(render['mean_lum'] - ref['mean_lum']):.1f} "
            f"(> {tol['mean_lum']})")
    lo, hi = tol["near_black_ratio"]
    if not frac_ratio(render["near_black_frac"], ref["near_black_frac"],
                      lo, hi):
        failures.append(
            f"near-black fraction ratio "
            f"{render['near_black_frac']}/{ref['near_black_frac']} "
            f"outside {lo}-{hi}")
    lo, hi = tol["highlight_ratio"]
    if not frac_ratio(render["highlight_frac"], ref["highlight_frac"],
                      lo, hi):
        failures.append(
            f"highlight fraction ratio "
            f"{render['highlight_frac']}/{ref['highlight_frac']} "
            f"outside {lo}-{hi}")
    for i, (rb, fb) in enumerate(zip(render["bands"], ref["bands"])):
        if rb["frac"] >= 0.03 and fb["frac"] >= 0.03 and \
                rb["sat"] is not None and fb["sat"] is not None and \
                abs(rb["sat"] - fb["sat"]) > tol["band_sat"]:
            failures.append(
                f"luminance band {i} saturation off by "
                f"{abs(rb['sat'] - fb['sat']):.2f} (> {tol['band_sat']})")
    if abs(render["verticality"] - ref["verticality"]) > \
            tol["verticality"]:
        failures.append(
            f"verticality {render['verticality']} vs ref "
            f"{ref['verticality']} (tol +/-{tol['verticality']})")
    if abs(render["peak_bin"] - ref["peak_bin"]) > tol["peak_bin"]:
        failures.append(
            f"FFT radial peak bin {render['peak_bin']} vs ref "
            f"{ref['peak_bin']} (period {render['period_px']}px vs "
            f"{ref['period_px']}px; texture scale mismatch)")
    ob = abs(render["orient_bin"] - ref["orient_bin"])
    ob = min(ob, 18 - ob)
    if ob > tol["orient_bin"]:
        failures.append(
            f"FFT orientation peak bin {render['orient_bin']} vs ref "
            f"{ref['orient_bin']} (grain direction mismatch)")
    return failures


def check_colour(rgb, preset, ranges):
    hue, sat, val = rgb_to_hsv(rgb)
    m = (sat >= 0.08) & (val >= 0.10)
    if m.any():
        ang = np.radians(hue[m])
        med_hue = math.degrees(math.atan2(float(np.sin(ang).mean()),
                                          float(np.cos(ang).mean()))) % 360
    else:
        med_hue = 0.0
    med_sat = float(np.median(sat))
    med_val = float(np.median(val))
    stats = {"hue_deg": round(med_hue, 1), "sat": round(med_sat, 3),
             "val": round(med_val, 3), "preset": preset}
    failures = []
    for key, value in (("hue", med_hue), ("sat", med_sat),
                       ("val", med_val)):
        rng = ranges.get(key)
        if rng is None:
            continue
        if key == "hue" and med_sat < 0.08:
            continue
        if not rng[0] <= value <= rng[1]:
            failures.append(f"{key} {value:.3g} outside "
                            f"[{rng[0]}, {rng[1]}] for {preset}")
    return stats, failures


def write_sheet(render_rgb, ref_rgb, out_path):
    """760px tall render | 12px gap | aspect-cropped ref, 2.4x row."""
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()

    def panel(arr, label, height=760):
        im = Image.fromarray(arr.astype(np.uint8))
        scale = height / im.height
        im = im.resize((max(1, int(im.width * scale)), height))
        bar = Image.new("RGB", (im.width, 24), (24, 24, 24))
        ImageDraw.Draw(bar).text((6, 4), label, fill=(240, 240, 240),
                                 font=font)
        stacked = Image.new("RGB", (im.width, height + 24))
        stacked.paste(bar, (0, 0))
        stacked.paste(im, (0, 24))
        return stacked

    def crop_row(arr, label):
        h, w = arr.shape[:2]
        ch, cw = int(h / 2.4), int(w / 2.4)
        y0, x0 = (h - ch) // 2, (w - cw) // 2
        crop = arr[y0:y0 + ch, x0:x0 + cw]
        return panel(crop, label + " 2.4x", height=380)

    top = [panel(render_rgb, "render")]
    if ref_rgb is not None:
        top.append(Image.new("RGB", (12, 760 + 24), (255, 255, 255)))
        # aspect-crop ref to render's aspect before scaling
        rh, rw = render_rgb.shape[:2]
        fh, fw = ref_rgb.shape[:2]
        target = rw / rh
        if fw / fh > target:
            cw = int(fh * target)
            x0 = (fw - cw) // 2
            ref_c = ref_rgb[:, x0:x0 + cw]
        else:
            ch = int(fw / target)
            y0 = (fh - ch) // 2
            ref_c = ref_rgb[y0:y0 + ch, :]
        top.append(panel(ref_c, "reference"))
    width = sum(p.width for p in top)
    bottom = [crop_row(render_rgb, "render")]
    if ref_rgb is not None:
        bottom.append(Image.new("RGB", (12, 380 + 24), (255, 255, 255)))
        bottom.append(crop_row(ref_rgb, "reference"))
        width = max(width, sum(p.width for p in bottom))
    sheet = Image.new("RGB", (width, 760 + 24 + 380 + 24), (0, 0, 0))
    x = 0
    for p in top:
        sheet.paste(p, (x, 0))
        x += p.width
    x = 0
    for p in bottom:
        sheet.paste(p, (x, 760 + 24))
        x += p.width
    sheet.save(out_path)


def parse_range(text):
    lo, hi = (float(v) for v in text.split(","))
    return (lo, hi)


def main(argv=None):
    # Blueprint form: --colour FRAME.png PRESET -> normalize to
    # FRAME.png --colour PRESET.
    if argv is None:
        argv = sys.argv[1:]
    argv = list(argv)
    if "--colour" in argv:
        i = argv.index("--colour")
        if i + 2 < len(argv) and argv[i + 1].lower().endswith(".png") \
                and argv[i + 2] in list(COLOUR_PRESETS) + ["custom"]:
            frame, preset = argv[i + 1], argv[i + 2]
            argv = [frame, "--colour", preset] + \
                argv[:i] + argv[i + 3:]
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("render", nargs="?")
    ap.add_argument("ref", nargs="?")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--colour", help="palette mode: FRAME is positional "
                    "render; value is the preset name")
    ap.add_argument("--box", help="x0,y0,x1,y1 crop for --colour mode")
    ap.add_argument("--hue", help="lo,hi override")
    ap.add_argument("--sat", help="lo,hi override")
    ap.add_argument("--val", help="lo,hi override")
    ap.add_argument("--tol-json", help="JSON tolerance overrides")
    ap.add_argument("--palette", help="legacy palette JSON bounds file")
    ap.add_argument("--out", help="legacy: sheet PNG path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    tol = dict(DEFAULT_TOL)
    if args.tol_json:
        with open(args.tol_json, encoding="utf-8") as f:
            tol.update(json.load(f))
    if not args.render:
        print("error: give RENDER.png", file=sys.stderr)
        return 2
    try:
        render_rgb = load_rgb(args.render)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.colour or args.palette:
        preset = args.colour or "custom"
        if args.palette:
            with open(args.palette, encoding="utf-8") as f:
                pal = json.load(f)
            ranges = {"hue": tuple(pal["hue_deg"]) if "hue_deg" in pal
                      else None,
                      "sat": tuple(pal["sat"]) if "sat" in pal else None,
                      "val": None}
            if "luma_p50" in pal or "period_px" in pal:
                stats_a = analyze(render_rgb)
                failures = []
                if "luma_p50" in pal and not pal["luma_p50"][0] <= \
                        stats_a["percentiles"]["p50"] <= pal["luma_p50"][1]:
                    failures.append("p50 outside palette")
                if "period_px" in pal and not pal["period_px"][0] <= \
                        stats_a["period_px"] <= pal["period_px"][1]:
                    failures.append("period outside palette")
                stats, cf = check_colour(render_rgb, preset, ranges)
                failures.extend(cf)
                report = {"render": stats_a, "colour": stats,
                          "failures": failures}
                if args.json:
                    print(json.dumps(report, indent=1))
                else:
                    for fail in failures:
                        print(f"FAIL: {fail}")
                    print("PASS" if not failures else "GATE FAILED")
                return 1 if failures else 0
        else:
            ranges = dict(COLOUR_PRESETS.get(preset, {}))
            if preset not in COLOUR_PRESETS and preset != "custom":
                print(f"error: unknown preset {preset}", file=sys.stderr)
                return 2
        if args.hue:
            ranges["hue"] = parse_range(args.hue)
        if args.sat:
            ranges["sat"] = parse_range(args.sat)
        if args.val:
            ranges["val"] = parse_range(args.val)
        crop = render_rgb
        if args.box:
            x0, y0, x1, y1 = (int(v) for v in args.box.split(","))
            crop = render_rgb[y0:y1, x0:x1]
        stats, failures = check_colour(crop, preset, ranges)
        report = {"colour": stats, "ranges": {k: v for k, v in
                                              ranges.items()},
                  "failures": failures}
        if args.json:
            print(json.dumps(report, indent=1))
        else:
            print(f"{preset}: hue {stats['hue_deg']} sat {stats['sat']} "
                  f"val {stats['val']}")
            for fail in failures:
                print(f"FAIL: {fail}")
            print("PASS" if not failures else "GATE FAILED")
        return 1 if failures else 0

    if not args.ref:
        print("error: give REF.png or use --colour", file=sys.stderr)
        return 2
    try:
        ref_rgb = load_rgb(args.ref)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    render = analyze(render_rgb)
    ref = analyze(ref_rgb)
    failures = compare(render, ref, tol)
    out_dir = args.out_dir
    sheet_path = args.out
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        sheet_path = os.path.join(out_dir, "side_by_side.png")
    if sheet_path:
        write_sheet(render_rgb, ref_rgb, sheet_path)
    report = {"render": render, "ref": ref, "failures": failures,
              "sheet": sheet_path}
    if out_dir:
        with open(os.path.join(out_dir, "texture_check.json"), "w",
                  encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        r = render
        print(f"render: mean {r['mean_lum']} p50 "
              f"{r['percentiles']['p50']} vert {r['verticality']} "
              f"peak_bin {r['peak_bin']} period {r['period_px']}px")
        print(f"ref:    mean {ref['mean_lum']} p50 "
              f"{ref['percentiles']['p50']} vert {ref['verticality']} "
              f"peak_bin {ref['peak_bin']} period {ref['period_px']}px")
        for fail in failures:
            print(f"FAIL: {fail}")
        print("PASS" if not failures else "GATE FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
