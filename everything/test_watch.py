import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
import watch

NOW = dt.datetime(2030, 1, 15, 20, 7, tzinfo=watch.SAST)
BOOKED = {f"2030-01-16/music/{kind}": {"video": "abcdefghijk"} for kind in ("full", "short")}


class Watch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.films = Path(tmp.name); (self.films / "queue").mkdir()
        self.stage("2030-01-14")

    def stage(self, day):
        (self.films / "metricool-request.json").write_text(json.dumps({"day": day}))

    def say(self, bookings):
        return watch.report(bookings, self.films, NOW)

    def test_a_booked_day_passes_and_a_half_booked_or_reserved_one_fails(self):
        self.assertTrue(self.say(BOOKED)[1])
        text, good = self.say({**BOOKED, "2030-01-16/music/short": {"state": "reserved"}})
        self.assertFalse(good); self.assertIn("No music short", text)

    def test_other_uploads_do_not_count_as_music(self):
        self.assertFalse(self.say({"2030-01-16/viral/full": {"video": "x"}, "2030-01-16/viral/short": {"video": "x"}})[1])

    def test_it_names_the_step_that_stopped(self):
        plan = self.films / "queue" / "2030-01-16.json"
        self.assertIn("no plan was written", self.say({})[0])
        plan.write_text('{"approved": false}'); self.assertIn("not approved", self.say({})[0])
        plan.write_text('{"approved": true}'); self.assertIn("never staged", self.say({})[0])
        self.stage("2030-01-16"); self.assertIn("not booked on YouTube", self.say({})[0])


if __name__ == "__main__":
    unittest.main()
