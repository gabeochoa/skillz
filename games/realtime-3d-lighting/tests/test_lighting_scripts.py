#!/usr/bin/env python3
"""Negative-control tests for the lighting scripts.

The measure gate must fail on a -1.5 stop darkening and on blown
highlights; the gain matcher must recover a known baked-in gain.
Run: python3 -m unittest discover -s tests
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

BOXES = ["--lit", "10,10,30,30", "--shadow", "60,10,30,30",
         "--anchor", "10,60,30,30"]


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script),
                           *args], capture_output=True, text=True)


def srgb_encode(lin):
    return np.where(lin <= 0.0031308, lin * 12.92,
                    1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055) * 255


def make_frame(lit=0.45, shadow=0.11, anchor=0.30, size=100):
    """Linear patches: lit:shadow = 4.09 (2.03 stops)."""
    img = np.full((size, size, 3), 0.2)
    img[10:40, 10:40] = lit
    img[10:40, 60:90] = shadow
    img[60:90, 10:40] = anchor
    Image.fromarray(np.clip(srgb_encode(img), 0, 255).astype(np.uint8)) \
        .save(make_frame.path)
    return make_frame.path


class LightingMeasureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        make_frame.path = os.path.join(self.tmp, "frame.png")

    def test_matching_reference_passes(self):
        ref = make_frame()
        ref_copy = os.path.join(self.tmp, "ref.png")
        os.rename(ref, ref_copy)
        shot = make_frame()
        proc = run("lighting_measure.py", "--png", shot,
                   "--ref-png", ref_copy, *BOXES)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_darkened_fails(self):
        ref = make_frame()
        ref_copy = os.path.join(self.tmp, "ref.png")
        os.rename(ref, ref_copy)
        # shadow crushed to 1/2.8: ratio off by ~1.5 stops
        shot = make_frame(shadow=0.11 / 2.83)
        proc = run("lighting_measure.py", "--png", shot,
                   "--ref-png", ref_copy, *BOXES)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("stops", proc.stdout)

    def test_swapped_boxes_fail(self):
        shot = make_frame()
        proc = run("lighting_measure.py", "--png", shot,
                   "--lit", "60,10,30,30", "--shadow", "10,10,30,30",
                   "--anchor", "10,60,30,30")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("darker than shadow", proc.stdout)

    def test_blown_highlights_fail(self):
        shot = make_frame(lit=1.0)
        # blow out most of the frame too
        arr = np.asarray(Image.open(shot)).astype(np.float64)
        arr[50:, 50:] = 255
        Image.fromarray(arr.astype(np.uint8)).save(shot)
        proc = run("lighting_measure.py", "--png", shot, *BOXES)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("blown", proc.stdout)

    def test_positional_and_colon_boxes(self):
        shot = make_frame()
        proc = run("lighting_measure.py", shot,
                   "--lit", "30:30:10:10", "--shadow", "30:30:60:10",
                   "--anchor", "30:30:10:60")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_clipped_blacks_fail(self):
        shot = make_frame()
        arr = np.asarray(Image.open(shot)).astype(np.float64)
        arr[:60, :] = 0  # 60% crushed black
        Image.fromarray(arr.astype(np.uint8)).save(shot)
        proc = run("lighting_measure.py", shot, *BOXES)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("crushed", proc.stdout)

    def test_group_spread_fails(self):
        make_frame.path = os.path.join(self.tmp, "a.png")
        make_frame(anchor=0.30)
        make_frame.path = os.path.join(self.tmp, "b.png")
        make_frame(anchor=0.30 / 4)  # 2 stops darker anchor, same group
        cfg = {"shots": [
            {"label": "a", "group": "level", "png": "a.png",
             "lit": [10, 10, 30, 30], "shadow": [60, 10, 30, 30],
             "anchor": [10, 60, 30, 30]},
            {"label": "b", "group": "level", "png": "b.png",
             "lit": [10, 10, 30, 30], "shadow": [60, 10, 30, 30],
             "anchor": [10, 60, 30, 30]}]}
        cfg_path = os.path.join(self.tmp, "shots.json")
        with open(cfg_path, "w") as f:
            json.dump(cfg, f)
        proc = run("lighting_measure.py", "--config", cfg_path)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("spread", proc.stdout)


class ColourGainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.spec = os.path.join(self.tmp, "patches.json")
        with open(self.spec, "w") as f:
            json.dump({"anchor": "30:30:10:10",
                       "parts": {"surf": {"kind": "general",
                                          "render": ["40:40:50:50"],
                                          "ref": ["40:40:50:50"]}}}, f)

    def _frame(self, name, surface):
        img = np.full((100, 100, 3), 0.05)
        img[10:40, 10:40] = 0.25          # anchor
        img[50:90, 50:90] = surface       # surface patch
        path = os.path.join(self.tmp, name)
        Image.fromarray(np.clip(srgb_encode(img), 0, 255)
                        .astype(np.uint8)).save(path)
        return path

    def gain_run(self, render, target, *extra):
        return run("colour_gain_match.py", "--render", render,
                   "--ref", target, "--spec", self.spec, "--json",
                   *extra)

    def test_recovers_known_gain(self):
        # render surface = target x 0.8 in linear light: gain 1.25
        render = self._frame("render.png", (0.20, 0.08, 0.04))
        target = self._frame("target.png", (0.25, 0.10, 0.05))
        proc = self.gain_run(render, target)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        gain = json.loads(proc.stdout)["parts"][0]["gain_rgb"]
        for g in gain:
            self.assertAlmostEqual(g, 1.25, delta=0.05)

    def test_hue_shift_red_then_gain_green(self):
        target = self._frame("target.png", (0.25, 0.10, 0.05))
        shifted = self._frame("shifted.png", (0.22, 0.16, 0.05))
        proc = self.gain_run(shifted, target)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        part = json.loads(proc.stdout)["parts"][0]
        self.assertGreater(part["hue_delta_deg"], 12)
        # corrected render (target surface) passes the gate
        corrected = self._frame("corrected.png", (0.25, 0.10, 0.05))
        proc = self.gain_run(corrected, target)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_probe_sheen_model(self):
        # pixel = D + S with D=(.10,.08,.06), S=(.05,.05,.05)
        render = self._frame("render.png", (0.15, 0.13, 0.11))
        probe = self._frame("probe.png", (0.20, 0.17, 0.14))
        target = self._frame("target.png", (0.20, 0.16, 0.12))
        proc = self.gain_run(render, target, "--probe", probe)
        gain = json.loads(proc.stdout)["parts"][0]["gain_rgb"]
        self.assertAlmostEqual(gain[0], 1.5, delta=0.08)
        self.assertAlmostEqual(gain[1], 1.375, delta=0.08)
        self.assertAlmostEqual(gain[2], 1.167, delta=0.08)

    def test_overlay_written(self):
        render = self._frame("render.png", (0.25, 0.10, 0.05))
        target = self._frame("target.png", (0.25, 0.10, 0.05))
        overlay = os.path.join(self.tmp, "overlay.png")
        proc = self.gain_run(render, target, "--overlay", overlay)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.getsize(overlay) > 1000)

    def test_legacy_cli_still_works(self):
        render = self._frame("render.png", (0.25, 0.10, 0.05))
        target = self._frame("target.png", (0.25, 0.10, 0.05))
        proc = run("colour_gain_match.py", "--render", render,
                   "--target", target,
                   "--anchor-render", "10,10,30,30",
                   "--anchor-target", "10,10,30,30",
                   "--patch", "surf:50,50,40,40:50,50,40,40")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
