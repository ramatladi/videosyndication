import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from network.report import PLATFORMS, report
from network.youtube import chosen_day, entries, public_report
from urllib.error import HTTPError
from unittest.mock import Mock


class ReportTest(unittest.TestCase):
    registry = Path("audit/scripts/channels.json")

    def test_month_boundary_states_and_source_integrity(self):
        now = datetime(2027, 1, 2, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            registry = root / "scripts/channels.json"
            if self.registry.exists():
                shutil.copy(self.registry, registry)
            else:
                data = {"editions": {"GB": "UC" + "0" * 22, **{f"E{i}": "UC" + str(i).zfill(22) for i in range(1, 21)}},
                        "brands": {f"B{i}": "UC" + str(i).zfill(22) for i in range(21, 27)}}
                registry.write_text(json.dumps(data))
            self.assertIn("27 sources, 0 receipts", report(root, now))
            path = root / "receipts/2026-12/GB.json"
            path.parent.mkdir(parents=True)
            data = {"source": json.loads(registry.read_text())["editions"]["GB"], "month": "2026-12",
                    "items": [{"platform": name, "time": "2026-12-31T12:00:00+00:00", "state": state,
                               "youtube": "abc"} for name, state in [("facebook", "verified"), ("rumble", "accepted"),
                                                                    ("odysee", "title-match"), ("vimeo", "review")]]}
            path.write_text(json.dumps(data))
            self.assertIn("4 receipts, 1 verified", report(root, now))
            new = {"instagram", "threads", "linkedin", "pinterest", "snapchat",
                   "bluesky", "mastodon", "tumblr"}
            self.assertEqual(len(PLATFORMS), 14)
            self.assertEqual(set(PLATFORMS), new | {"facebook", "vimeo", "dailymotion", "peertube",
                                                    "rumble", "odysee"})
            for name in sorted(new):
                data["items"].append({**data["items"][0], "platform": name,
                                      "state": "reserved" if name == "mastodon" else "verified"})
            path.write_text(json.dumps(data))
            text = report(root, now)
            self.assertIn("12 receipts, 8 verified.", text)
            self.assertIn("LinkedIn", text)
            self.assertNotIn("Telegram", text)
            lines = [ln for ln in text.splitlines() if ln.startswith("| [GB]")]
            self.assertEqual([line.count("|") for line in lines], [9, 8, 6])
            self.assertEqual([line.split("|")[-2].strip() for line in lines], ["1", "0", "1"])
            self.assertEqual(sum(line.count("1/1") for line in lines), 8)
            data["items"].append(data["items"][0])
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report(root, now)
            path.write_text(json.dumps({**data, "source": "swapped"}))
            with self.assertRaisesRegex(ValueError, "different"):
                report(root, now)

    def test_feed_matches_account_id_and_local_day(self):
        channel = "UC" + "g" * 22
        day = datetime(2026, 12, 16).date()
        data = (f'<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">'
                f'<entry><yt:channelId>{channel}</yt:channelId><yt:videoId>abc_DEF-123</yt:videoId>'
                f'<published>2026-12-15T22:01:00Z</published></entry></feed>').encode()
        self.assertEqual(entries(data, channel, day), ["abc_DEF-123"])
        self.assertEqual(entries(data.replace(b"22:01", b"21:59"), channel, day), [])
        for bad in [data.replace(channel.encode(), b"other"), data.replace(b"abc_DEF-123", b"../invalid"),
                    b"<!DOCTYPE root>" + data, b"<html/>"]:
            with self.assertRaises(ValueError):
                entries(bad, channel, day)

    def test_the_day_can_be_chosen(self):
        now = datetime(2026, 12, 23, 22, 30, tzinfo=timezone.utc)   # 00:30 on the 24th in South Africa
        self.assertEqual(str(chosen_day("", now)), "2026-12-24")
        self.assertEqual(str(chosen_day("yesterday", now)), "2026-12-23")
        self.assertEqual(str(chosen_day("2026-12-20", now)), "2026-12-20")
        for bad in ("2026-12-25", "23 Dec", "2026-12-20; ls"):
            with self.assertRaises(ValueError):
                chosen_day(bad, now)

    def test_channels_without_uploads_are_named(self):
        registry = {"editions": {f"E{i}": "UC" + str(i).zfill(22) for i in range(21)},
                    "brands": {f"B{i}": "UC" + str(i).zfill(22) for i in range(21, 27)}}
        blank = b'<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
        text = public_report(registry, datetime.now().date(), read=lambda _: blank, pause=lambda _: None)
        self.assertIn("Nothing listed for the day: E0, E1,", text)

    def test_a_passing_server_error_is_asked_again(self):
        registry = {"editions": {f"E{i}": "UC" + str(i).zfill(22) for i in range(21)},
                    "brands": {f"B{i}": "UC" + str(i).zfill(22) for i in range(21, 27)}}
        blank = b'<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
        busy = HTTPError("", 503, "Busy", {}, None)
        read = Mock(side_effect=[busy, busy] + [blank] * 27)
        self.assertIn("Read 27 of 27", public_report(registry, datetime.now().date(), read=read, pause=lambda _: None))
        read = Mock(side_effect=HTTPError("", 503, "Busy", {}, None))
        text = public_report(registry, datetime.now().date(), read=read, pause=lambda _: None)
        self.assertEqual((read.call_count, text.count("Unavailable (HTTP 503)")), (108, 27))

    def test_quota_response_stops_future_reads_without_reporting_zero_uploads(self):
        registry = {"editions": {f"E{i}": "UC" + str(i).zfill(22) for i in range(21)},
                    "brands": {f"B{i}": "UC" + str(i).zfill(22) for i in range(21, 27)}}
        read = Mock(side_effect=HTTPError("", 429, "Slow down", {}, None))
        text = public_report(registry, datetime.now().date(), read=read, pause=lambda _: None)
        read.assert_called_once()
        self.assertEqual(text.count("Not checked"), 26)
        self.assertIn("Unavailable (HTTP 429)", text)
        self.assertNotIn("0 listed", text)


if __name__ == "__main__":
    ReportTest.registry = Path(sys.argv.pop())
    unittest.main()
