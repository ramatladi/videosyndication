"""check_text: official product names keep the store's spelling, companions' names included (27 Dec 2026)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[:1]
import feature as Fe  # noqa: E402


def video(say, companions=()):
    return {'slug': 't', 'product_name': 'micro-pore mist 118ml', 'spoken_name': 'micro-pore mist 118 milliliters',
            'title': 'Dermalogica micro-pore mist 118ml routine', 'voice': 'af_heart', 'companions': list(companions),
            'scenes': [{'say': say}]}


COMPANION = {'product_name': 'powerbright moisturiser spf50', 'title': 'powerbright moisturiser spf50'}


class CheckText(unittest.TestCase):
    def test_companion_official_name_is_exempt(self):
        Fe.check_text(video('Micro-pore mist 118 milliliters, then powerbright moisturiser SPF fifty.', [COMPANION]))

    def test_british_spelling_outside_names_still_fails(self):
        with self.assertRaises(AssertionError):
            Fe.check_text(video('Micro-pore mist 118 milliliters, then a moisturiser of your choice.', [COMPANION]))

    def test_without_companion_the_name_is_not_exempt(self):
        with self.assertRaises(AssertionError):
            Fe.check_text(video('Micro-pore mist 118 milliliters, then powerbright moisturiser SPF fifty.'))


if __name__ == '__main__':
    unittest.main()
