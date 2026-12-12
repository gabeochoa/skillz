#!/usr/bin/env python3
"""Negative-control tests for the model pipeline scripts.

A floating box must fail the review gate, an unlisted model must fail
provenance, and the scale figure must visibly change the sheet.
Run: python3 -m unittest discover -s tests
"""
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script),
                           *args], capture_output=True, text=True)


def write_box_gltf(path, y0=0.0, size=1.0, generator="test make_box.py",
                   height=None):
    """Axis-aligned box, 8 verts, 12 tris, one flat-colour material."""
    s = size / 2
    h = size if height is None else height
    verts = [(-s, y0, -s), (s, y0, -s), (s, y0, s), (-s, y0, s),
             (-s, y0 + h, -s), (s, y0 + h, -s),
             (s, y0 + h, s), (-s, y0 + h, s)]
    faces = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 1),
             (1, 4, 5), (2, 6, 3), (3, 6, 7), (0, 3, 4), (3, 7, 4),
             (1, 5, 2), (2, 5, 6)]
    pos = b"".join(struct.pack("<3f", *v) for v in verts)
    idx = b"".join(struct.pack("<H", i) for f in faces for i in f)
    blob = pos + idx
    gltf = {
        "asset": {"version": "2.0", "generator": generator},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{
            "attributes": {"POSITION": 0}, "indices": 1,
            "material": 0}]}],
        "materials": [{"pbrMetallicRoughness": {
            "baseColorFactor": [0.6, 0.4, 0.2, 1.0]}}],
        "buffers": [{"uri": os.path.basename(path) + ".bin",
                     "byteLength": len(blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos)},
            {"buffer": 0, "byteOffset": len(pos),
             "byteLength": len(idx)}],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 8,
             "type": "VEC3"},
            {"bufferView": 1, "componentType": 5123, "count": 36,
             "type": "SCALAR"}],
    }
    with open(path + ".bin", "wb") as f:
        f.write(blob)
    with open(path, "w") as f:
        json.dump(gltf, f)
    return path


def write_box_glb(path, height=1.0, size=1.0):
    """Box as a GLB (JSON chunk + BIN chunk, no external buffers)."""
    s = size / 2
    verts = [(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s),
             (-s, height, -s), (s, height, -s), (s, height, s),
             (-s, height, s)]
    faces = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 1),
             (1, 4, 5), (2, 6, 3), (3, 6, 7), (0, 3, 4), (3, 7, 4),
             (1, 5, 2), (2, 5, 6)]
    pos = b"".join(struct.pack("<3f", *v) for v in verts)
    idx = b"".join(struct.pack("<H", i) for f in faces for i in f)
    blob = pos + idx
    gltf = {
        "asset": {"version": "2.0", "generator": "test make_box.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0},
                                    "indices": 1, "material": 0}]}],
        "materials": [{"pbrMetallicRoughness": {
            "baseColorFactor": [0.6, 0.4, 0.2, 1.0]}}],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0,
                         "byteLength": len(pos)},
                        {"buffer": 0, "byteOffset": len(pos),
                         "byteLength": len(idx)}],
        "accessors": [{"bufferView": 0, "componentType": 5126,
                       "count": 8, "type": "VEC3"},
                      {"bufferView": 1, "componentType": 5123,
                       "count": 36, "type": "SCALAR"}],
    }
    js = json.dumps(gltf).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    bin_chunk = blob + b"\x00" * ((4 - len(blob) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bin_chunk)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js)
        f.write(struct.pack("<I4s", len(bin_chunk), b"BIN\x00")
                + bin_chunk)
    return path


class ModelReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_grounded_box_passes_and_sheet_renders(self):
        model = write_box_gltf(os.path.join(self.tmp, "box.gltf"))
        sheet = os.path.join(self.tmp, "sheet.png")
        proc = run("model_review.py", model, "--out", sheet)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.getsize(sheet) > 1000)

    def test_scale_figure_changes_sheet(self):
        model = write_box_gltf(os.path.join(self.tmp, "box.gltf"))
        with_fig = os.path.join(self.tmp, "fig.png")
        without = os.path.join(self.tmp, "nofig.png")
        run("model_review.py", model, "--out", with_fig,
            "--scale-figure", "1.8")
        run("model_review.py", model, "--out", without,
            "--scale-figure", "0")
        with open(with_fig, "rb") as a, open(without, "rb") as b:
            self.assertNotEqual(a.read(), b.read())

    def test_floating_box_fails(self):
        model = write_box_gltf(os.path.join(self.tmp, "float.gltf"),
                               y0=0.5)
        proc = run("model_review.py", model)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("floating", proc.stdout)

    def test_glb_horse_and_drink_with_metrics(self):
        horse = write_box_glb(os.path.join(self.tmp, "horse.glb"),
                              height=2.2, size=1.8)
        drink = write_box_glb(os.path.join(self.tmp, "drink.glb"),
                              height=0.3, size=0.12)
        sheet = os.path.join(self.tmp, "sheet.png")
        proc = run("model_review.py", horse, drink, "--out", sheet,
                   "--scale-figure=1.8")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        metrics = os.path.join(self.tmp, "sheet_metrics.json")
        self.assertTrue(os.path.isfile(metrics))
        with open(metrics) as f:
            data = json.load(f)
        self.assertTrue(all(m["ground_ok"] for m in data["models"]))
        self.assertTrue(os.path.getsize(sheet) > 1000)

    def test_front_face_visible_from_front_not_back(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "model_review", os.path.join(SCRIPTS, "model_review.py"))
        mr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mr)
        tris = np.array([[[-1.0, 0.0, 0.0], [1.0, 0.0, 0.0],
                          [0.0, 1.0, 0.0]]])
        model = {"triangles": tris,
                 "colors": np.array([[1.0, 0.0, 0.0]]),
                 "bounds_min": np.array([-1.0, 0.0, 0.0]),
                 "bounds_max": np.array([1.0, 1.0, 0.0])}
        front = mr.render_view(model, 0.0, 0.0, 200, 80.0, None, 0.0)
        back = mr.render_view(model, 180.0, 0.0, 200, 80.0, None, 0.0)
        self.assertGreater(front.getpixel((100, 120))[0], 100)
        self.assertLess(back.getpixel((100, 120))[0], 60)

    def test_tri_budget_fails(self):
        model = write_box_gltf(os.path.join(self.tmp, "box.gltf"))
        proc = run("model_review.py", model, "--max-tris", "4")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)


class ProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.res = os.path.join(self.tmp, "resources")
        os.makedirs(os.path.join(self.res, "models_gen"))
        write_box_gltf(os.path.join(self.res, "models_gen", "crate.gltf"))

    def write_sources(self, rows):
        path = os.path.join(self.res, "MODEL_SOURCES.md")
        with open(path, "w") as f:
            f.write("# Model sources\n\n| Folder | What | Source |\n"
                    "|---|---|---|\n" + rows)
        return path

    def test_listed_grounded_passes(self):
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_unlisted_fails(self):
        write_box_gltf(os.path.join(self.res, "stray.gltf"))
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("unlisted", proc.stdout)

    def test_floating_listed_fails(self):
        write_box_gltf(os.path.join(self.res, "models_gen", "hov.gltf"),
                       y0=0.4)
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("grounding", proc.stdout)

    def test_generator_mismatch_fails(self):
        self.write_sources(
            "| `models_gen/` | crates | human-made (someone) |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("generator mismatch", proc.stdout)

    def test_blueprint_cli_flags(self):
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", "--models-dir", self.res,
                   "--manifest", os.path.join(self.res,
                                              "MODEL_SOURCES.md"),
                   "--max-dim-m", "60")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_continuation_tokens_cover(self):
        os.makedirs(os.path.join(self.res, "models_gen", "sub"))
        write_box_gltf(os.path.join(self.res, "models_gen", "sub",
                                    "pot.gltf"))
        self.write_sources(
            "| `models_gen/`, `sub` | kits "
            "| script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_flat_indicator_passes_unit_scale(self):
        write_box_gltf(os.path.join(self.res, "models_gen", "flat.gltf"),
                       height=0.001)
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_sunk_fails_unless_exempt(self):
        write_box_gltf(os.path.join(self.res, "models_gen", "hang.gltf"),
                       y0=-0.8)
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("grounding", proc.stdout)
        exempt = run("asset_provenance_check.py", self.res,
                     "--allow-grounding", "*hang*")
        self.assertEqual(exempt.returncode, 0,
                         exempt.stdout + exempt.stderr)

    def test_allow_floating_glob(self):
        write_box_gltf(os.path.join(self.res, "models_gen", "bird.gltf"),
                       y0=0.3)
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n")
        proc = run("asset_provenance_check.py", self.res,
                   "--allow-floating", "*bird*")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_stale_entry_strict_fails(self):
        self.write_sources(
            "| `models_gen/` | crates | script-generated |\n"
            "| `models_gone/` | deleted | human-made |\n")
        proc = run("asset_provenance_check.py", self.res)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        strict = run("asset_provenance_check.py", self.res, "--strict")
        self.assertEqual(strict.returncode, 1,
                         strict.stdout + strict.stderr)


if __name__ == "__main__":
    unittest.main()
