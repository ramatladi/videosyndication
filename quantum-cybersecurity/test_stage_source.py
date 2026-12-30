import unittest
from stage_source import source_base, CHANNEL_ID

SLUG = "qcy-2026-12-30-short-expired-certificate"
SHA = "a" * 64
COMMIT = "b" * 40


class StageSourceTests(unittest.TestCase):
    def call(self, tag="", commit="", slug=SLUG, vs=SHA, ts=SHA, channel=CHANNEL_ID):
        return source_base(slug, tag, commit, vs, ts, channel)

    def test_existing_release_route(self):
        self.assertEqual(self.call(tag="quantum-2026-12-30"),
                         "https://github.com/ramatladi/videosyndication/releases/download/quantum-2026-12-30")

    def test_exact_commit_route(self):
        self.assertEqual(self.call(commit=COMMIT),
                         f"https://raw.githubusercontent.com/ramatladi/videosyndication/{COMMIT}/quantum-cybersecurity/2026-12-30/approved")

    def test_rejects_missing_or_ambiguous_source(self):
        for tag, commit in [("", ""), ("valid", COMMIT)]:
            with self.subTest(tag=tag, commit=commit), self.assertRaises(ValueError):
                self.call(tag=tag, commit=commit)

    def test_rejects_unpinned_or_malicious_sources(self):
        for tag, commit in [("../bad", ""), ("..", ""), ("https://wrong.example", ""),
                            ("", "main"), ("", "b" * 7), ("", "b" * 40 + "/../")]:
            with self.subTest(tag=tag, commit=commit), self.assertRaises(ValueError):
                self.call(tag=tag, commit=commit)

    def test_rejects_wrong_channel_and_bad_hashes(self):
        for kw in [{"channel": "UC" + "1" * 22}, {"vs": ""}, {"ts": "not-a-hash"}]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.call(commit=COMMIT, **kw)

    def test_rejects_wrong_slug(self):
        for slug in ["qcy-2026-12-30-short-../x", "other-2026-12-30-short-topic",
                     "qcy-2026-12-30-short-a?b", "qcy-2026-12-30-LONG-topic"]:
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                self.call(commit=COMMIT, slug=slug)


if __name__ == "__main__":
    unittest.main()
