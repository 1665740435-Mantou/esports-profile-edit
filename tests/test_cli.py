# SPDX-FileCopyrightText: 2026 1665740435-Mantou
# SPDX-License-Identifier: MIT
"""Exercise the same command as a user, including optional stream checks."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples/pickup.json"


class CutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.film = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def check(self, *extra, valid=True):
        path = self.tmp / "film.json"
        path.write_text(json.dumps(self.film), encoding="utf-8-sig")
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/check_cut.py"), str(path),
             "--fps", "30", "--json", *extra], capture_output=True, text=True,
            encoding="utf-8", timeout=20)
        self.assertEqual(result.returncode, 0 if valid else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if valid:
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_touching_boundaries_and_dissolve(self):
        self.assertEqual(self.check()["pause_frames"], 3)
        self.film["captions"][0][1] += 1
        self.assertIn("overlaps pause", self.check(valid=False))

    def test_reject_boolean_frame_and_hole(self):
        self.film["cuts"][0]["duration"] = True
        self.assertIn("integer", self.check(valid=False))
        self.film["cuts"][0]["duration"] = 14
        self.assertIn("Missing footage", self.check(valid=False))

    def test_falsey_containers_are_not_empty_lists(self):
        for field in ["gaps", "captions"]:
            with self.subTest(field=field):
                old = self.film[field]
                self.film[field] = {}
                self.assertIn(field, self.check(valid=False))
                self.film[field] = old
        cues = self.tmp / "cues.json"
        for value in [None, {}, False, ""]:
            cues.write_text(json.dumps(value), encoding="utf-8")
            self.assertIn("Sound effects", self.check("--sfx", str(cues), valid=False))

    def test_source_rounding_and_offset(self):
        gaps = self.tmp / "offset.json"
        row = {"source_second": "23/60", "duration_frames": 3, "output_frame": 12}
        gaps.write_text(json.dumps({"gaps": [row]}), encoding="utf-8")
        self.assertEqual(self.check("--gaps", str(gaps))["frames"], 30)
        row["output_frame"] = 11
        gaps.write_text(json.dumps({"gaps": [row]}), encoding="utf-8")
        self.assertIn("frame 12", self.check("--gaps", str(gaps), valid=False))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_picture_match_and_identical_audio(self):
        # A flat field and two constant sample values, no recorded media.
        clips = []
        for i, value in enumerate(["0", "0.01"]):
            path = self.tmp / f"field-{i}.mp4"
            subprocess.run([
                "ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
                "color=c=0x184554:s=96x64:r=30:d=1", "-f", "lavfi", "-i",
                f"aevalsrc={value}:s=48000:d=1", "-c:v", "mpeg4", "-c:a", "aac", str(path)
            ], check=True, timeout=20)
            clips.append(str(path))
        self.assertTrue(self.check("--pair", *clips)["picture_match"])
        self.assertIn("Identical audio", self.check("--pair", clips[0], clips[0], valid=False))
