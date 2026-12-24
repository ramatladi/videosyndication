import os, sys, unittest
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yt_publish as Y

JOB = 'https://careers.example.com/en/all-jobs/?gh_jid=8399979'


class Links(unittest.TestCase):
    def test_application_link_stays_visible(self):
        fake = lambda text, keep=(): text if keep else text.replace(JOB, 'https://is.gd/y12345678')
        with mock.patch.object(Y, 'shorten', fake):
            text = Y.description_for({'description': f'OFFICIAL JOB LISTING AND APPLICATION\n{JOB}\n\nPay'})
        self.assertIn(f'APPLICATION\nhttps://is.gd/y12345678\nThe employer\'s own page: {JOB}\n\nPay', text)

    def test_other_items_are_shortened(self):
        with mock.patch.object(Y, 'shorten', lambda text, keep=(): 'short'):
            self.assertEqual(Y.description_for({'description': 'https://skincare.joburg/a/long/address'}), 'short')


if __name__ == '__main__':
    unittest.main()
