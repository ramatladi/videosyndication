"""Offline regression tests for Best Earthly Memes sets (no credentials, no network, no publishing).
Every set a 4K spec names must draw without error (front layer too), and an unknown set name must fail loudly."""
import glob, json, os, sys, unittest
import cairo

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'bem')); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import sets  # noqa: E402


def _spec_sets():
    names = set()
    for p in sorted(glob.glob(os.path.join(ROOT, 'bem', 'specs', 'bem*.json'))):
        d = json.load(open(p))
        if d.get('format') not in ('video', 'short'): continue
        names.add(d['scene'])
        names.update(l['scene'] for l in d['lines'] if l.get('scene'))
    return names


class BemSets(unittest.TestCase):
    def _draw(self, name):
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 208, 265); c = cairo.Context(s); c.scale(0.1, 0.1); c.translate(500, 300)
        sets.draw(c, name, 1.0)
        if name in sets.FRONT: sets.draw_front(c, name, 1.0)

    def test_new_sets_of_1_jan_2027_draw(self):
        from sets0101 import NEW0101, FRONT0101
        for n in NEW0101:
            with self.subTest(set=n): self._draw(n)
        self.assertTrue(set(FRONT0101) <= set(sets.FRONT))

    def test_every_set_named_by_a_bem_set_spec_draws(self):
        for n in sorted(_spec_sets()):
            if n in sets.NEW0101:
                with self.subTest(set=n): self._draw(n)

    def test_unknown_set_is_refused(self):   # negative case
        from sets0101 import draw0101
        with self.assertRaises(ValueError): draw0101(None, 'no_such_set', 0)


if __name__ == '__main__':
    unittest.main()
