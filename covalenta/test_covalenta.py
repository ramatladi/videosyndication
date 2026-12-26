import json, re, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = {'points', 'compare', 'doc', 'steps', 'big', 'shares', 'ask', 'hero'}


def names(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from [v] if k == 'icon' else v if k == 'around' else names(v)
    elif isinstance(value, list):
        for v in value:
            yield from names(v)


class Plans(unittest.TestCase):
    def test_every_plan_can_be_made(self):
        icons = {p.stem for p in (HERE / 'icons').glob('*.svg')}
        titles = []
        for path in sorted((HERE / 'plans').glob('*/*.json')):
            with self.subTest(path=str(path.relative_to(HERE))):
                plan = json.loads(path.read_text())
                self.assertEqual(plan['format'], {'short': 'short', 'video': 'long'}[path.stem])
                self.assertFalse(set(names(plan)) - icons)
                kinds = [s['type'] for s in plan['scenes']]
                self.assertFalse(set(kinds) - TYPES)
                self.assertFalse([a for a, b in zip(kinds, kinds[1:]) if a == b], 'the same scene twice in a row')
                for s in plan['scenes']:
                    say = ' '.join(s['say'].split()).lower()
                    for cue in re.findall(r'"(?:good_|bad_)?cue": "([^"]+)"', json.dumps(s, ensure_ascii=False)):
                        self.assertIn(cue.lower(), say)
                    for side in ('left', 'right'):
                        for cue in s['params'].get(side, {}).get('cues', []) if s['type'] == 'compare' else []:
                            self.assertIn(cue.lower(), say)
                titles.append(plan['seo_title'].lower())
        self.assertEqual(len(titles), len(set(titles)), 'a title is used twice')


if __name__ == '__main__':
    unittest.main()
