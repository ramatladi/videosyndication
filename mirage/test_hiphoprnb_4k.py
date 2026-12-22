import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hiphoprnb_4k import HOLD, lyric_timeline  # noqa: E402


def merged(listing):
    out = []
    for png, seconds in listing:
        if out and out[-1][0] == png:
            out[-1][1] += seconds
        else:
            out.append([png, seconds])
    return [(png, round(seconds, 3)) for png, seconds in out]


class LyricTimelineTest(unittest.TestCase):
    def test_a_long_intro_is_split_and_the_picture_is_unchanged(self):
        """mtr080: the first lyric starts after 25.6 s."""
        events = [(25.6, 26.0, 'a'), (26.0, 29.3, 'b'), (40.0, 41.0, 'c')]
        listing = lyric_timeline(events, 60.0, 'blank')
        self.assertLessEqual(max(seconds for _, seconds in listing), HOLD * 1.5)
        self.assertGreater(min(seconds for _, seconds in listing), 0)
        self.assertAlmostEqual(60.0, sum(seconds for _, seconds in listing), places=3)
        self.assertEqual([('blank', 25.6), ('a', 0.4), ('b', 3.3), ('blank', 10.7), ('c', 1.0), ('blank', 19.0)], merged(listing))

    def test_overlapping_and_late_lines_never_overrun_the_song(self):
        listing = lyric_timeline([(1.0, 3.0, 'a'), (2.0, 9.0, 'b'), (12.0, 13.0, 'late')], 5.0, 'blank')
        self.assertEqual([('blank', 1.0), ('a', 2.0), ('b', 2.0)], merged(listing))


if __name__ == '__main__':
    unittest.main()
