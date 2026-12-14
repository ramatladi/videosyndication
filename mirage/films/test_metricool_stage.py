"""Exercise staging without a live post or a network call."""
import json
from pathlib import Path
import tempfile
import unittest

from metricool_stage import validate

class TestTransfers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"films"
        for folder in ["queue", "receipts", "metricool-receipts"]:
            (self.root / folder).mkdir(parents=True)
        self.req = dict(action="stage", id="mtr073", tag="mirage-mtr073-f0a58957024a01bc", day="2026-12-14")
        self.plan = dict(date=self.req["day"], approved=True, meta=dict(id="mtr073", artist="Act", title="Song"), track=dict(url="recording"))
        self.file = self.root/"queue"/"2026-12-14.json"
        self.file.write_text(json.dumps(self.plan))
        song = dict(release="mtr073", artist="Act", title="Song", generated=dict(audio_url="recording"))
        (self.root.parent/"ledger.json").write_text(json.dumps({"releases":[song]}))
        def record(hour,vid,num):
            base=dict(status="PENDING", copied=True, disclosed=True, scheduled="2026-12-14T"+hour+":00:00+02:00")
            return dict(youtube=dict(base, video=vid, youtube_verified=True, status="SCHEDULED"),
                        instagram=dict(base, post=num), tiktok=dict(base, post=num))
        self.confirm = dict(date=self.req["day"], id="mtr073", tag=self.req["tag"], brand="7321327",
                            channel="UCbAutdaZ5GSTxrA8i8-ayTA",instagram="everythingyouwantglobal", tiktok="everythingyouwant_tv",
                            full=record("12","abcdefghijk",1234),short=record("18","12345678901",1235))
        (self.root/"everything-receipts").mkdir()
        self.receipt = self.root/"everything-receipts"/"2026-12-14.json"

    def test_allow_reviewed_transfer_only(self):
        self.assertEqual(validate(self.root, self.req)["rid"], "mtr073")
        for change in [dict(approved=False),dict(track=dict(url="another")),dict(date="2026-12-15")]:
            self.file.write_text(json.dumps(dict(self.plan, **change)))
            self.assertRaises(ValueError, validate, self.root, self.req)

    def test_compact_only_current_reviewed_release_before_retirement(self):
        req=dict(self.req, action="compact")
        self.assertEqual(validate(self.root,req)["action"],"compact")
        self.assertRaises(ValueError,validate,self.root,dict(req,tag="unreviewed"))
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertRaises(ValueError,validate,self.root,req)

    def test_forbid_tag_substitution_and_arbitrary_paths(self):
        for change in [dict(tag="main"),dict(tag="mirage-mtr067-f0a58957024a01bc"),dict(day="../queue"),dict(id="mtr073\n"),dict(action="post")]:
            self.assertRaises(ValueError, validate, self.root, dict(self.req, **change))

    def test_stop_on_either_receipt(self):
        for folder in ["receipts","metricool-receipts"]:
            path=self.root/folder/"2026-12-14.json"
            path.write_text(json.dumps(self.confirm))
            self.assertRaises(ValueError, validate, self.root, self.req)
            path.unlink()

    def test_no_retirement_before_two_distinct_confirmations(self):
        req=dict(self.req, action="retire")
        self.assertRaises(ValueError,validate,self.root,req)
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertEqual(validate(self.root,req)["action"], "retire")
        for change in [dict(channel="UCog0c7ed2gre4xO1nzibhoA"),dict(channel="UCnp_vLPmcwZu6NNAWSsOKmg"),
                       dict(brand="7593699"),dict(instagram="other"),dict(tiktok="other"),dict(tag="other"),
                       dict(short=self.confirm["full"]),dict(short={})]:
            self.receipt.write_text(json.dumps(dict(self.confirm, **change)))
            self.assertRaises(ValueError,validate,self.root,req)

    def test_verify_six_receipts_and_protect_partial_transfers(self):
        req=dict(self.req, action="retire")
        for kind in ["full","short"]:
            for network in ["instagram","tiktok","youtube"]:
                for change in [dict(copied=False),dict(disclosed=False),dict(status="ERROR"),
                               dict(scheduled="2026-12-14T01:00:00+02:00")]:
                    data=json.loads(json.dumps(self.confirm))
                    data[kind][network].update(change)
                    self.receipt.write_text(json.dumps(data))
                    self.assertRaises(ValueError,validate,self.root,req)
        for network in ["instagram","tiktok","youtube"]:
            data=json.loads(json.dumps(self.confirm))
            field="video" if network=="youtube" else "post"
            data["short"][network][field]=data["full"][network][field]
            self.receipt.write_text(json.dumps(data))
            self.assertRaises(ValueError,validate,self.root,req)
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertRaises(ValueError, validate, self.root, self.req)
