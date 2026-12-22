import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import viral_stage as stage
from channel import Blocked,CHANNEL
from intake import sha


def project():
    return dict(action="stage",id="viral-final-step",day="2030-01-16",
                tag="eyw-viral-final-step-1234567890abcdef",rights_checked=True,approved=True,
                qa_passed=True,full_duration=103,short_duration=40)


class ViralTransfer(unittest.TestCase):
    def test_check_does_not_stage(self):
        self.assertIsNone(stage.validate({"action":"check"}))
        with self.assertRaises(Blocked):
            stage.validate({"action":"check","id":"unapproved"})

    def test_safe_recipe(self):
        r = project()
        for change in [dict(id="../other"),dict(approved=False),dict(rights_checked=False),
                       dict(qa_passed=False),dict(tag="foreign")]:
            with self.assertRaises(Blocked):
                stage.validate(dict(r,**change))

    def test_pin(self):
        r = project()
        with tempfile.TemporaryDirectory() as root, patch.object(stage,"HERE",Path(root)):
            path = Path(root)/"viral"/r["id"]/"render.py"
            path.parent.mkdir(parents=True)
            path.write_text("# reviewed recipe")
            r["renderer_sha256"] = sha(path)
            stage.validate(r)
            path.write_text("# replaced")
            with self.assertRaises(Blocked):
                stage.validate(r)

    def test_receipt(self):
        r = project()
        data = dict(r,channel=CHANNEL,brand=7321327,instagram="everythingyouwantglobal",
                    tiktok="everythingyouwant_tv",facebook="100728725356141")
        for i,kind in enumerate(("full","short"),start=1):
            data[kind] = {n:dict(copied=True,verified=True,status="SCHEDULED",post=i,video=str(i)*11)
                          for n in ("youtube","instagram","tiktok","facebook")}
        stage.check_receipt(r,data)
        data["short"]["youtube"]["video"] = "1"*11
        with self.assertRaises(Blocked):
            stage.check_receipt(r,data)
        data["short"]["youtube"]["video"] = "2"*11
        data["full"]["facebook"]["copied"] = False
        with self.assertRaises(Blocked):
            stage.check_receipt(r,data)
