import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hiphoprnb  # noqa: E402


def media(items):
    root = tempfile.mkdtemp()
    day = os.path.join(root, hiphoprnb.SERIES, '2026-12-22')
    os.makedirs(day)
    json.dump({'items': [{'release': r, 'format': k, 'standard': s} for r, k, s in items]},
              open(os.path.join(day, 'manifest.json'), 'w'))
    return root


class OwedTest(unittest.TestCase):
    def test_a_video_held_back_by_the_daily_cap_is_still_owed(self):
        """22 Dec 2026: mtr080 used the day's video, so mtr082 got only its Short."""
        done = hiphoprnb.staged(media([('mtr080', 'video', '4k'), ('mtr080', 'short', '4k'), ('mtr082', 'short', '4k')]))
        self.assertEqual(['video'], hiphoprnb.owed('mtr082', done))
        self.assertEqual([], hiphoprnb.owed('mtr080', done))
        self.assertEqual(['video', 'short'], hiphoprnb.owed('mtr083', done))

    def test_a_finished_release_is_never_made_again(self):
        done = hiphoprnb.staged(media([('mtr082', 'short', '4k'), ('mtr082', 'video', '4k')]))
        self.assertEqual([], hiphoprnb.owed('mtr082', done))

    def test_older_gaps_stay_empty(self):
        done = hiphoprnb.staged(media([('mtr070', 'short', '4k'), ('mtr074', 'short', '4k')]))
        self.assertEqual([], hiphoprnb.owed('mtr070', done) + hiphoprnb.owed('mtr074', done))


if __name__ == '__main__':
    unittest.main()
