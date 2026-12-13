import datetime as dt, json, unittest, tempfile
from pathlib import Path
from pick import choose, SAST

class TestQueue(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"films"
        for f in ("queue","receipts"): (self.root/f).mkdir(parents=True)
        self.clock=dt.datetime(2026,12,15,5,0,tzinfo=SAST)
        sample=dict(artist="Act",title="Title")
        (self.root.parent/"ledger.json").write_text(json.dumps({"releases":[dict(**sample,release="mtr073",generated=dict(audio_url="test"))]}))
        self.meta=dict(**sample,id="mtr073")
    def queue(self,date="2026-12-15",approved=True):
        p=self.root/"queue"/(date+".json")
        p.write_text(json.dumps(dict(date=date,approved=approved,meta=self.meta,track=dict(url="test"))))
    def test_queue(self):
        self.assertEqual(choose(self.root,self.clock),"")
        self.queue("2026-12-16")
        self.assertEqual(choose(self.root,self.clock),"2026-12-16")
        self.queue()
        self.assertEqual(choose(self.root,self.clock),"2026-12-15")
    def test_no_backfill(self):
        self.queue()
        self.assertEqual(choose(self.root,self.clock.replace(hour=13)),"")
        self.assertEqual(choose(self.root,self.clock.replace(day=16)),"")
    def test_no_unapproved(self):
        self.queue(approved=False)
        self.assertEqual(choose(self.root,self.clock),"")
    def test_no_wrong_title(self):
        self.meta.update(title="Another")
        self.queue()
        with self.assertRaises(ValueError): choose(self.root,self.clock)
    def test_duplicate(self):
        self.queue()
        data={"id":"mtr073","status":"verified","date":"2026-12-15"}
        (self.root/"receipts"/"2026-12-15.json").write_text(json.dumps(data))
        self.assertEqual(choose(self.root,self.clock),"")
        self.queue("2026-12-16")
        with self.assertRaises(ValueError): choose(self.root,self.clock)
