#!/usr/bin/env python3
"""Compute per-channel albedo gains from rendered-vs-reference patches.

Pure Python + Pillow + NumPy. A photo's sRGB values are never an
albedo: live lighting and post multiply whatever you author. So
measure the rendered frame under its real shaders, compare each
surface patch against its reference target relative to an exposure
anchor, and output the RGB multiplier for the material. Statistics are
trimmed (dstats), sky pixels are filtered, bark patches get an Otsu
two-cluster split, and an optional probe render (albedo x1.5) solves
the affine sheen model pixel = g*D + S so specular floors do not
poison the gain.

Usage:
    colour_gain_match.py --render RENDER.png --ref REF.png \
        --spec patches.json [--probe PROBE_1_5X.png --probe-k 1.5] \
        [--overlay out_patches.png] [--out out.json]

patches.json:
    {"anchor": "w:h:x:y",
     "parts": {"bark_pine": {"kind": "bark",
                             "ref": ["line:x0,y0,x1,y1"],
                             "render": ["w:h:x:y"]},
               "foliage_pine": {"kind": "foliage",
                                "ref": ["w:h:x:y"],
                                "render": ["w:h:x:y"]}}}

Box samples are "w:h:x:y"; line samples are 3px centerlines
"line:x0,y0,x1,y1" inset 4% from the ends. Gates per kind: bark
(hue <= 15deg, |ds| <= 0.15, |val_ratio-1| <= 0.50), foliage/general
(12deg, 0.15, 0.50); AIM (close) is (8/6deg, 0.06, 0.20). Hue is
ignored when either saturation is < 0.08. Gains are clamped
proportionally into [0.2, 4.0].

Legacy flags --patch/--anchor-render/--anchor-target/--line are still
accepted and translated into a spec.

Exit codes: 0 = all patches inside GATE, 1 = a patch outside GATE,
2 = bad input.
"""
import argparse
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GATE = {"bark": (15.0, 0.15, 0.50), "foliage": (12.0, 0.15, 0.50),
        "general": (12.0, 0.15, 0.50)}
AIM = {"bark": (8.0, 0.06, 0.20), "foliage": (6.0, 0.06, 0.20),
       "general": (6.0, 0.06, 0.20)}


def srgb_to_linear(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def lin1(v255):
    v = v255 / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def load_rgb01(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float64) / 255.0


def rgb_to_hsv(rgb):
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


def parse_box(text):
    """w:h:x:y -> (x, y, w, h). Legacy x,y,w,h also accepted."""
    text = text.strip()
    if ":" in text:
        w, h, x, y = (int(v) for v in text.split(":"))
        return x, y, w, h
    x, y, w, h = (int(v) for v in text.split(","))
    return x, y, w, h


def sample_pixels(rgb, sampler):
    """Return (N,3) sRGB 0..1 pixels for a box or line sampler."""
    h_img, w_img = rgb.shape[:2]
    if sampler.startswith("line:"):
        x0, y0, x1, y1 = (int(v) for v in sampler[5:].split(","))
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) + 1
        t = np.linspace(0.04, 0.96, steps)
        xs = np.clip(np.round(x0 + (x1 - x0) * t).astype(int),
                     0, w_img - 1)
        ys = np.clip(np.round(y0 + (y1 - y0) * t).astype(int),
                     0, h_img - 1)
        pts = []
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            pts.append(rgb[np.clip(ys + dy, 0, h_img - 1),
                           np.clip(xs + dx, 0, w_img - 1)])
        return np.vstack(pts)
    x, y, w, h = parse_box(sampler)
    patch = rgb[max(0, y):y + h, max(0, x):x + w]
    if patch.size == 0:
        raise ValueError(f"box {sampler} outside frame")
    return patch.reshape(-1, 3)


def sky_mask(px):
    mx = px.max(axis=1)
    mn = px.min(axis=1)
    return ((px[:, 2] > px[:, 0] + 0.08) & (mx > 0.55)) | (mn > 0.85)


def otsu_keep_bark(px):
    """64-bin Otsu split on luminance; keep the bark-like cluster."""
    luma = 0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]
    hist, edges = np.histogram(luma, bins=64, range=(0, 1))
    if hist.sum() == 0:
        return px
    centers = (edges[:-1] + edges[1:]) / 2
    weight = np.cumsum(hist)
    total = weight[-1]
    mean = np.cumsum(hist * centers)
    with np.errstate(invalid="ignore", divide="ignore"):
        between = (mean[-1] * weight - total * mean) ** 2 / \
            (weight * (total - weight))
    between[~np.isfinite(between)] = 0
    thresh = centers[int(np.argmax(between))]
    hue, sat, _ = rgb_to_hsv(px)
    best = None
    for cand in (px[luma <= thresh], px[luma > thresh]):
        if len(cand) < max(8, 0.05 * len(px)):
            continue
        ch, cs, _ = rgb_to_hsv(cand)
        m = cs >= 0.08
        med_hue = float(np.median(ch[m])) if m.any() else 0.0
        barklike = 10 <= med_hue <= 50
        score = (barklike, len(cand))
        if best is None or score > best[0]:
            best = (score, cand)
    return best[1] if best else px


def dstats(px, kind):
    """Trimmed stats: circular hue, median S/V, trimmed linear mean."""
    sky = sky_mask(px)
    sky_share = float(sky.mean()) if len(px) else 0.0
    px = px[~sky]
    if kind == "bark" and len(px) >= 32:
        px = otsu_keep_bark(px)
    if len(px) == 0:
        raise ValueError("patch has no usable pixels after sky filter")
    hue, sat, val = rgb_to_hsv(px)
    m = (sat >= 0.08) & (val >= 0.10)
    if m.any():
        ang = np.radians(hue[m])
        circ = math.degrees(math.atan2(float(np.sin(ang).mean()),
                                       float(np.cos(ang).mean()))) % 360
        med_hue = float(np.median(hue[m]))
    else:
        circ, med_hue = 0.0, 0.0
    luma = 0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]
    lo, hi = np.percentile(luma, [25, 75])
    keep = (luma >= lo) & (luma <= hi)
    lin = srgb_to_linear(px[keep] * 255.0).mean(axis=0)
    return {
        "hue_circ": circ, "hue_med": med_hue,
        "sat": float(np.median(sat)), "val": float(np.median(val)),
        "lin": lin, "sky_share": sky_share, "pixels": int(len(px)),
    }


def hue_delta(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def clamp_gain(gain):
    gain = gain.copy()
    if gain.max() > 4.0:
        gain *= 4.0 / gain.max()
    if gain.min() < 0.2:
        gain *= 0.2 / gain.min()
    if gain.max() > 4.0:
        gain *= 4.0 / gain.max()
    return gain


def anchor_median_val(rgb, anchor):
    if not anchor:
        return float(np.median(rgb.max(axis=2)))
    px = sample_pixels(rgb, anchor)
    return float(np.median(px.max(axis=1)))


def draw_overlay(render_rgb, ref_rgb, parts, out_path):
    """Numbered patch boxes on render|ref plus 4x crops below."""
    try:
        font = ImageFont.load_default(size=16)
    except TypeError:
        font = ImageFont.load_default()
    panels = []
    crops = []
    for rgb, side in ((render_rgb, "render"), (ref_rgb, "ref")):
        im = Image.fromarray((rgb * 255).astype(np.uint8))
        scale = 512 / max(im.height, 1)
        im = im.resize((max(1, int(im.width * scale)), 512))
        draw = ImageDraw.Draw(im)
        for idx, (name, part) in enumerate(parts.items()):
            for sampler in part.get(side, []):
                if sampler.startswith("line:"):
                    x0, y0, x1, y1 = (int(v) for v in
                                      sampler[5:].split(","))
                    draw.line([x0 * scale, y0 * scale, x1 * scale,
                               y1 * scale], fill=(255, 60, 60), width=2)
                    draw.text((x0 * scale + 3, y0 * scale + 3), str(idx),
                              fill=(255, 60, 60), font=font)
                else:
                    x, y, w, h = parse_box(sampler)
                    draw.rectangle([x * scale, y * scale,
                                    (x + w) * scale, (y + h) * scale],
                                   outline=(255, 60, 60), width=2)
                    draw.text((x * scale + 3, y * scale + 3), str(idx),
                              fill=(255, 60, 60), font=font)
                    if side == "render":
                        crop = Image.fromarray(
                            (rgb[max(0, y):y + h, max(0, x):x + w] * 255)
                            .astype(np.uint8))
                        crop = crop.resize(
                            (max(1, crop.width * 4), max(1, crop.height * 4)),
                            Image.NEAREST)
                        crops.append(crop)
        panels.append(im)
    width = sum(p.width for p in panels)
    crop_h = max((c.height for c in crops), default=0)
    sheet = Image.new("RGB", (width, 512 + crop_h), (0, 0, 0))
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0))
        x += p.width
    x = 0
    for c in crops:
        if x + c.width <= width:
            sheet.paste(c, (x, 512))
        x += c.width
    sheet.save(out_path)


def build_spec_from_legacy(args):
    parts = {}
    for spec in args.patch:
        name, r_box, t_box = spec.split(":")
        parts[name] = {"kind": "general",
                       "render": [r_box], "ref": [t_box]}
    for spec in args.line:
        name, r_line, t_line = spec.split(":")
        parts[name] = {"kind": "general",
                       "render": [f"line:{r_line}"],
                       "ref": [f"line:{t_line}"]}
    return {"anchor": args.anchor_render, "parts": parts,
            "_anchor_ref": args.anchor_target}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--render", required=True)
    ap.add_argument("--ref", "--target", dest="ref", required=True)
    ap.add_argument("--spec", help="patches.json")
    ap.add_argument("--probe", help="probe render with albedo x k")
    ap.add_argument("--probe-k", type=float, default=1.5)
    ap.add_argument("--overlay")
    ap.add_argument("--out")
    ap.add_argument("--anchor-render", help="legacy: w:h:x:y")
    ap.add_argument("--anchor-target", help="legacy: w:h:x:y")
    ap.add_argument("--patch", action="append", default=[],
                    help="legacy name:render_box:ref_box")
    ap.add_argument("--line", action="append", default=[],
                    help="legacy name:render_line:ref_line")
    ap.add_argument("--fail-outside", default="",
                    help="legacy extra gain range gate lo,hi")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.spec:
        with open(args.spec, encoding="utf-8") as f:
            spec = json.load(f)
    elif args.patch or args.line:
        if not args.anchor_render or not args.anchor_target:
            print("error: legacy mode needs --anchor-render/--anchor-target",
                  file=sys.stderr)
            return 2
        spec = build_spec_from_legacy(args)
    else:
        print("error: give --spec or legacy --patch/--line",
              file=sys.stderr)
        return 2

    try:
        render_rgb = load_rgb01(args.render)
        ref_rgb = load_rgb01(args.ref)
        probe_rgb = load_rgb01(args.probe) if args.probe else None
        anchor = spec.get("anchor")
        anc_render = anchor_median_val(render_rgb, anchor)
        anc_ref = anchor_median_val(ref_rgb, spec.get("_anchor_ref",
                                                      anchor))
        scale = lin1(255 * anc_render) / max(lin1(255 * anc_ref), 1e-5)

        results, failures = [], []
        for name, part in spec["parts"].items():
            kind = part.get("kind", "general")
            r_px = np.vstack([sample_pixels(render_rgb, s)
                              for s in part["render"]])
            t_px = np.vstack([sample_pixels(ref_rgb, s)
                              for s in part["ref"]])
            cur = dstats(r_px, kind)
            ref = dstats(t_px, kind)
            tgt = ref["lin"] * scale
            warnings = []
            if probe_rgb is not None:
                p_px = np.vstack([sample_pixels(probe_rgb, s)
                                  for s in part["render"]])
                probe = dstats(p_px, kind)
                k = args.probe_k
                D = np.maximum((probe["lin"] - cur["lin"]) / (k - 1), 1e-6)
                S = np.maximum(cur["lin"] - D, 0)
                if (tgt <= 1.05 * S).any():
                    warnings.append(
                        "target at/below specular floor (tgt <= 1.05*S); "
                        "lower specular/ambient before retinting")
                gain = (tgt - S) / D
            else:
                gain = tgt / np.maximum(cur["lin"], 1e-5)
            gain = clamp_gain(gain)
            gate = GATE.get(kind, GATE["general"])
            aim = AIM.get(kind, AIM["general"])
            hd = hue_delta(cur["hue_circ"], ref["hue_circ"]) \
                if min(cur["sat"], ref["sat"]) >= 0.08 else 0.0
            ds = abs(cur["sat"] - ref["sat"])
            tgt_val = ref["val"] * scale ** (1 / 2.4) \
                if scale > 0 else ref["val"]
            val_ratio = cur["val"] / max(tgt_val, 1e-5)
            in_gate = hd <= gate[0] and ds <= gate[1] and \
                abs(val_ratio - 1) <= gate[2]
            in_aim = hd <= aim[0] and ds <= aim[1] and \
                abs(val_ratio - 1) <= aim[2]
            entry = {
                "name": name, "kind": kind,
                "gain_rgb": [round(float(g), 4) for g in gain],
                "hue_delta_deg": round(hd, 2),
                "sat_delta": round(ds, 4),
                "val_ratio": round(float(val_ratio), 4),
                "render": {k: (round(v, 4) if isinstance(v, float)
                               else v) for k, v in cur.items()
                           if k != "lin"},
                "ref": {k: (round(v, 4) if isinstance(v, float) else v)
                        for k, v in ref.items() if k != "lin"},
                "in_gate": bool(in_gate), "in_aim": bool(in_aim),
                "warnings": warnings,
                "relight_instead": bool((gain <= 0.21).any()
                                        or (gain >= 3.9).any()),
            }
            results.append(entry)
            if not in_gate:
                failures.append(
                    f"{name}: outside GATE (hue {hd:.1f}deg, "
                    f"ds {ds:.3f}, val_ratio {val_ratio:.3f}); "
                    f"apply gain {entry['gain_rgb']}")
            if args.fail_outside:
                lo, hi = (float(v)
                          for v in args.fail_outside.split(","))
                if (gain < lo).any() or (gain > hi).any():
                    failures.append(f"{name}: gain outside {lo}-{hi}")
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = {"anchor_render": round(anc_render, 4),
              "anchor_ref": round(anc_ref, 4),
              "exposure_scale": round(float(scale), 4),
              "parts": results, "failures": failures}
    if args.overlay:
        draw_overlay(render_rgb, ref_rgb, spec["parts"], args.overlay)
        report["overlay"] = args.overlay
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for r in results:
            state = "AIM" if r["in_aim"] else "GATE" if r["in_gate"] \
                else "FAIL"
            print(f"{r['name']} [{r['kind']}]: gain {r['gain_rgb']} "
                  f"hue {r['hue_delta_deg']}deg ds {r['sat_delta']} "
                  f"val {r['val_ratio']} -> {state}")
            for w in r["warnings"]:
                print(f"  WARN: {w}")
        for fail in failures:
            print(f"FAIL: {fail}")
        print("PASS" if not failures else "GATE FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
