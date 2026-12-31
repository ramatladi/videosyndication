"""Sello, 31 Dec 2026: several pictures in every item that uses a picture."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ['x']
import sk  # noqa: E402


def product(pictures, junk=0):
    images = [{'src': f'https://cdn.shop/p{i}.png'} for i in range(pictures)] + [{'src': f'https://cdn.shop/award-{i}.png'} for i in range(junk)]
    return {'images': images, 'variants': [{'sku': 'S1', 'id': 1, 'available': True}]}


class PictureCountTest(unittest.TestCase):
    def test_badges_and_reviews_do_not_count_as_pictures(self):
        self.assertEqual(2, sk.picture_count(product(2, junk=5), 'S1'))
        self.assertEqual(0, sk.picture_count(product(0, junk=3), 'S1'))

    def test_a_kit_with_two_pictures_is_too_thin_for_a_video(self):
        """31 Dec 2026: Midrand's kit video showed one packshot for seven scenes in a row."""
        self.assertLess(sk.picture_count(product(2), 'S1'), sk.MIN_IMAGES['video'])
        self.assertGreaterEqual(sk.picture_count(product(4), 'S1'), sk.MIN_IMAGES['video'])


if __name__ == '__main__':
    unittest.main()
