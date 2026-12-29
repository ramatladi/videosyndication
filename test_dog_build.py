"""Regression test: a dog with "build": "chubby" is drawn wider than a regular dog; other dogs are unchanged.
Isolated and credentialless: draws to an in-memory cairo surface only."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'engine'))
import cairo
from hero import Hero


def _width(spec):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 900, 700)
    ctx = cairo.Context(surf)
    ctx.translate(450, 650)
    Hero(spec).draw(ctx, {'t': 0.0, 'emotion': 'neutral'})
    surf.flush()
    data, stride = surf.get_data(), surf.get_stride()
    cols = [x for x in range(900) if data[(450 * stride) + x * 4 + 3] > 200]   # opaque pixels across the body row
    return (max(cols) - min(cols)) if cols else 0


def test_chubby_dog_is_wider():
    base = {'id': 'd', 'kind': 'dog', 'fur': '#c98a4b'}
    assert _width(dict(base, build='chubby')) > _width(base) * 1.15


def test_unknown_build_keeps_regular_dog():
    base = {'id': 'd', 'kind': 'dog', 'fur': '#c98a4b'}
    assert _width(dict(base, build='nonsense')) == _width(base)


if __name__ == '__main__':
    test_chubby_dog_is_wider(); test_unknown_build_keeps_regular_dog(); print('ok')
