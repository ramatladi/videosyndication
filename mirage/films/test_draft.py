"""Offline checks of the drafting step."""
import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest

import draft
from verify import QualityError

TODAY = dt.date(2030, 1, 15)
CLIPS = [f"https://www.pexels.com/video/a-couple-dancing-{n}/" for n in range(100, 106)]


class Drafts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "films"; (self.root / "queue").mkdir(parents=True)
        (self.root.parent / "ledger.json").write_text(json.dumps({"releases": [
            {"release": "mtr500", "artist": "Act", "title": "Song", "generated": {"audio_url": "https://x"}}]}))
        self.ask = {"action": "footage", "day": "2030-01-16", "id": "mtr500", "clips": CLIPS}

    def check(self, **changes):
        return draft.validate(self.ask | changes, self.root, TODAY)

    def test_only_pexels_addresses_are_fetched(self):
        self.assertEqual("7720260", draft.clip_id("https://www.pexels.com/video/a-couple-dancing-in-the-kitchen-7720260/"))
        self.assertEqual("7720260", draft.clip_id("https://videos.pexels.com/video-files/7720260/7720260-hd_1920_1080_25fps.mp4"))
        for bad in ("https://example.com/video/1/", "https://videos.pexels.com/video-files/1/2-hd_1_1_25fps.mp4", "https://www.pexels.com/video/a-1/?x=http://b", "file:///etc/passwd"):
            with self.assertRaises(QualityError): draft.clip_id(bad)

    def test_a_past_day_and_an_unknown_song_are_refused(self):
        self.assertEqual("Song", self.check()["title"])
        for change in ({"day": "2030-01-14"}, {"day": "2030-02-16"}, {"id": "mtr501"}, {"action": "stage"}, {"clips": CLIPS[:3]}):
            with self.assertRaises(QualityError): self.check(**change)

    def test_footage_of_an_earlier_film_is_refused(self):
        (self.root / "queue" / "2030-01-10.json").write_text(json.dumps({"assets": {"103": {}}}))
        with self.assertRaises(QualityError): self.check()

    def test_a_preview_needs_the_plan_of_that_day_and_song(self):
        (self.root / "queue" / "2030-01-16.json").write_text(json.dumps({"date": "2030-01-16", "meta": {"id": "mtr499"}, "assets": {}}))
        with self.assertRaises(QualityError): self.check(action="preview")


if __name__ == "__main__":
    unittest.main()
