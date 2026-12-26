import json, tempfile, unittest
from pathlib import Path
from merge_staged import merge


class MergeStaged(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.staged, self.fresh = Path(tmp.name) / 'a', Path(tmp.name) / 'b'

    def put(self, root, items, day='2030-01-01'):
        d = root / day; d.mkdir(parents=True, exist_ok=True)
        (d / 'manifest.json').write_text(json.dumps({'date': day, 'items': items}))
        (d / 'receipt-ledger.json').write_text(json.dumps({'items': [{'manifest_slug': i['slug']} for i in items]}))
        return d

    def items(self, name='manifest.json'):
        return json.loads((self.fresh / '2030-01-01' / name).read_text())['items']

    def test_a_review_saved_during_the_render_wins_and_the_new_item_is_kept(self):
        self.put(self.staged, [{'slug': 'r3', 'review': 'pending', 'status': 'hold'}, {'slug': 'r4', 'review': 'pending', 'status': 'hold'}])
        self.put(self.fresh, [{'slug': 'r3', 'review': 'failed', 'status': 'rejected'}])
        self.assertEqual(['r4'], merge(self.staged, self.fresh))
        self.assertEqual([('r3', 'rejected'), ('r4', 'hold')], [(i['slug'], i['status']) for i in self.items()])
        self.assertEqual(['r3', 'r4'], [i['manifest_slug'] for i in self.items('receipt-ledger.json')])
        self.assertEqual([], merge(self.staged, self.fresh))     # a second try adds nothing twice

    def test_a_new_day_and_the_quality_failures_are_carried_over(self):
        day = self.put(self.staged, [{'slug': 'r1'}])
        (day / 'qc-failures.json').write_text('{}')
        self.fresh.mkdir()
        self.assertEqual(['r1'], merge(self.staged, self.fresh))
        self.assertTrue((self.fresh / '2030-01-01' / 'qc-failures.json').exists())
        (day / 'qc-failures.json').unlink(); merge(self.staged, self.fresh)
        self.assertFalse((self.fresh / '2030-01-01' / 'qc-failures.json').exists())


if __name__ == '__main__':
    unittest.main()
