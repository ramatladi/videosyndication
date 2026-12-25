"""Real titles from the channels this repository publishes. Run: python3 -m unittest test_title_guard"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mirage'))
from title_guard import item_faults, title_faults


class TitleGuardTests(unittest.TestCase):
    def test_finished_story_titles_pass(self):
        for title in ('Scared of Dogs for 45 Years. Then One Moved In', 'My sister only buys new. Then Mom tried it on 🧥', 'This radar sees inside snow #shorts',
                      "Guess who they ran to 🐕 #shorts", 'Dad 👨‍👩‍👧 filmed our whole year. Then we played ours 🎥', 'Red Dresses & Emerald Water ❤️ #shorts',
                      'Dr English Amapiano - On The First Ring | Log Drum Groove | Love Song #shorts'):
            self.assertEqual([], title_faults(title), title)

    def test_cut_or_garbled_text_is_held(self):
        for title in ('Shoots in the January break, bookings in July: a', 'Holding a steady beat when the drum', 'A new serum for...', 'Caf\ufffd skin routine',
                      'Routine for dry skin and', 'x' * 101):
            self.assertTrue(title_faults(title), title)
        self.assertEqual(["description: broken character U+2047 (DOUBLE QUESTION MARK)"], item_faults('Winter skin routine', 'Apply ⁇ twice'))

    def test_songs_never_name_another_artist(self):
        import describe
        names = re.compile(r"drake|kendrick|sza|guetta|kygo|tyla|sheeran|black coffee|calvin harris|h\\.e\\.r|for fans of", re.I)
        for style in describe.HIT_REFS:
            for number, title in enumerate(('Say You Stayed', 'On The First Ring', 'Same Key, Same Door')):
                out = describe.make(title, style, 'A minor', 112, ('video', 'short')[number % 2], 'A new song.', 'Ana', 'https://pexels.com/1',
                                    artist='Dr English Amapiano', vocals=True, spec={'theme': 'missing you'})
                self.assertIsNone(names.search(str(out)), out['yt_title'])
                self.assertEqual([], title_faults(out['yt_title']))


if __name__ == '__main__':
    unittest.main()
