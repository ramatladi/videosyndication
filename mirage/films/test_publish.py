"""Offline tests. Every HTTP call is intercepted before any socket is opened."""
import contextlib
import copy
import datetime as dt
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish as p

DAY = "2027-01-20"
SOURCE = "H3G9mAprdQs"
PAIR = ("Full0000001", "Short000001")
NAME = "Dr English Amapiano - On The First Ring"


def entry(title, vid):
    return {"id": vid, "snippet": {"title": title, "channelId": p.CHANNEL},
            "status": {"privacyStatus": "public", "uploadStatus": "processed"}}


class FakeGoogle:
    def __init__(self):
        self.db = {p.ORIGINAL: entry("Climbing With You", p.ORIGINAL), SOURCE: entry(NAME, SOURCE)}
        self.granted = ["youtube.readonly", "youtube.upload"]
        self.owner = p.CHANNEL
        self.uploads, self.thumbs, self.updates = [], [], []
        self.fail_thumb = self.fail_session = self.lose_final = self.hide_recent = False
        self.fail_second_update = self.fail_processing = self.pending = False
        self.misroute = self.fail_network = self.suppress_schedule = self.uploading = False
        self.downstream = {}
        self.defer_visible = 0
        self.offsets = []
        self.log = []

    def __call__(self, method, url, body=None, headers=None):
        def ok(data):
            return 200, {}, p.encode(data)
        self.log.append((method, url))
        u = urlsplit(url)
        q = parse_qs(u.query)
        if url == "https://oauth2.googleapis.com/token":
            return ok({"access_token": "FAKE-ACCESS", "scope": " ".join(p.SCOPES+s for s in self.granted)})
        assert headers["Authorization"] == "Bearer FAKE-ACCESS"
        if method == "GET":
            if u.path.endswith("/channels"):
                return ok({"items": [{"id": self.owner, "contentDetails": {"relatedPlaylists": {"uploads": "UUA"}}}]})
            if u.path.endswith("/playlistItems"):
                if not q.get("pageToken"):
                    return ok({"items": [{"contentDetails": {"videoId": p.ORIGINAL}}], "nextPageToken": "next"})
                return ok({"items": [{"contentDetails": {"videoId": v}} for v in self.db
                          if v != p.ORIGINAL and not (self.hide_recent and v in PAIR)]})
            if u.path.endswith("/videos"):
                ids = q["id"][0].split(",")
                if ids == [PAIR[0]] and self.defer_visible:
                    self.defer_visible -= 1
                    return ok({"items": []})
                got = [copy.deepcopy(self.db[v]) for v in ids if v in self.db]
                if self.pending and set(ids) == set(PAIR):
                    self.pending = False
                    for v in ids:
                        self.db[v]["status"]["uploadStatus"] = "processed"
                return ok({"items": got})
        if method == "POST" and u.path.endswith("/thumbnails/set"):
            if self.fail_thumb:
                return 503, {}, b""
            self.thumbs.append(q["videoId"][0])
            return ok({"items": [{}]})
        if method == "POST" and u.path.endswith("/videos"):
            if self.fail_session and self.uploads:
                return 503, {}, b""
            self.resource = json.loads(body)
            assert self.resource["status"]["privacyStatus"] == "private"
            if "youtube.force-ssl" in self.granted:
                assert "publishAt" not in self.resource["status"]
            else:
                assert "publishAt" in self.resource["status"]
            return 200, {"Location": p.UPLOAD + "videos?upload_id=FAKE-SESSION"}, b""
        if method == "PUT" and "upload_id" in q:
            if self.fail_network:
                self.fail_network = False
                return 0, {}, b""
            if headers["Content-Range"].startswith("bytes */"):
                return 308, {}, b""
            span, total = headers["Content-Range"].split(" ")[1].split("/")
            start, end = map(int, span.split("-"))
            self.offsets.append(start)
            assert end - start + 1 == len(body)
            if end + 1 < int(total):
                return 308, {"Range": "bytes=0-" + str(end)}, b""
            vid = PAIR[len(self.uploads)]
            row = self.resource
            row["snippet"]["channelId"] = p.CHANNEL if not self.misroute else "wrong"
            row["id"] = vid
            row["status"]["uploadStatus"] = ("failed" if self.fail_processing else
                                                "uploaded" if self.pending else "processed")
            if self.suppress_schedule:
                row["status"].pop("publishAt", None)
            self.db[vid] = row
            self.uploads.append(vid)
            if self.lose_final:
                return 400, {}, b""
            return ok({"id": vid})
        if method == "PUT" and u.path.endswith("/videos"):
            item = json.loads(body)
            assert all(v in self.db and self.db[v]["status"]["uploadStatus"] == "processed" for v in PAIR)
            assert item["status"]["privacyStatus"] == "private"
            if self.fail_second_update and self.updates:
                return 503, {}, b""
            self.db[item["id"]]["status"].update(item["status"])
            self.updates.append(item["id"])
            return ok({"id": item["id"]})
        raise AssertionError("Unexpected request")


class TestPublish(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.receipts = self.root / "receipts"
        self.fake = FakeGoogle()
        self.meta = dict(id="mtr073", original_video_id=SOURCE, artist="Dr English Amapiano", title="On The First Ring",
                         full=dict(title=NAME + " | Music Video", description="True story", tags=["Amapiano"]),
                         short=dict(title=NAME + " | Dance #Shorts", description="A new start", tags=["Shorts"]))
        for name in ("full.mp4", "short.mp4", "thumb.jpg"):
            (self.root / name).write_bytes(name.encode()*800)
        self.clock = p.parse("2027-01-20T04:00:00Z")
        env = dict(zip(p.SECRETS, ["FAKE-ID", "FAKE-SECRET", "FAKE-REFRESH", p.CHANNEL]))
        for scoped in (patch.dict(os.environ, env, clear=True), patch.object(p, "http", self.fake),
                       patch.object(p, "now", lambda: self.clock), patch.object(p.time, "sleep", lambda _: None),
                       patch.object(p._opener, "open", side_effect=AssertionError("No network in tests"))):
            scoped.start()
            self.addCleanup(scoped.stop)

    def execute(self, expected=0, day=DAY):
        (self.root / "meta.json").write_bytes(p.encode(self.meta))
        logs = io.StringIO()
        with contextlib.redirect_stdout(logs):
            rc = p.main([str(self.root), str(self.receipts), day])
        self.assertEqual(rc, expected, logs.getvalue())
        for path in self.receipts.iterdir():
            self.assertNotIn("FAKE-", path.read_text())
        self.assertNotIn("FAKE-", logs.getvalue())
        return logs.getvalue()

    def test_normal_insert_and_idempotency(self):
        self.execute()
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))
        self.assertEqual(self.fake.thumbs, [PAIR[0]])
        self.assertEqual(self.fake.updates, [])
        receipt = json.loads((self.receipts / (DAY + ".json")).read_text())
        self.assertEqual(receipt["status"], "verified")
        for kind, vid, hour in zip(p.KINDS, PAIR, [10, 16]):
            row = self.fake.db[vid]
            self.assertIn(receipt[kind]["marker"], row["snippet"]["tags"])
            self.assertEqual(row["status"]["publishAt"], f"{DAY}T{hour}:00:00Z")
            self.assertTrue(row["status"]["containsSyntheticMedia"])
            self.assertFalse(row["status"]["selfDeclaredMadeForKids"])
            self.assertEqual(row["snippet"]["categoryId"], "10")
        self.assertIn("https://www.youtube.com/watch?v="+PAIR[0], self.fake.db[PAIR[1]]["snippet"]["description"])

    def test_missing_google(self):
        del os.environ[p.SECRETS[2]]
        self.assertIn("authorization missing", self.execute(1))
        self.assertFalse(self.fake.log)

    def test_wrong_registered_channel(self):
        os.environ[p.SECRETS[3]] = "other"
        self.assertIn("Wrong registered", self.execute(1))
        self.assertFalse(self.fake.log)

    def test_wrong_oauth_owner(self):
        self.fake.owner = "other"
        self.assertIn("different channel", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_wrong_anchor(self):
        self.fake.db[p.ORIGINAL]["snippet"]["channelId"] = "other"
        self.assertIn("original release", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_wrong_source(self):
        self.fake.db[SOURCE]["snippet"]["title"] = "Other song"
        self.assertIn("artist or track", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_future_only(self):
        self.clock += dt.timedelta(hours=6)
        self.assertIn("window closed", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_wider_scope_stages_both_first(self):
        self.fake.granted = ["youtube.force-ssl"]
        self.fake.pending = True
        self.execute()
        self.assertEqual(self.fake.updates, list(PAIR))

    def test_resume_only_missing_status(self):
        self.fake.granted = ["youtube.force-ssl"]
        self.fake.fail_second_update = True
        self.execute(1)
        self.fake.fail_second_update = False
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))
        self.assertEqual(self.fake.updates, list(PAIR))

    def test_thumbnail_recovery(self):
        self.fake.fail_thumb = True
        self.execute(1)
        self.fake.fail_thumb = False
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_missing_second_session(self):
        self.fake.fail_session = True
        self.execute(1)
        self.fake.fail_session = False
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_duplicate_from_other_publisher(self):
        self.fake.db["another1234"] = entry(NAME + " (Official Dance Video)", "another1234")
        self.assertIn("existing performance", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_occupied_slot(self):
        other = entry("Another song", "another1234")
        other["status"]["publishAt"] = DAY + "T18:00:00+02:00"
        self.fake.db["another1234"] = other
        self.assertIn("occupies this slot", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_stale_receipts_recovered_from_second_page(self):
        self.execute()
        (self.receipts / (DAY+".json")).unlink()
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_conflicting_day_or_release(self):
        self.execute()
        self.assertIn("another date", self.execute(1, day="2027-01-21"))
        self.meta["id"] = "mtr074"
        self.assertIn("different release", self.execute(1))
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_ambiguous_commit(self):
        self.fake.lose_final = True
        self.execute(1)
        self.fake.lose_final = False
        self.fake.hide_recent = True
        self.assertIn("Ambiguous upload", self.execute(1))
        self.assertEqual(self.fake.uploads, [PAIR[0]])
        self.fake.hide_recent = False
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_rejection(self):
        self.fake.fail_processing = True
        self.assertIn("rejected", self.execute(1))
        self.assertEqual(self.fake.uploads, [PAIR[0]])

    def test_ignored_schedule(self):
        self.fake.suppress_schedule = True
        self.assertIn("scheduling confirmation", self.execute(1))
        self.assertEqual(self.fake.uploads, [PAIR[0]])

    def test_interrupted_network_probes_same_session(self):
        self.fake.fail_network = True
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))
        self.assertEqual(len([u for m, u in self.fake.log if m == "POST" and "resumable" in u]), 2)

    def test_missing_or_identical_media(self):
        (self.root / "short.mp4").write_bytes((self.root/"full.mp4").read_bytes())
        self.assertIn("Identical media", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_owner_readback_lag(self):
        self.fake.defer_visible = 2
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))

    def test_multi_chunk_upload(self):
        with (self.root / "full.mp4").open("wb") as f:
            f.truncate((16 << 20) + 20)
        self.execute()
        self.assertEqual(self.fake.offsets, [0, 8 << 20, 16 << 20, 0])

    def test_missing_video_id(self):
        self.meta.pop("original_video_id")
        self.assertIn("release identity", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_private_source(self):
        self.fake.db[SOURCE]["status"]["privacyStatus"] = "private"
        self.assertIn("track mismatch", self.execute(1))
        self.assertFalse(self.fake.uploads)

    def test_incorrect_upload_channel(self):
        self.fake.misroute = True
        self.assertIn("Incorrect channel", self.execute(1))
        self.assertFalse(self.fake.thumbs)
        self.assertEqual(self.fake.uploads, [PAIR[0]])

    def test_irrecoverable_processing_timeout(self):
        self.fake.pending = True
        original = self.fake.__class__.__call__
        def never_processed(*args, **kwargs):
            code, head, body = original(self.fake, *args, **kwargs)
            return code, head, body.replace(b'"processed"', b'"uploaded"')
        with patch.object(p, "http", side_effect=never_processed):
            self.assertIn("Processing pending", self.execute(1))
        self.execute()
        self.assertEqual(self.fake.uploads, list(PAIR))


class TestTransport(unittest.TestCase):
    def test_network_failure_sanitized(self):
        with patch.object(p._opener, "open", side_effect=OSError("sensitive")):
            self.assertEqual(p.http("GET", p.API+"videos"), (0, {}, b""))


if __name__ == "__main__":
    unittest.main()
