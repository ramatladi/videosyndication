"""python3 -m unittest discover -s quantum -p 'test_*.py'   (no credentials, no network, no voice model)"""
import copy, json, re, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan_check as c, review, spread_sim  # noqa: E402

PLAN = json.loads((HERE / "plans/2026-12-30/video.json").read_text())
CHANNEL = "UCSHzx2UADFeezlB2h3HKuyg"


def broken(change):
    p = copy.deepcopy(PLAN); change(p); return " | ".join(c.problems(p))


class Plans(unittest.TestCase):
    def test_every_committed_plan_passes(self):
        for f in (HERE / "plans").glob("*/*.json"):
            self.assertEqual([], c.problems(json.loads(f.read_text()), c.rivals(f)), f)

    def test_facts_and_what_ifs_cannot_be_mixed(self):
        i = next(n for n, s in enumerate(PLAN["scenes"]) if s["status"] == "whatif")
        self.assertIn("does not call one", broken(lambda p: p["scenes"][i].update(say="Every machine locks in our simulation.", cues=[])))
        self.assertIn("does not say it is a simulation", broken(lambda p: p["scenes"][i].update(say="Now a what-if. Every machine locks.", cues=[])))
        self.assertIn("counterfactual as a confirmed fact", broken(lambda p: p["scenes"][0].update(say="Patching would have stopped it.", cues=[])))

    def test_sources_and_labels_are_required(self):
        self.assertIn("shows no source", broken(lambda p: p["scenes"][0].update(source="")))
        self.assertIn("not marked", broken(lambda p: p["scenes"][0].update(status="")))
        self.assertIn("official", broken(lambda p: p["source_links"].append("https://example.com/blog")))

    def test_operational_detail_is_refused(self):
        for bad in ("It used port 445.", "The EternalBlue tool.", "Run powershell now.", "Connect to 10.0.0.1 first."):
            self.assertIn("operational detail", broken(lambda p: p["scenes"][0].update(say=bad, cues=[])), bad)

    def test_an_incident_is_told_once_per_format(self):
        self.assertIn("already has a long plan", " ".join(c.problems(PLAN, [("old", dict(PLAN, seo_title="Another title for it"))])))


class Captions(unittest.TestCase):
    def test_captions_are_the_narration_and_never_split_initials(self):
        src = (HERE / "make.py").read_text(); word = re.search(r're\.finditer\(r"(.+?)", x\)\]      #', src).group(1)
        self.assertEqual(["two", "N H S", "trusts,", "in", "I T", "work", "Windows", "X P", "It", "was."], re.findall(word, "two N H S trusts, in I T work Windows X P It was."))


class Channel(unittest.TestCase):
    def test_everything_is_locked_to_one_channel_and_cannot_upload(self):
        ch = json.loads((HERE / "channel.json").read_text())
        self.assertEqual((CHANNEL, "@QuantumCybersecurityHQ", None), (ch["channel_id"], ch["handle"], ch["upload_route"]))
        code = "".join(f.read_text() for f in HERE.glob("*.py") if not f.name.startswith("test_")) + (HERE.parent / ".github/workflows/quantum-build.yml").read_text()
        for word in ("secrets.", "id-token", "youtube/v3", "refresh_token", "yt_publish", "UCDzutTIwngH6L7mmPuYSjPA", "COVALENTA", "ONLYNERDS"):
            self.assertNotIn(word, code)

    def test_no_other_publisher_looks_in_this_folder(self):
        for f in (HERE.parent / ".github/workflows").glob("*.yml"):
            if f.name != "quantum-build.yml":
                self.assertIsNone(re.search(r"--dirs\s+\S*quantum", f.read_text()), f.name)


class Review(unittest.TestCase):
    def item(self, **k):
        d = Path(tempfile.mkdtemp()); p = d / "quantum/2026-12-30/video"; p.mkdir(parents=True)
        (p / "manifest.json").write_text(json.dumps({"slug": "x", "sha256": "abc", "technical_gate": "passed", "status": "hold", "review": "pending"} | k)); return d, p / "manifest.json"

    def test_a_pass_never_releases(self):
        d, m = self.item(); review.main([str(d), "2026-12-30", "video", "pass", "--sha", "abc", "--notes", "ok"])
        it = json.loads(m.read_text()); self.assertEqual(("passed", "hold"), (it["review"], it["status"]))

    def test_wrong_file_or_failed_gate_cannot_pass(self):
        for k, sha in (({}, "other"), ({"technical_gate": "failed"}, "abc")):
            d, m = self.item(**k)
            with self.assertRaises(SystemExit):
                review.main([str(d), "2026-12-30", "video", "pass", "--sha", sha, "--notes", "ok"])
            self.assertEqual("pending", json.loads(m.read_text())["review"])


class Model(unittest.TestCase):
    def test_the_spoken_numbers_are_the_models_numbers(self):
        d = json.loads((HERE / "data/spread.json").read_text()); a = d["average_locked"]
        self.assertEqual((240, 10, 4), tuple(round(a[k]) for k in ("open", "patched", "zoned")))
        self.assertEqual((240, .85, 400), (d["machines"], d["patched_share"], d["runs"]))

    def test_the_picture_is_the_model(self):
        import numpy as np
        d = json.loads((HERE / "data/spread.json").read_text()); w = spread_sim.world(np.random.default_rng(d["seed"]))
        for k in spread_sim.CASES:
            self.assertEqual(d["locked_at"][k], spread_sim.spread(k, *w, d["seed"]).tolist())


if __name__ == "__main__":
    unittest.main()
