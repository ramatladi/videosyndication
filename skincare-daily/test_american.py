"""sk.american: the store's British spellings become American (27 Dec 2026: 'make-up' reached a title)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sk  # noqa: E402


class American(unittest.TestCase):
    def test_make_up_keeps_its_capital(self):
        self.assertEqual(sk.american('Melts Make-up and Impurities'), 'Melts Makeup and Impurities')
        self.assertEqual(sk.american('removes make-up, sunscreen'), 'removes makeup, sunscreen')

    def test_unrelated_hyphenated_words_unchanged(self):
        self.assertEqual(sk.american('a make-over and a top-up'), 'a make-over and a top-up')

    def test_existing_rules_still_apply(self):
        self.assertEqual(sk.american('moisturiser colour'), 'moisturizer color')


if __name__ == '__main__':
    unittest.main()
