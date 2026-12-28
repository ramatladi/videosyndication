import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ['x']
import sk  # noqa: E402


class SplitListTest(unittest.TestCase):
    def test_glued_sentences_split_and_deduplicated(self):
        s = 'Brightens and boosts skin’s natural luminosity.Helps prevent future dark spots.Brightens and boosts skin’s natural luminosity.'
        self.assertEqual(sk.split_list(s), ['Brightens and boosts skin’s natural luminosity', 'Helps prevent future dark spots'])

    def test_unpunctuated_list_breaks_before_refreshing_and_intensely(self):
        self.assertEqual(sk.split_list('Creates an antioxidant shield against free radicals Refreshing mist can be spritzed on skin'),
                         ['Creates an antioxidant shield against free radicals', 'Refreshing mist can be spritzed on skin'])
        self.assertEqual(sk.split_list("Helps rebalance the skin's microbiome Intensely moisturises dry skin"),
                         ["Helps rebalance the skin's microbiome", 'Intensely moisturises dry skin'])

    def test_bullets_unchanged(self):
        self.assertEqual(sk.split_list('Soothes • Hydrates'), ['Soothes', 'Hydrates'])

    def test_proper_noun_not_split(self):
        self.assertEqual(sk.split_list('Plant-based Squalane softens skin'), ['Plant-based Squalane softens skin'])

    def test_retexturise_is_americanized(self):
        self.assertEqual(sk.american('helps retexturise aging skin'), 'helps retexturize aging skin')


if __name__ == '__main__':
    unittest.main()
