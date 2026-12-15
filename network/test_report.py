import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from network.report import report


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
            data["items"].append(data["items"][0])
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report(root, now)
            path.write_text(json.dumps({**data, "source": "swapped"}))
            with self.assertRaisesRegex(ValueError, "different"):
                report(root, now)


if __name__ == "__main__":
    ReportTest.registry = Path(sys.argv.pop())
    unittest.main()
