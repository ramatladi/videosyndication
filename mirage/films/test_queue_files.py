"""Validate all committed shot lists, including those booked several days ahead."""
from pathlib import Path
import json
import datetime
import unittest
import publish
import verify

ROOT = Path(__file__).resolve().parent

class TestCommittedPlans(unittest.TestCase):
    def test_reservations(self):
        rows = json.loads((ROOT.parent / "ledger.json").read_text())["releases"]
        songs = {r["release"]: r for r in rows}
        ids, originals, assets, recordings = set(), set(), set(), set()
        for path in sorted((ROOT / "queue").glob("*.json")):
            plan = json.loads(path.read_text())
            self.assertEqual(path.stem, datetime.date.fromisoformat(plan["date"]).isoformat())
            if plan.get("approved") is not True:
                continue
            meta = plan["meta"]
            rid = meta["id"]
            self.assertNotIn(rid, {"mtr009","mtr010","mtr071"} | ids)
            ids.add(rid)
            prior = meta["original_video_id"]
            self.assertTrue(publish.valid_id(prior))
            self.assertNotIn(prior, originals)
            originals.add(prior)
            song = songs[rid]
            self.assertEqual((song["artist"], song["title"]),(meta["artist"], meta["title"]))
            self.assertEqual(song["generated"]["audio_url"],plan["track"]["url"])
            self.assertNotIn(plan["track"]["sha256"], recordings)
            recordings.add(plan["track"]["sha256"])
            hashes = {x["sha256"] for x in plan["assets"].values()}
            self.assertFalse(hashes & assets, f"Reused footage on {path.stem}")
            assets.update(hashes)
            for kind in ["full","short"]:
                verify.shots_for(plan,kind)
                resource=publish.media_resource(meta,kind,dict(marker="test",publish_at="unused"),False,"placeholder")
                self.assertEqual(resource["snippet"]["categoryId"],"10")
                self.assertEqual(resource["status"]["privacyStatus"],"private")
                self.assertTrue(resource["status"]["containsSyntheticMedia"])
            self.assertIn(plan["cover"]["clip"],plan["assets"])
