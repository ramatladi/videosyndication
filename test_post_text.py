import json, os, pathlib, subprocess, sys, unittest
import post_text
ROOT = os.path.dirname(os.path.abspath(__file__))


class PostText(unittest.TestCase):
    def check(self, path):
        ep = json.loads(pathlib.Path(ROOT, path).read_text()); text = post_text.build(ep)
        for line in ep['lines']:
            self.assertIn(' '.join(line['text'].split()), text)
        self.assertLessEqual(len(text.encode()), 5000)
        self.assertTrue(text.splitlines()[-1].startswith('#'))
        return text

    def test_cartoon_and_meme_carry_every_line(self):
        self.assertIn('Full dialogue\nDana: ', self.check('episodes/ep245.json'))
        self.assertIn('Full story\n', self.check('bem/specs/bem014.json'))
        self.check('episodes/ep230.json')   # a line spoken together

    def test_too_long_stops(self):
        with self.assertRaises(SystemExit):
            post_text.build({'description': 'x\n\n#a', 'cast': [{'id': 'a', 'name': 'A'}], 'lines': [{'spk': 'a', 'text': 'w' * 5000}]})

    def test_veritas_keeps_script_link_and_disclaimer(self):
        for n in range(185, 199):
            path = f'veritas/jobs/vra{n}.json'; job = json.loads(pathlib.Path(ROOT, path).read_text())
            run = subprocess.run([sys.executable, 'veritas/describe.py', path], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            text = json.loads(run.stdout)['description']
            for scene in job['scenes']:
                for i, line in enumerate(scene['lines']):
                    self.assertIn((scene.get('show') or [None] * 99)[i] or line, text)
            self.assertIn(job['job']['apply_url'], text); self.assertIn('never charge candidates', text)


if __name__ == '__main__':
    unittest.main()
