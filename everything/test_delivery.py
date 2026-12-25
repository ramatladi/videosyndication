import copy
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
import channel as ch
import intake as it
import publish as pub

NOW = it.clock("2030-01-16T09:00:00+02:00")
URL = "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=session"
VID = "abcdefghijk"


def request():
    r = dict(action="schedule", series="viral",channel=ch.CHANNEL,id="viral-corner",day="2030-01-16",
             approved=True, rights_checked=True,qa_passed=True,formats=["full","short"])
    for kind,duration,slot in [("full",112,14),("short",30,20)]:
        r[kind] = dict(title="Story "+kind,description="Film credits",tags=["dance"],duration=duration,
                       synthetic=False,sha256=("a" if kind=="full" else "b")*64,
                       at=f"2030-01-16T{slot}:00:00+02:00",
                       url="https://static.metricool.com/planner/203001/7321327-file-"+kind+".mp4")
    return r


def response(job):
    v = pub.body(job)
    v["id"] = VID
    v["snippet"]["channelId"] = ch.CHANNEL
    v["status"]["uploadStatus"] = "processed"
    return v


class Niche(unittest.TestCase):
    def test_only_music_videos_are_taken(self):
        it.check_open("music")
        with self.assertRaisesRegex(ch.Blocked,"music videos only"):
            it.check_open("viral")
        with tempfile.TemporaryDirectory() as root, self.assertRaisesRegex(ch.Blocked,"music videos only"):
            it.prepare(request(),Path(root)/"edits")


class Identity(unittest.TestCase):
    def test_missing_grant(self):
        with self.assertRaisesRegex(ch.Blocked,"consent"):
            ch.credentials({"YT_SK_CLIENT_ID":"test","YT_SK_CLIENT_SECRET":"test"})

    def test_wrong_registration(self):
        with self.assertRaises(ch.Blocked):
            ch.credentials({"EYW_YOUTUBE_OAUTH":json.dumps({"channel_id":"different"})})

    def test_other_channel_id_or_handle_or_more_than_one(self):
        for channel_id,handle,next_page in [("another",ch.HANDLE,None),(ch.CHANNEL,"@another",None),
                                           (ch.CHANNEL,ch.HANDLE,"more")]:
            data = dict(items=[dict(id=channel_id,snippet=dict(customUrl=handle))],nextPageToken=next_page)
            with patch.object(ch,"http",return_value=(200,{},pub.encode(data))), self.assertRaises(ch.Blocked):
                ch.identity("test")

    def test_small_scope(self):
        with patch.object(ch,"credentials",return_value=["x"]*3), patch.object(ch,"http",return_value=(
                200,{},pub.encode(dict(access_token="x",scope=ch.SCOPE+"youtube.upload")))):
            with self.assertRaises(ch.Blocked):
                ch.authorize({})

    def test_valid_channel(self):
        info = dict(items=[dict(id=ch.CHANNEL,snippet=dict(customUrl=ch.HANDLE.lower()),
                        contentDetails=dict(relatedPlaylists=dict(uploads="expected")))])
        token = dict(access_token="test",scope=" ".join(ch.EXPECTED))
        with patch.object(ch,"credentials",return_value=["x"]*3), patch.object(ch,"http",side_effect=[
                (200,{},pub.encode(token)),(200,{},pub.encode(info))]):
            self.assertEqual(ch.authorize({}),("test","expected"))


class Gates(unittest.TestCase):
    def test_unreviewed(self):
        for gate in ["rights_checked","approved","qa_passed","channel","action","formats"]:
            with self.assertRaises(ch.Blocked):
                it.jobs(dict(request(),**{gate:False}),NOW)

    def test_expired(self):
        with self.assertRaises(ch.Blocked):
            it.jobs(request(),NOW+timedelta(hours=5))

    def test_bad_times(self):
        for t in ["14:00:00Z","14:00:00","12:00:00+02:00","18:00:00+02:00","20:00:00+02:00"]:
            r = request()
            r["full"]["at"] = r["day"]+"T"+t
            with self.assertRaises(ch.Blocked):
                it.jobs(r,NOW)

    def test_source_allowlist_and_disclosure(self):
        for field,value in [("url","https://example.org/video.mp4"),("sha256","invalid"),("synthetic","false"),
                            ("url","https://static.metricool.com/planner/203001/1234-file-1.mp4")]:
            r = request()
            r["short"][field] = value
            with self.assertRaises(ch.Blocked):
                it.jobs(r,NOW)

    def test_old_music(self):
        for rid in ["mtr067","mtr071","mtr073"]:
            r = dict(request(),id=rid,series="music",tag="mirage-"+rid+"-"+"a"*16)
            with self.assertRaises(ch.Blocked):
                it.jobs(r,NOW)

    def test_music_disclosure_and_fixed_times(self):
        plan = dict(meta=request(),full={"duration":201},short={"duration":40})
        with patch.object(it,"music_plan",return_value=plan):
            work = it.jobs(dict(request(),id="mtr100",series="music"),NOW)
            self.assertEqual([it.clock(j["at"]).hour for j in work],[12,18])
            for j in work:
                payload = pub.body(j)
                self.assertEqual(payload["snippet"]["categoryId"],"10")
                self.assertTrue(payload["status"]["containsSyntheticMedia"])
                self.assertEqual(payload["status"]["privacyStatus"],"private")
                self.assertIn("Mureka",payload["snippet"]["description"])

    def test_viral_status(self):
        job = it.jobs(request(),NOW)[0]
        self.assertFalse(pub.body(job)["status"]["containsSyntheticMedia"])
        self.assertEqual(pub.body(job)["snippet"]["categoryId"],"24")
        v = response(job)
        del v["status"]["containsSyntheticMedia"]
        self.assertEqual(pub.review(job,v),"scheduled")
        v["status"]["privacyStatus"] = "public"
        with self.assertRaises(ch.Blocked):
            pub.review(job,v)

    def test_duplicate_on_channel(self):
        a,b = it.jobs(request(),NOW)
        v = response(a)
        self.assertTrue(pub.conflict(a,[v]))
        self.assertFalse(pub.conflict(b,[v]))
        v["snippet"]["title"] = "changed"
        v["status"].pop("publishAt")
        self.assertTrue(pub.conflict(a,[v]))

    def test_reservation(self):
        j = pub.Journal.__new__(pub.Journal)
        a,b = it.jobs(request(),NOW)
        entry = dict(id=a["id"],channel=ch.CHANNEL,kind="full",state="reserved",at=a["at"],
                     sha256="1",synthetic=False)
        j.rows = {a["key"]:entry}
        self.assertIs(j.check(a,"1"),entry)
        with self.assertRaises(ch.Blocked):
            j.check(a,"2")
        with self.assertRaises(ch.Blocked):
            j.check(b,"1")
        client = Mock()
        with self.assertRaises(ch.Blocked):
            pub.send(client,j,a,Path("."),"1",entry)
        client.insert.assert_not_called()

    @patch.dict(os.environ,GITHUB_RUN_ID="100")
    @patch.object(pub,"check_current")
    @patch.object(pub,"check_time")
    def test_first_upload_then_idempotent_replay(self,*unused):
        client,journal = Mock(),Mock()
        a = it.jobs(request(),NOW)[0]
        original = response(a)
        readback = copy.deepcopy(original)
        readback["status"].pop("containsSyntheticMedia")
        client.insert.return_value = original
        client.videos.return_value = {VID:readback}
        states = []
        journal.save.side_effect = lambda key,row: states.append(copy.deepcopy(row))
        pub.send(client,journal,a,Path("."),"1",None)
        self.assertEqual([r["state"] for r in states],["reserved","received","scheduled"])
        self.assertTrue(states[-1]["disclosure_confirmed"])
        pub.send(client,journal,a,Path("."),"1",states[-1])
        client.insert.assert_called_once()

    def test_reject_foreign_session(self):
        with self.assertRaises(ch.Blocked):
            pub.transfer(URL.replace("googleapis.com","googleapis.com.example.org"),Path("missing"),{})

    def test_interrupted_chunk(self):
        with tempfile.TemporaryDirectory() as d, patch.object(pub.time,"sleep"), patch.object(pub,"http") as send:
            p = Path(d)/"video"
            p.write_bytes(b"abcdef")
            send.side_effect = [(0,{},b""),(308,{"Range":"bytes=0-2"},b""),(201,{},b'{"id":"ok"}')]
            self.assertEqual(pub.transfer(URL,p,{}),{"id":"ok"})
            self.assertEqual(send.call_args_list[1].args[2]["Content-Range"],"bytes */6")
            self.assertEqual(send.call_args_list[-1].args[3],b"def")

    def test_fails_after_lost_session(self):
        with tempfile.TemporaryDirectory() as d, patch.object(pub,"http",return_value=(404,{},b"")) as send:
            p = Path(d)/"video"
            p.write_bytes(b"abcdef")
            with self.assertRaises(ch.Blocked):
                pub.transfer(URL,p,{})
            self.assertEqual(send.call_count,1)
