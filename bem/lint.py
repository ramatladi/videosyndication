#!/usr/bin/env python3
"""Fail-closed checks for a Best Earthly Memes spec (Sello's standard, 11-12 Dec 2026). usage: python3 bem/lint.py SPEC"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import SCENES
import sets

EP = json.load(open(sys.argv[1])); err = []
TEXT_SETS = {'classroom', 'stadium', 'dollar_store'}   # these sets have lettering on them
nar = [c['id'] for c in EP['cast'] if c.get('kind') == 'narrator']
if len(nar) != 1: err.append('exactly one cast member must have "kind": "narrator"')
fmt = EP.get('format')
if fmt not in ('video', 'short'): err.append('format must be video or short')
lim = 300 if fmt == 'video' else 179
if float(EP.get('target_seconds', 0)) > lim: err.append(f'target_seconds over the {lim}s limit')
for k in ('intro', 'song_credit'):
    if EP.get(k): err.append(f'"{k}" would be on-screen text: remove it (titles and credits go in the description)')
for c in EP['cast']:
    if (c.get('top') or {}).get('number'): err.append(f'{c["id"]}: a jersey number is text on screen')
scenes, dance = [], 0.0
cur = EP.get('scene')
for i, l in enumerate(EP['lines']):
    if l.get('spk') not in nar: err.append(f'line {i + 1}: only the narrator speaks (spk must be "{nar[0] if nar else "?"}")')
    sc = cur = l.get('scene', cur)
    if sc in TEXT_SETS: err.append(f'line {i + 1}: set "{sc}" has lettering on it')
    if sc not in SCENES and sc not in sets.NEW: err.append(f'line {i + 1}: unknown set "{sc}"')
    if not scenes or scenes[-1] != sc: scenes.append(sc)
    dance += float(l.get('dance', 0))
need = 3 if fmt == 'video' else 2
if len(set(scenes)) < need: err.append(f'{fmt} needs at least {need} places')
lo, hi = (10, 20) if fmt == 'video' else (8, 12)
if not lo <= dance <= hi: err.append(f'dance beat {dance:.1f}s, want {lo}-{hi}s')
if not EP.get('music_file') or not os.path.exists(EP['music_file']): err.append('music_file missing (render the Mirage song spec first)')
t = EP.get('youtube_title', '')
if len(t) > 90: err.append(f'title is {len(t)} characters (max 90)')
if fmt == 'short' and not t.endswith('#shorts'): err.append('Short titles end with #shorts')
if err: sys.exit('BEM LINT FAILED:\n- ' + '\n- '.join(err))
print(f'lint ok: {fmt}, places {scenes}, dance {dance:.1f}s')
