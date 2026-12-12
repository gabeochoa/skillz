#!/usr/bin/env python3
"""Negative-control tests for texture_photo_check.

A transposed (horizontal-grain) texture and a wrong-period texture must
fail; the same bark structure passes. Run:
python3 -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")


def run(*args):
    return subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "texture_photo_check.py"),
         *args], capture_output=True, text=True)


def bark(seed=0, period=12, size=256, sat_scale=1.0, transpose=False):
    rng = np.random.default_rng(seed)
    x = np.arange(size)[None, :]
    ridges = 0.5 + 0.5 * np.sin(2 * np.pi * x / period
                                + rng.normal(0, 0.05, (1, size)))
    img = np.zeros((size, size, 3))
    base = np.array([120, 88, 60], dtype=np.float64)
    img[:] = base * (0.55 + 0.6 * ridges[..., None])
    img += rng.normal(0, 5, img.shape)
    if sat_scale != 1.0:
        grey = img.mean(axis=2, keepdims=True)
        img = grey + (img - grey) * sat_scale
    if transpose:
        img = img.transpose(1, 0, 2)
    return np.clip(img, 0, 255).astype(np.uint8)


class TexturePhotoCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ref = os.path.join(self.tmp, "ref.png")
        Image.fromarray(bark(seed=1)).save(self.ref)

    def save(self, name, arr):
        path = os.path.join(self.tmp, name)
        Image.fromarray(arr).save(path)
        return path

    def test_matching_bark_passes(self):
        render = self.save("render.png", bark(seed=2))
        proc = run(render, self.ref)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_transposed_grain_fails(self):
        render = self.save("render.png", bark(seed=2, transpose=True))
        proc = run(render, self.ref)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("verticality", proc.stdout)

    def test_wrong_period_fails(self):
        render = self.save("render.png", bark(seed=2, period=40))
        proc = run(render, self.ref)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("peak bin", proc.stdout)

    def test_colour_oak_olive_fails_neutral_passes(self):
        olive = self.save("olive.png", bark(seed=2, sat_scale=1.6))
        proc = run("--colour", olive, "oak")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        # neutral grey-brown oak: low saturation, hue ~30
        rng = np.random.default_rng(5)
        x = np.arange(256)[None, :]
        ridges = 0.5 + 0.5 * np.sin(2 * np.pi * x / 12)
        img = np.zeros((256, 256, 3))
        img[:] = np.array([135, 120, 105]) * (0.7 + 0.4 * ridges[..., None])
        img += rng.normal(0, 4, img.shape)
        neutral = self.save("neutral.png",
                            np.clip(img, 0, 255).astype(np.uint8))
        proc = run("--colour", neutral, "oak")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_out_dir_outputs(self):
        render = self.save("render.png", bark(seed=2))
        out = os.path.join(self.tmp, "out")
        proc = run(render, self.ref, out)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.isfile(
            os.path.join(out, "side_by_side.png")))
        self.assertTrue(os.path.isfile(
            os.path.join(out, "texture_check.json")))

    def test_oversaturated_fails(self):
        render = self.save("render.png", bark(seed=2, sat_scale=2.2))
        proc = run(render, self.ref)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_palette_mode(self):
        render = self.save("render.png", bark(seed=2))
        palette = os.path.join(self.tmp, "palette.json")
        with open(palette, "w") as f:
            json.dump({"luma_p50": [40, 160], "hue_deg": [10, 50],
                       "period_px": [30, 60]}, f)
        proc = run(render, "--palette", palette)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        with open(palette, "w") as f:
            json.dump({"period_px": [60, 90]}, f)
        proc = run(render, "--palette", palette)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
