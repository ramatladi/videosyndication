"""Dependency-free QA tests. Run before FFmpeg and Pillow are installed."""
import array
import random
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as v


class TestFilmQuality(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "track": {"duration": 7},
            "assets": {str(i): dict(sha256=str(i)*64, credit="test", url="https://example.org") for i in range(6)},
            "full": {"duration": 7, "start": 0,
                     "shots": [dict(at=i, clip=str(i%6), src=i, rate=1, kind="dance" if i%2 else "story")
                               for i in range(7)]}}

    def test_nonoverlapping_reuse(self):
        self.assertEqual(len(v.shots_for(self.plan, "full")), 7)

    def test_repeated_source(self):
        self.plan["full"]["shots"][-1]["src"] = 0.25
        with self.assertRaisesRegex(v.QualityError, "repeats"):
            v.shots_for(self.plan, "full")

    def test_aliased_media_hash(self):
        self.plan["assets"]["2"] = self.plan["assets"]["0"].copy()
        self.plan["full"]["shots"][2]["src"] = 0
        with self.assertRaisesRegex(v.QualityError, "repeats"):
            v.shots_for(self.plan, "full")

    def test_dance_variety(self):
        for shot in self.plan["full"]["shots"]:
            shot["kind"] = "story"
        with self.assertRaisesRegex(v.QualityError, "dance"):
            v.shots_for(self.plan, "full")

    def test_timeline(self):
        self.plan["full"]["shots"][2]["at"] = 0.8
        with self.assertRaisesRegex(v.QualityError, "timing"):
            v.shots_for(self.plan, "full")

    def test_preserved_audio(self):
        rng = random.Random(35)
        master = array.array("h", (rng.randrange(-8000, 8000) for _ in range(2*v.RATE*6)))
        excerpt = master[2*v.RATE:10*v.RATE]
        fade = array.array("h", [0])*(2*v.RATE//5)
        excerpt[:len(fade)] = fade
        excerpt[-len(fade):] = fade
        self.assertEqual(v.waveform(master, excerpt, 1, 4), (1, 1, 0))
        with self.assertRaises(v.QualityError):
            v.waveform(master, excerpt, 1.125, 4)
        excerpt[2*v.RATE:6*v.RATE] = array.array("h", [0])*(4*v.RATE)
        with self.assertRaises(v.QualityError):
            v.waveform(master, excerpt, 1, 4)


if __name__ == "__main__":
    unittest.main()
