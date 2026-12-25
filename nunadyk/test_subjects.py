import unittest

from stage import subject_faults


class Subjects(unittest.TestCase):
    def test_science_is_refused_and_everything_must_be_named(self):
        self.assertEqual([], subject_faults({"subjects": ["history", "Sport", "money"]}, "2026-12-26"))
        self.assertIn("space", subject_faults({"subjects": ["history", "space"]}, "2026-12-26")[0])
        self.assertTrue(subject_faults({}, "2026-12-26"))

    def test_plans_made_before_the_rule_still_build(self):
        self.assertEqual([], subject_faults({}, "2026-12-25"))


if __name__ == "__main__":
    unittest.main()
