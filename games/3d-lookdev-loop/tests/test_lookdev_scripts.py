#!/usr/bin/env python3
"""Negative-control tests for the lookdev scripts (blueprint matrix).

Perf-parity: 5px colour-shifted patch RED, identical GREEN.
Motion: 1-frame tile pop in a smooth 24-frame sequence RED, smooth
GREEN, static jitter RED under --expect-static.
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


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script),
                           *args], capture_output=True, text=True)


def save(path, arr):
    Image.fromarray(arr.astype(np.uint8)).save(path)


def base_frame(seed=0, size=96):
    rng = np.random.default_rng(seed)
    img = np.zeros((size, size, 3), dtype=np.float64)
    img[..., 0] = np.linspace(60, 140, size)[None, :]
    img[..., 1] = np.linspace(80, 120, size)[:, None]
    img[..., 2] = 100
    img += rng.normal(0, 2, img.shape)
    return np.clip(img, 0, 255)


class LookCheckpointTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.frames = os.path.join(self.tmp, "frames")
        os.makedirs(self.frames)
        save(os.path.join(self.frames, "shot.png"), base_frame())

    def test_archive_and_promote(self):
        run_dir = os.path.join(self.tmp, "run")
        proc = run("look_checkpoint.py", "--frames", self.frames,
                   "--run-dir", run_dir, "--promote")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.isfile(
            os.path.join(run_dir, "c1", "shot.png")))
        self.assertTrue(os.path.isfile(
            os.path.join(run_dir, "sheet_c1.png")))
        self.assertTrue(os.path.isfile(os.path.join(run_dir, "best.json")))
        with open(os.path.join(run_dir, "c1", "checkpoint.json")) as f:
            ck = json.load(f)
        self.assertIn("git_head", ck)
        self.assertIn("p50_luma", ck["metrics"][0])

    def test_capture_cmd_out_placeholder(self):
        run_dir = os.path.join(self.tmp, "run2")
        src = os.path.join(self.frames, "shot.png")
        proc = run("look_checkpoint.py", "--run-dir", run_dir,
                   "--capture-cmd", f"cp {src} {{out}}/shot.png")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.isfile(
            os.path.join(run_dir, "c1", "shot.png")))

    def test_perf_parity_identical_passes(self):
        proc = run("look_checkpoint.py", "--frames", self.frames,
                   "--baseline", self.frames, "--no-archive",
                   "--mode", "perf-parity")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_perf_parity_5px_patch_fails(self):
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        img = base_frame()
        img[10:15, 10:15] = [255, 0, 0]
        save(os.path.join(other, "shot.png"), img)
        proc = run("look_checkpoint.py", "--frames", other,
                   "--baseline", self.frames, "--no-archive",
                   "--mode", "perf-parity")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("FAIL", proc.stdout)

    def test_perf_parity_tiny_shift_passes(self):
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        img = base_frame()
        img[::3, ::3] = np.clip(img[::3, ::3] + 1, 0, 255)
        save(os.path.join(other, "shot.png"), img)
        proc = run("look_checkpoint.py", "--frames", other,
                   "--baseline", self.frames, "--no-archive",
                   "--mode", "perf-parity")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_no_frames_is_usage_error(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        proc = run("look_checkpoint.py", "--frames", empty,
                   "--run-dir", os.path.join(self.tmp, "run"))
        self.assertEqual(proc.returncode, 2)


class MotionStabilityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def write_seq(self, name, frames):
        d = os.path.join(self.tmp, name)
        out = os.path.join(self.tmp, name + "_out")
        os.makedirs(d)
        for i, arr in enumerate(frames):
            save(os.path.join(d, f"f{i:04d}.png"), arr)
        return d, out

    def motion(self, d, out, last, *extra):
        return run("motion_stability_check.py", d, "f%04d.png", "0",
                   str(last), out, *extra)

    def smooth_frames(self, n=24):
        frames = []
        for i in range(n):
            img = base_frame(seed=1)
            frames.append(np.roll(img, i, axis=1))
        return frames

    def test_smooth_sequence_passes(self):
        d, out = self.write_seq("smooth", self.smooth_frames())
        proc = self.motion(d, out, 23)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(os.path.isfile(
            os.path.join(out, "motion_check.json")))
        self.assertTrue(os.path.isfile(
            os.path.join(out, "spacetime.png")))

    def test_one_frame_tile_pop_fails(self):
        frames = self.smooth_frames()
        popped = frames[12].copy()
        popped[32:64, 32:64] = [250, 250, 250]
        frames[12] = popped
        d, out = self.write_seq("pop", frames)
        proc = self.motion(d, out, 23)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("pop", proc.stdout)

    def test_static_jitter_fails_expect_static(self):
        frames = [base_frame(seed=2) + (6 if i % 2 else -6)
                  for i in range(12)]
        d, out = self.write_seq("jitter", frames)
        proc = self.motion(d, out, 11, "--expect-static")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_perfectly_static_passes_expect_static(self):
        frames = [base_frame(seed=3) for _ in range(8)]
        d, out = self.write_seq("still", frames)
        proc = self.motion(d, out, 7, "--expect-static")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_frozen_sequence_fails_motion_mode(self):
        frames = [base_frame(seed=3) for _ in range(8)]
        d, out = self.write_seq("frozen", frames)
        proc = self.motion(d, out, 7)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("frozen", proc.stdout)

    def test_stalled_frame_fails(self):
        frames = self.smooth_frames()
        frames[10] = frames[9].copy()  # duplicated frame -> stall
        d, out = self.write_seq("stall", frames)
        proc = self.motion(d, out, 23)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
