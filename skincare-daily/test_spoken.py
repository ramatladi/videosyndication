import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ['x']
import sk  # noqa: E402


class SpokenNameTest(unittest.TestCase):
    def test_bracketed_plus_is_read_without_brackets(self):
        self.assertEqual(sk.spoken('magnetic[+] afterglow cleanser'), 'magnetic plus afterglow cleanser')

    def test_plain_plus_ampersand_and_units_unchanged(self):
        self.assertEqual(sk.spoken('Cleanse & Glow+ 50ml'), 'Cleanse and Glowplus fifty milliliters')

    def test_brackets_never_survive(self):
        self.assertNotIn('[', sk.spoken('Magnetic[+] AfterGlow Cleanser (150ml)'))


if __name__ == '__main__':
    unittest.main()
