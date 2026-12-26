"""python3 -m unittest discover -s onlynerds"""
import unittest
import plan_check as c

ARTICLE = 'The noise needs a correlation time of at least 4,000 years. Birds learn the song in ten days, then the threshold stops falling. One group was larger than the other.'


def scene(picture, say='It is so.', basis='', **params):
    return {'type': picture, 'say': say, 'basis': basis, 'params': params}


class PlanCheck(unittest.TestCase):
    def found(self, *scenes, **plan):
        return ' | '.join(c.problems({'scenes': list(scenes), **plan}, ARTICLE))

    def test_an_amount_needs_the_articles_words(self):
        self.assertIn('add "basis"', self.found(scene('curve', kind='decay')))
        self.assertIn('not in the article', self.found(scene('curve', basis='it falls for ever and ever', kind='decay')))
        self.assertEqual('', self.found(scene('curve', basis='then the threshold stops falling', kind='decay')))

    def test_a_number_on_screen_is_a_number_that_was_said(self):
        words = 'a correlation time of at least 4,000 years'
        self.assertEqual('', self.found(scene('bars', 'At least four thousand years.', words, values=[4000], labels=['at least'])))
        self.assertIn('draws [9]', self.found(scene('bars', 'At least four thousand years.', words, values=[4000, 9], labels=['a', 'b'])))

    def test_hidden_values_may_not_suggest_a_ratio(self):
        words = 'One group was larger than the other'
        self.assertIn('ratio nobody stated', self.found(scene('bars', basis=words, values=[1, 3], hide_values=True)))
        self.assertEqual('', self.found(scene('bars', basis=words, values=[1, 2], hide_values=True)))

    def test_the_failures_of_christmas_week(self):
        words = 'One group was larger than the other'
        self.assertIn('equal spheres', self.found(scene('versus', basis=words, mode='size', left_value=1, right_value=1)))
        self.assertIn('happens once', self.found(scene('loop', 'Light goes in, then heat comes out.', words, steps=['a', 'b'])))
        self.assertIn('sudden step', self.found(scene('curve', 'It shifts slowly.', words, kind='step')))
        self.assertIn('a split needs', self.found(scene('particles', basis=words, mode='split')))
        self.assertIn('repeats the hook', self.found(scene('stat', 'Birds learn fast. Really.'), hook='Birds learn fast.'))

    def test_unlabelled_scenery_is_limited_and_labelled_pictures_are_free(self):
        self.assertIn('only decorate', self.found(scene('network'), scene('globe')))
        self.assertEqual('', self.found(scene('network', label='neurons'), scene('globe', label='two sites'), scene('wave')))

    def test_older_plans_are_left_alone(self):
        self.assertFalse(c.due('2026-12-26')); self.assertTrue(c.due('2026-12-27'))


if __name__ == '__main__':
    unittest.main()
