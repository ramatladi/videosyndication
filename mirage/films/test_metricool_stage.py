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
        self.confirm = dict(date=self.req["day"], id="mtr073", tag=self.req["tag"], brand="7593699", channel="UCnp_vLPmcwZu6NNAWSsOKmg",
                            full=dict(post=1234, status="PUBLISHED", copied=True), short=dict(post=1235, status="PENDING", copied=True))
        self.receipt = self.root/"metricool-receipts"/"2026-12-14.json"

    def test_allow_reviewed_transfer_only(self):
        self.assertEqual(validate(self.root, self.req)["rid"], "mtr073")
        for change in [dict(approved=False),dict(track=dict(url="another")),dict(date="2026-12-15")]:
            self.file.write_text(json.dumps(dict(self.plan, **change)))
            self.assertRaises(ValueError, validate, self.root, self.req)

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
        for change in [dict(channel="other"),dict(brand="other"),dict(tag="other"),dict(short=self.confirm["full"]),
                       dict(short=dict(self.confirm["short"],copied=False)),dict(full=dict(self.confirm["full"],status="ERROR"))]:
            self.receipt.write_text(json.dumps(dict(self.confirm, **change)))
            self.assertRaises(ValueError,validate,self.root,req)


    def test_thumbnail_warning_needs_verified_youtube_result(self):
        req=dict(self.req, action="retire")
        entry=self.confirm["full"]
        entry.update(status="ERROR", warning="The YouTube post was published with some warnings: Could not upload video thumbnail.",
                     video="abcdefghijk",url="https://www.youtube.com/watch?v=abcdefghijk")
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertRaises(ValueError, validate, self.root, req)
        entry.update(youtube_verified=True)
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertEqual(validate(self.root, req)["action"], "retire")
        entry.update(warning="Upload failed")
        self.receipt.write_text(json.dumps(self.confirm))
        self.assertRaises(ValueError, validate, self.root, req)
