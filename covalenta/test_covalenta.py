import datetime as dt, json, os, re, subprocess, sys, tempfile, unittest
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


class Waiting(unittest.TestCase):
    """26-28 Dec 2026: the channel was not signed in, yet every run was green while nothing was published."""

    def ask(self, youtube_id=None, token=''):
        day = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)).date().isoformat()
        with tempfile.TemporaryDirectory() as media:
            folder = Path(media) / 'covalenta' / day; folder.mkdir(parents=True)
            row = {'manifest_slug': 'x', **({'youtube_id': youtube_id} if youtube_id else {})}
            (folder / 'manifest.json').write_text(json.dumps({'items': [{'slug': 'x', 'status': 'ready'}]}))
            (folder / 'receipt-ledger.json').write_text(json.dumps({'items': [row]}))
            return subprocess.run([sys.executable, str(HERE / 'stage.py'), '--waiting', media], capture_output=True, text=True,
                                  env={**os.environ, 'YT_SK_REFRESH_COVALENTA': token})

    def test_ready_videos_without_a_sign_in_fail_with_the_step_to_take(self):
        run = self.ask()
        self.assertEqual(run.returncode, 1)
        self.assertIn('not signed in', run.stderr)
        self.assertIn('--choose-client COVALENTA --keep-shared-client', run.stderr)

    def test_signed_in_or_nothing_left_is_no_failure(self):
        for run, answer in ((self.ask(token='x'), 'true'), (self.ask(youtube_id='abc'), 'false')):
            self.assertEqual((run.returncode, run.stdout.strip()), (0, answer))


if __name__ == '__main__':
    unittest.main()
