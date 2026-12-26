#!/usr/bin/env python3
"""Refuse, before the long 4K render, the picture mistakes the accuracy review keeps failing (20-26 Dec 2026).

    python3 onlynerds/plan_check.py PLAN.json --article ARTICLE.txt

A picture that shows an amount, an order, a trend or a cycle is a claim, so its scene needs "basis": the article's own words that state it.
With --article every basis must stand in that text word for word. The build runs the same check without the article. Passing this is not a
pass of REVIEW.md: an independent reviewer still judges every scene.
"""
import json, re, sys
from pathlib import Path

FROM = '2026-12-27'   # earlier plans were written without "basis"
CLAIMS = {'bars', 'curve', 'loop', 'race', 'tally', 'dimensions'}   # always a claim; versus and particles only in some modes
CYCLE = re.compile(r'\b(cycl\w*|repeat\w*|again|over and over|loop\w*|every (?:time|day|night|hour|minute|second|year|season)|each (?:time|round|lap)|round and round)\b', re.I)
JUMP = re.compile(r'\b(sudden\w*|abrupt\w*|jump\w*|switch\w*|step\w*|flip\w*|snap\w*|sharp\w*|at once)\b', re.I)
GENERIC = {'network', 'lattice', 'particles', 'globe', 'surface', 'wave', 'shells', 'cells', 'helix'}


def flat(text):
    return ' '.join(re.findall(r"[a-z0-9.%]+", text.lower().replace(',', ''))).replace('. ', ' ')


def claims(scene):
    kind, p = scene.get('type'), scene.get('params') or {}
    if kind == 'versus':
        return p.get('mode') in ('size', 'grow')
    if kind == 'particles':
        return p.get('mode') == 'split'
    return kind in CLAIMS


def number_said(value, text):
    from stage import _words, spell
    words = ' ' + ' '.join(_words(text)) + ' '
    said = spell(int(value)) if float(value).is_integer() and value >= 0 else ' '.join(_words(str(value)))
    return f' {" ".join(_words(said))} ' in words


def problems(plan, article=None):
    out, scenes = [], plan.get('scenes', [])
    opening = lambda text: flat(re.split(r'(?<=[.?!])\s', (text or '').strip())[0])
    if scenes and plan.get('hook') and opening(plan['hook']) == opening(scenes[0].get('say')):
        out.append('scene 1 repeats the hook word for word')
    bare = 0
    for n, s in enumerate(scenes, 1):
        kind, p, say = s.get('type'), s.get('params') or {}, s.get('say', '')
        basis = ' '.join(str(s.get('basis', '')).split())
        where = f'scene {n} ({kind})'
        if claims(s):
            if len(basis.split()) < 4:
                out.append(f'{where} shows an amount, order, trend or cycle: add "basis", the article\'s own words that state it, or use another picture')
            elif article is not None and flat(basis) not in flat(article):
                out.append(f'{where} basis is not in the article word for word')
        told = ' '.join([say, basis])
        if kind == 'bars':
            values = p.get('values', [])
            if p.get('hide_values'):
                if values != list(range(1, len(values) + 1)):
                    out.append(f'{where} hides its values but draws a ratio nobody stated: use plain ranks 1, 2, 3 in rising order')
            else:
                gone = [v for v in values if not number_said(v, told)]
                if gone:
                    out.append(f'{where} draws {gone}, which neither the narration nor the basis says')
        if kind == 'versus' and p.get('mode') == 'size' and p.get('left_value', 1) == p.get('right_value', 2):
            out.append(f'{where} two equal spheres tell the viewer nothing: show what differs, or use another picture')
        if kind == 'loop' and not CYCLE.search(told):
            out.append(f'{where} draws a repeating cycle, but the words describe something that happens once')
        if kind == 'curve' and 'step' in (p.get('kind'), p.get('kind2')) and not JUMP.search(told):
            out.append(f'{where} draws a sudden step the words do not describe')
        if kind == 'particles' and p.get('mode') == 'split' and not (p.get('share') and p.get('label_a') and p.get('label_b')):
            out.append(f'{where} a split needs "share", "label_a" and "label_b"')
        labelled = any(p.get(k) for k in ('label', 'labels', 'layers', 'sites', 'x_label', 'z_label', 'label_a', 'center_label'))
        bare += kind in GENERIC and not labelled
    allowed = {'long': 2, 'deep': 3}.get(plan.get('format'), 1)
    if bare > allowed:
        out.append(f'{bare} pictures without any label only decorate (at most {allowed}): label the thing the words are about')
    return out


def due(day):
    return day >= FROM


if __name__ == '__main__':
    args = sys.argv[1:]
    text = Path(args[args.index('--article') + 1]).read_text() if '--article' in args else None
    found = problems(json.loads(Path(args[0]).read_text()), text)
    print('\n'.join(found) or 'plan check passed')
    if text is None:
        print('note: run with --article ARTICLE.txt so that every basis is compared with the article')
    sys.exit(bool(found))
