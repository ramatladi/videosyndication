"""Isolated, credentialless regression tests for Best Earthly Memes titles and descriptions (28 Dec 2026).
Reads only the committed specs (no network, no Metricool, no publishing). Run: python3 -m unittest test_bem_specs"""
import glob, json, os, re, sys, unittest
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import title_guard, post_text

CREDIT = re.compile(r'^Music: "[^"]+" by [^()]+ \(Mirage Tropical Records\)$', re.M)
BANNED = re.compile(r'\b(trend|trending|viral|inspired by|based on|remake|parody|AI|generated|render|script|automation)\b', re.I)
WITHDRAWN = {'bem001', 'bem002', 'bem003', 'bem004'}   # old format, never uploaded


def specs():
    for p in sorted(glob.glob(os.path.join(ROOT, 'bem', 'specs', 'bem*.json'))):
        name = os.path.basename(p)[:-5]
        if name.split('_')[0] not in WITHDRAWN:
            with open(p) as f: yield name, json.load(f)


class BemTitles(unittest.TestCase):
    def test_every_title_passes_the_guard_and_the_format(self):
        for name, ep in specs():
            with self.subTest(name):
                t = ep['youtube_title']
                self.assertLessEqual(len(t), 90)
                self.assertEqual(title_guard.title_faults(t), [], t)
                self.assertEqual(t.endswith('#shorts'), ep['format'] == 'short', t)
                self.assertNotRegex(t, BANNED)

    def test_guard_holds_bad_titles(self):   # negative cases: cut off, unfinished, broken characters
        for bad in ('My coworker won the right to work from home. On Friday the whole office came over to the',
                    'He planned a $3,000 New Year\'s Eve proposal. I asked him first, over \ufffd',
                    'My aunt spent 3 days on a puzzle. The last piece was my...'):
            with self.subTest(bad):
                self.assertNotEqual(title_guard.title_faults(bad), [])


class BemDescriptions(unittest.TestCase):
    def test_description_has_moral_credit_and_general_hashtags(self):
        for name, ep in specs():
            with self.subTest(name):
                d = ep['description']
                self.assertIn('\nMoral: ', d)
                self.assertRegex(d, CREDIT)
                tags = d.strip().splitlines()[-1].split()
                self.assertTrue(3 <= len(tags) <= 6 and all(x.startswith('#') for x in tags), tags)
                self.assertNotRegex(d, BANNED)

    def test_post_text_carries_the_whole_narration_and_fits(self):
        for name, ep in specs():
            with self.subTest(name):
                text = post_text.build(ep)
                self.assertLessEqual(len(text.encode()), 5000)
                for line in ep['lines']: self.assertIn(' '.join(line['text'].split()), text)

    def test_narrator_only_and_no_on_screen_text_fields(self):
        for name, ep in specs():
            with self.subTest(name):
                nar = [c['id'] for c in ep['cast'] if c.get('kind') == 'narrator']
                self.assertEqual(len(nar), 1)
                self.assertTrue(all(l['spk'] == nar[0] for l in ep['lines']))
                self.assertFalse(ep.get('intro') or ep.get('song_credit'))


QUOTE = re.compile(r'["\u201c\u201d]')   # quoted speech reads as character dialogue (reviewer, 25 Dec 2026)


def credit_matches_song(ep):
    """the description's music credit names the song and act of the hand-written Mirage spec that is actually played"""
    m = re.search(r'mtr\d+', ep.get('music_file', ''))
    if not m: return False
    song = json.load(open(os.path.join(ROOT, 'mirage', 'songs', m.group(0) + '.json')))
    return f'Music: "{song["title"]}" by {song["artist"]} (Mirage Tropical Records)' in ep['description']


class BemNarrationAndCredit(unittest.TestCase):   # added 30 Dec 2026
    def test_narration_never_quotes_a_character(self):
        for name, ep in specs():
            if name < 'bem021': continue   # rule enforced from bem021 on
            with self.subTest(name):
                for line in ep['lines']: self.assertNotRegex(line['text'], QUOTE)

    def test_quote_check_catches_dialogue(self):   # negative case
        self.assertRegex('Gideon said, "I know a shortcut."', QUOTE)

    def test_music_credit_matches_the_played_song(self):
        for name, ep in specs():
            if name < 'bem021': continue
            with self.subTest(name):
                self.assertTrue(credit_matches_song(ep), ep.get('music_file'))

    def test_credit_check_rejects_a_wrong_song(self):   # negative case
        ep = {'music_file': 'out/mtr015.master.wav', 'description': 'Music: "Silver Tideline" by Northline Arc (Mirage Tropical Records)'}
        self.assertFalse(credit_matches_song(ep))


if __name__ == '__main__':
    unittest.main()


class BemSetsAndSfx(unittest.TestCase):   # added 2 Jan 2027: every set a spec names exists; unknown sets are refused
    def setUp(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine'))
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bem'))
        import sets0102; self.s = sets0102

    def test_new_sets_draw(self):
        import cairo
        for name in self.s.NEW0102:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 64, 64); ctx = cairo.Context(surf); ctx.scale(0.03, 0.03); ctx.translate(500, 300)
            self.s.draw0102(ctx, name, 1.0)

    def test_unknown_set_is_refused(self):   # negative case
        import cairo
        ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8))
        with self.assertRaises(ValueError): self.s.draw0102(ctx, 'no_such_set', 0.0)

    def test_crash_sfx_is_defined(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine', 'audio.py')).read()
        self.assertIn("kind == 'crash'", src)
