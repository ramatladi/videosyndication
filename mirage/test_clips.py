import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips  # noqa: E402
import describe  # noqa: E402
import hiphoprnb  # noqa: E402
import slideshow  # noqa: E402


class TimelineTest(unittest.TestCase):
    def covered(self, plan, xf):
        return sum(s for _, _, s in plan) - (len(plan) - 1) * xf

    def test_a_full_song_changes_picture_about_every_fifteen_seconds(self):
        plan = slideshow.timeline(4, [16, 28, 10], 179.0)
        self.assertAlmostEqual(179.0, self.covered(plan, slideshow.XF), places=3)
        self.assertLess(max(s for _, _, s in plan), 20)
        self.assertEqual(('photo', 0), plan[0][:2])
        self.assertEqual('photo', plan[-1][0])
        self.assertEqual([0, 1, 2], [i for k, i, _ in plan if k == 'clip'])
        self.assertEqual({0, 1, 2, 3}, {i for k, i, _ in plan if k == 'photo'})
        self.assertTrue(all(a[:2] != b[:2] for a, b in zip(plan, plan[1:])))

    def test_no_clip_plays_past_its_own_end(self):
        for _, index, s in (p for p in slideshow.timeline(4, [8.0, 60.0], 120.0) if p[0] == 'clip'):
            self.assertLess(s, [8.0, 60.0][index])

    def test_a_very_short_video_drops_clips_before_it_flickers(self):
        for dur in (12.0, 30.0, 45.0):
            plan = slideshow.timeline(4, [14, 14, 14], dur)
            self.assertAlmostEqual(dur, self.covered(plan, slideshow.XF), places=3)
            self.assertGreater(min(s for _, _, s in plan), slideshow.XF)

    def test_one_photo_and_no_clip_is_still_allowed(self):
        self.assertEqual([('photo', 0, 60.0)], slideshow.timeline(1, [], 60.0))


class PickTest(unittest.TestCase):
    def test_every_clip_is_4k_credited_and_from_pixabay(self):
        import json
        rows = json.load(open(os.path.join(clips.HERE, 'clips.json')))['clips']
        self.assertEqual(len(rows), len({c['id'] for c in rows}))
        for c in rows:
            self.assertTrue(c['url'].startswith(clips.HOST) and c['photographer'] and c['page'].startswith('https://pixabay.com/videos/'))
            self.assertGreaterEqual(max(map(int, c['size'].split('x'))), 3840)

    def test_a_heartbreak_song_never_shows_a_happy_couple(self):
        import json
        couples = {c['page'] for c in json.load(open(os.path.join(clips.HERE, 'clips.json')))['clips'] if c['mood'] == 'couple'}
        self.assertFalse(couples & {c['page'] for c in clips.pick('mtr099', 'video', 'heartbreak (the pain after)')})
        self.assertTrue(couples & {c['page'] for c in clips.pick('mtr099', 'video', 'falling in love')})

    def test_used_clips_wait_until_the_others_have_had_a_turn(self):
        first = clips.pick('mtr099', 'short', 'falling in love')
        again = clips.pick('mtr099', 'short', 'falling in love', [c['page'] for c in first])
        self.assertFalse({c['page'] for c in first} & {c['page'] for c in again})

    def test_a_failed_download_never_costs_the_release(self):
        def refused(*a, **k):
            raise subprocess.CalledProcessError(22, 'curl')
        self.assertEqual([], clips.fetch(clips.pick('mtr099', 'video'), '/tmp', refused))


class CreditTest(unittest.TestCase):
    def test_clips_are_credited_as_video_and_never_used_as_photos(self):
        clip = clips.pick('mtr099', 'video')[0]
        spec = {'title': 'X', 'theme': 'falling in love', 'photo': {'url': 'https://images.unsplash.com/a', 'page': 'https://unsplash.com/photos/a', 'photographer': 'P', 'extra': [clip]}}
        self.assertEqual(1, len(hiphoprnb.photos(spec)))
        text = describe.make('X', 'rnb', 'C', 90, 'video', 'Mood.', 'P', 'https://unsplash.com/photos/a', 'couple', 'Act', True, spec)['description']
        self.assertIn(f"🎥 {clip['photographer']} on Pixabay - {clip['page']}", text)
        self.assertNotIn(clip['page'], {c['page'] for c in hiphoprnb.clips_for(spec, 'mtr099', 'video')})


if __name__ == '__main__':
    unittest.main()
