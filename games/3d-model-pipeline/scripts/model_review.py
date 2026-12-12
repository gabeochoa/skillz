#!/usr/bin/env python3
"""Render 6-view review sheets for glTF models, with a human scale figure.

Pure Python + Pillow + NumPy (no Blender, no engine). Each model gets a
row of six orthographic views (front, back, left, right, top,
three-quarter) sharing one scale, flat Lambert shading, back faces
culled by winding so inside-out geometry shows as holes. A 1.8 m human
silhouette stands on the ground line in the front and three-quarter
views: wrong-scale props (10x rocks, undersized landmarks) are obvious
at a glance instead of surviving to a playtest.

Usage:
    model_review.py MODEL.gltf [MODEL2.glb ...] --out sheet.png
    model_review.py resources/models_generated/valley --out sheet.png
    model_review.py MODEL.gltf --scale-figure 1.8 --max-tris 5000

Checks (exit 1): floating (min_y > 0.05 m) or buried (min_y < -0.02 m)
geometry, non-finite vertices, triangle budget exceeded, height outside
--height-range. Use --allow-floating for genuinely airborne props and
--embed M for props designed to sink M metres into the ground.

Exit codes: 0 = pass, 1 = check failed, 2 = bad input.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltfutil import GltfError, load_model  # noqa: E402

VIEWS = [("front", 0.0, 0.0), ("back", 180.0, 0.0), ("left", 90.0, 0.0),
         ("right", 270.0, 0.0), ("top", 0.0, 90.0),
         ("three-quarter", 35.0, 25.0)]


def view_matrix(azimuth_deg, elevation_deg):
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    # Camera looks from azimuth around +Y, elevated by el. Build basis:
    # right = normalize(cross(up_ref, fwd)); up = cross(fwd, right).
    fwd = np.array([-math.sin(az) * math.cos(el), -math.sin(el),
                    -math.cos(az) * math.cos(el)])
    up_ref = np.array([0.0, 1.0, 0.0])
    if abs(float(fwd @ up_ref)) > 0.99:
        up_ref = np.array([0.0, 0.0, -1.0])
    right = np.cross(fwd, up_ref)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    return right, up, fwd


def project(tris, right, up, fwd):
    x = tris @ right
    y = tris @ up
    depth = tris @ fwd  # smaller = nearer camera? fwd points into scene
    return x, y, depth


def draw_figure(draw, cx, ground_py, fig_h_px, color=(230, 90, 70)):
    """Simple human silhouette: head circle, torso, legs. fig_h_px tall."""
    if fig_h_px < 8:
        return
    head_r = fig_h_px * 0.07
    head_cy = ground_py - fig_h_px + head_r
    draw.ellipse([cx - head_r, head_cy - head_r, cx + head_r,
                  head_cy + head_r], fill=color)
    shoulder_y = head_cy + head_r * 1.2
    hip_y = ground_py - fig_h_px * 0.48
    half_w = fig_h_px * 0.11
    draw.rectangle([cx - half_w, shoulder_y, cx + half_w, hip_y],
                   fill=color)
    leg_w = fig_h_px * 0.045
    draw.rectangle([cx - half_w, hip_y, cx - half_w + leg_w, ground_py],
                   fill=color)
    draw.rectangle([cx + half_w - leg_w, hip_y, cx + half_w, ground_py],
                   fill=color)


def render_view(model, azimuth, elevation, size, scale, center,
                figure_m, cull=True):
    tris = model["triangles"]
    colors = model["colors"]
    right, up, fwd = view_matrix(azimuth, elevation)
    x, y, depth = project(tris, right, up, fwd)
    tri_depth = depth.mean(axis=1)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    normals = np.cross(e1, e2)
    nlen = np.linalg.norm(normals, axis=1)
    nlen[nlen == 0] = 1.0
    normals = normals / nlen[:, None]
    light = np.array([0.4, 0.8, 0.45])
    light = light / np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(normals @ light, 0.0, 1.0)
    signed_area = ((x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0])
                   - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0]))
    keep = np.ones(len(tris), dtype=bool)
    if cull:
        keep = signed_area > 0
    order = np.argsort(-tri_depth)
    ys = [float(y.min()), float(y.max())]
    if abs(elevation) < 80:
        ys.append(0.0)  # world ground plane through origin
        if figure_m:
            ys.append(float(figure_m * up[1]))
    cx = (float(x.min()) + float(x.max())) / 2
    cy = (min(ys) + max(ys)) / 2
    img = Image.new("RGB", (size, size), (32, 34, 38))
    draw = ImageDraw.Draw(img)
    ground_y = size / 2 + cy * scale if abs(elevation) < 80 else None
    if ground_y is not None and 0 <= ground_y < size:
        draw.line([0, ground_y, size, ground_y], fill=(90, 95, 100))
    px = (x - cx) * scale + size / 2
    py = size / 2 - (y - cy) * scale
    for i in order:
        if not keep[i]:
            continue
        c = colors[i] * shade[i]
        fill = tuple(int(max(0, min(255, v * 255))) for v in c)
        pts = [(float(px[i, k]), float(py[i, k])) for k in range(3)]
        draw.polygon(pts, fill=fill)
    if figure_m and ground_y is not None:
        fig_h = figure_m * scale
        model_h = float(model["bounds_max"][1] - model["bounds_min"][1])
        kept_px = px[keep] if keep.any() else px
        model_right = float(kept_px.max())
        model_w_px = float(kept_px.max() - kept_px.min())
        half_w = max(fig_h * 0.11, 3)
        if figure_m < 4 * model_h:
            # Figure stands right of the model at true scale.
            fx = model_right + 0.15 * model_w_px + half_w
            fx = min(fx, size - half_w - 2)
            draw_figure(draw, fx, ground_y, fig_h)
            draw.text((fx - 14, ground_y - fig_h - 16),
                      f"{figure_m:.1f} m", fill=(230, 120, 100))
        else:
            # Tiny model: inset figure + a true-scale bar so the prop
            # stays legible.
            inset_w, inset_h = int(size * 0.42), int(size * 0.55)
            x0, y0 = size - inset_w - 4, size - inset_h - 4
            draw.rectangle([x0, y0, x0 + inset_w, y0 + inset_h],
                           fill=(24, 24, 24), outline=(120, 120, 120))
            inset_fig_h = inset_h * 0.72
            draw_figure(draw, x0 + inset_w / 2, y0 + inset_h * 0.88,
                        inset_fig_h)
            draw.text((x0 + 6, y0 + 4),
                      f"{figure_m:.1f} m (inset)", fill=(230, 120, 100))
            bar_m = 0.1
            bar_px = bar_m * scale
            if bar_px >= 12:
                by = ground_y - 10
                draw.line([8, by, 8 + bar_px, by], fill=(240, 240, 240),
                          width=2)
                draw.text((8, by - 14), f"{bar_m:.1f} m",
                          fill=(240, 240, 240))
    return img


def collect_models(paths):
    found = []
    for p in paths:
        if os.path.isdir(p):
            for dirpath, _dirs, files in os.walk(p):
                for f in sorted(files):
                    if f.lower().endswith((".gltf", ".glb")):
                        found.append(os.path.join(dirpath, f))
        else:
            found.append(p)
    return found


def check_model(model, args):
    failures = []
    bmin, bmax = model["bounds_min"], model["bounds_max"]
    dims = bmax - bmin
    if not np.isfinite(model["positions"]).all():
        failures.append("non-finite vertex coordinates")
    if bmin[1] > 0.05 and not args.allow_floating:
        failures.append(f"floating: min_y {bmin[1]:.3f} m above ground "
                        "(> 0.05); ground it or pass --allow-floating")
    if bmin[1] < -0.02 - args.embed:
        failures.append(f"buried: min_y {bmin[1]:.3f} m below ground "
                        f"(embed allowance {args.embed} m)")
    if args.max_tris and model["tri_count"] > args.max_tris:
        failures.append(f"{model['tri_count']} tris > budget "
                        f"{args.max_tris}")
    if args.height_range:
        lo, hi = (float(v) for v in args.height_range.split(","))
        if not lo <= dims[1] <= hi:
            failures.append(f"height {dims[1]:.2f} m outside "
                            f"{lo}-{hi} m")
    return {
        "file": model["path"],
        "generator": model["generator"],
        "dims_m": [round(float(d), 3) for d in dims],
        "min_y": round(float(bmin[1]), 4),
        "ground_ok": bool(abs(float(bmin[1])) <= 0.02),
        "tri_count": model["tri_count"],
        "vert_count": model["vert_count"],
        "warnings": model["warnings"],
        "failures": failures,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("models", nargs="+", help="model files or directories")
    ap.add_argument("--out", help="contact sheet PNG to write")
    ap.add_argument("--scale-figure", type=float, default=1.8,
                    help="human figure height in metres (0 disables)")
    ap.add_argument("--size", type=int, default=320,
                    help="pixels per view cell")
    ap.add_argument("--max-tris", type=int, default=0)
    ap.add_argument("--height-range", help="lo,hi metres")
    ap.add_argument("--allow-floating", action="store_true")
    ap.add_argument("--embed", type=float, default=0.0,
                    help="metres the prop is designed to sink into ground")
    ap.add_argument("--no-cull", action="store_true",
                    help="draw back faces too (default culls by winding)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    paths = collect_models(args.models)
    if not paths:
        print("error: no .gltf/.glb models found", file=sys.stderr)
        return 2
    try:
        font = ImageFont.load_default(size=14)
    except TypeError:
        font = ImageFont.load_default()
    reports, rows = [], []
    for path in paths:
        try:
            model = load_model(path)
        except (GltfError, OSError, KeyError, IndexError) as exc:
            print(f"error: {path}: {exc}", file=sys.stderr)
            return 2
        reports.append(check_model(model, args))
        if args.out:
            bmin, bmax = model["bounds_min"], model["bounds_max"]
            center = (bmin + bmax) / 2
            radius = float(np.linalg.norm(
                model["positions"] - center, axis=1).max())
            model_h = float(bmax[1] - bmin[1])
            fig_in_bbox = args.scale_figure \
                if args.scale_figure < 4 * model_h else 0.0
            vertical = max(float(bmax[1]), fig_in_bbox) \
                - min(float(bmin[1]), 0.0)
            span = max(2 * radius, vertical * 1.15, 0.01)
            scale = args.size * 0.92 / span
            cells = []
            for name, az, el in VIEWS:
                fig = args.scale_figure if name in (
                    "front", "left", "right", "three-quarter") else 0.0
                cell = render_view(model, az, el, args.size, scale, None,
                                   fig, cull=not args.no_cull)
                bar = Image.new("RGB", (args.size, 20), (24, 24, 24))
                ImageDraw.Draw(bar).text((6, 3), name,
                                         fill=(240, 240, 240), font=font)
                stacked = Image.new("RGB", (args.size, args.size + 20))
                stacked.paste(bar, (0, 0))
                stacked.paste(cell, (0, 20))
                cells.append(stacked)
            label_h = 22
            row = Image.new("RGB", (args.size * len(cells),
                                    args.size + 20 + label_h))
            d = reports[-1]["dims_m"]
            ImageDraw.Draw(row).text(
                (6, 3), f"{os.path.basename(path)}  "
                f"{d[0]:.2f} x {d[1]:.2f} x {d[2]:.2f} m  "
                f"{model['tri_count']} tris  min_y {reports[-1]['min_y']}",
                fill=(240, 240, 240), font=font)
            for i, c in enumerate(cells):
                row.paste(c, (i * args.size, label_h))
            rows.append(row)
    failures = [f"{r['file']}: {f}" for r in reports for f in r["failures"]]
    if args.out and rows:
        sheet = Image.new("RGB", (max(r.width for r in rows),
                                  sum(r.height for r in rows)))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        sheet.save(args.out)
        metrics_path = os.path.splitext(args.out)[0] + "_metrics.json"
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump({"models": reports, "failures": failures}, f,
                      indent=1)
    if args.json:
        print(json.dumps({"models": reports, "failures": failures,
                          "sheet": args.out}, indent=1))
    else:
        for r in reports:
            print(f"{r['file']}: {r['dims_m']} m, {r['tri_count']} tris, "
                  f"min_y {r['min_y']}")
            for w in r["warnings"]:
                print(f"  warn: {w}")
        for fail in failures:
            print(f"FAIL: {fail}")
        if args.out:
            print(f"sheet: {args.out}")
        print("PASS" if not failures else "GATE FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
