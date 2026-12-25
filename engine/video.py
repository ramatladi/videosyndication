#!/usr/bin/env python3
"""Render a cast-engine episode.
usage: python3 engine/video.py episodes/epNNN.json WORKDIR video OUT.mp4
       python3 engine/video.py episodes/epNNN.json WORKDIR frames t1,t2,..."""
import cairo, math, sys, json, subprocess, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import Character, hexc, src, rrect, clamp, lerp
from scenes import draw_scene, draw_front, FLOOR_Y
# style "cinema" (Sello, 10 Dec 2026): feature-film characters (hero.py) and living sets (worlds.py), visitors who walk in,
# per-line emotions with tears, fades between places, establishing shots, letterbox and a colour grade per set.
_EP0 = json.load(open(sys.argv[1])); CINEMA = _EP0.get('style') == 'cinema'
if CINEMA:
    from hero import Hero
    from worlds import draw_world, draw_world_front, parked_car, GRADE

# ASPECT=landscape renders a 16:9 1920x1080 version (long-form YouTube); default is 9:16 1080x1920
LANDSCAPE = os.environ.get('ASPECT', 'portrait') == 'landscape'
W, H, FPS = (1920, 1080, 30) if LANDSCAPE else (1080, 1920, 30)
EP = json.load(open(sys.argv[1])); WD = sys.argv[2]
TL = json.load(open(f'{WD}/timeline.json'))
TOTAL, INTRO, END, LINES = TL['total'], TL['intro'], TL['end'], TL['lines']
DANCES = TL.get('dances', []); BPM = float(EP.get('music_bpm', 120)); BRAND = EP.get('brand')
ENV = dict(np.load(f'{WD}/env.npz'))
SCENE = EP.get('scene', 'studio'); DESK = bool(EP.get('desk', False))
CAST = [(Hero(c) if CINEMA else Character(c)) for c in EP['cast']]
IDS = [c['id'] for c in EP['cast']]
n = len(CAST)
XS = {1: [540], 2: [330, 750], 3: [215, 540, 865], 4: [150, 400, 680, 930]}[min(4, n)]
BASE = {1: 1.0, 2: 0.9, 3: 0.78, 4: 0.66}[min(4, n)]
if LANDSCAPE:  # spread the cast across the wide frame and make them a little bigger
    XS = {1: [540], 2: [280, 800], 3: [120, 540, 960], 4: [-20, 360, 720, 1100]}[min(4, n)]
    BASE *= 1.12
FEET_Y = 1700 if not DESK else 1780
POS = {}
WIDE = ({1: 1.3, 2: 1.15, 3: 1.04, 4: 0.96}[min(4, n)], 540, FEET_Y - 560)
if LANDSCAPE: WIDE = (0.95, 540, FEET_Y - 420)
if CINEMA:
    BASE = {1: 0.8, 2: 0.78, 3: 0.75, 4: 0.72}[min(4, n)] if LANDSCAPE else {1: 0.95, 2: 0.9, 3: 0.84, 4: 0.8}[min(4, n)]
    WIDE = (1.0, 540, 1245) if LANDSCAPE else (1.12, 540, 1200)
    EST = (0.96, 540, 1205) if LANDSCAPE else (1.0, 540, 1150)
for k, (cid, ch) in enumerate(zip(IDS, CAST)):
    s = BASE * float(EP['cast'][k].get('scale', 1.0))
    POS[cid] = (XS[min(k, len(XS) - 1)], FEET_Y, s)   # cinema casts may have 5+ members; at most 4 share a place
SPEC = {c['id']: c for c in EP['cast']}
# per-line "cast" in the cartoon (non-cinema) style: only the listed characters are on screen, re-spaced across the frame
ROSTER = (not CINEMA) and any(l.get('cast') for l in EP.get('lines', []))
def roster_x(cid, k):
    if not ROSTER: return POS[cid][0]
    pr = present(0 if k is None else k); m = max(1, len(pr))
    if cid not in pr: return None
    xs = {1: [540], 2: [280, 800] if LANDSCAPE else [330, 750], 3: [120, 540, 960] if LANDSCAPE else [215, 540, 865], 4: [-20, 360, 720, 1100] if LANDSCAPE else [150, 400, 680, 930]}[min(4, m)]
    return xs[pr.index(cid)] if pr.index(cid) < 4 else None

def present(k):
    for j in range(min(k, len(LINES) - 1), -1, -1):
        if LINES[j].get('cast'): return [c for c in IDS if c in LINES[j]['cast']]
    return list(IDS)

_LAY = {}
def layout(k):
    k = max(0, min(k, len(LINES) - 1)) if LINES else 0
    if k in _LAY: return _LAY[k]
    pr = present(k) if LINES else list(IDS); m = max(1, len(pr))
    xs = {1: [540], 2: [330, 750], 3: [215, 540, 865], 4: [150, 400, 680, 930]}[min(4, m)]
    if LANDSCAPE: xs = {1: [540], 2: [300, 780], 3: [130, 540, 950], 4: [0, 360, 720, 1080]}[min(4, m)]
    _LAY[k] = {c: xs[i] for i, c in enumerate(pr[:4])}; return _LAY[k]

def cine_pos(t):
    """{cid: (x, walking)} for everyone on screen at time t (cinema style)."""
    k = current_line(t); k = 0 if k is None else k
    if k + 1 < len(LINES) and LINES[k + 1]['scene'] != LINES[k]['scene'] and t >= LINES[k + 1]['start'] - 0.45:
        k += 1   # past the middle of the fade: the new place's people
    cur = layout(k)
    if k + 1 < len(LINES) and LINES[k + 1]['start'] - 1.1 <= t:   # people arriving or leaving before the next line
        nxt_k = k + 1
        if LINES[nxt_k]['scene'] == LINES[k]['scene'] and layout(nxt_k) != cur:
            u = ease((t - (LINES[nxt_k]['start'] - 1.1)) / 1.1); nl = layout(nxt_k); out = {}
            for c in set(cur) | set(nl):
                a = cur.get(c); b = nl.get(c)
                if a is None: a = -380 if b < 540 else 1460
                if b is None: b = -380 if a < 540 else 1460
                out[c] = (lerp(a, b, u), abs(a - b) > 5 and u < 1)
            return out
    return {c: (x, False) for c, x in cur.items()}

def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def env(cid, t):
    a = ENV.get(cid); i = int(t * FPS)
    return float(a[i]) if a is not None and 0 <= i < len(a) else 0.0
def current_line(t):
    cur = None
    for k, l in enumerate(LINES):
        if l['start'] - 0.05 <= t: cur = k
    return cur

def dance_at(t):
    for a0, a1, who in DANCES:
        if a0 <= t < a1: return a0, a1, who
    return None

def scene_state(t):
    """(old scene, new scene or None, u). During a scene change (1.4 s around it) the old set slides out to the left
    while the new one slides in from the right, and the cast walks; otherwise (scene, None, 0)."""
    base = EP.get('scene', 'studio')
    if not LINES or 'scene' not in LINES[0]: return base, None, 0.0
    for k in range(1, len(LINES)):
        if LINES[k]['scene'] != LINES[k - 1]['scene']:
            tc = LINES[k]['start'] - 0.35
            if CINEMA: continue
            if tc - 0.7 <= t < tc + 0.7: return LINES[k - 1]['scene'], LINES[k]['scene'], ease((t - (tc - 0.7)) / 1.4)
    k = current_line(t)
    if CINEMA and k is not None and k + 1 < len(LINES) and LINES[k + 1]['scene'] != LINES[k]['scene'] and t >= LINES[k + 1]['start'] - 0.45:
        k += 1   # the cut to the next place happens in the middle of the fade to black
    return (LINES[k]['scene'] if k is not None else LINES[0]['scene']), None, 0.0

def fade_black(t):
    if not CINEMA: return 0.0
    a = 0.0
    for k in range(1, len(LINES)):
        if LINES[k]['scene'] != LINES[k - 1]['scene']:
            tc = LINES[k]['start'] - 0.45; a = max(a, 1 - clamp(abs(t - tc) / 0.42))
    return a

def head_pos(cid, k=None):
    x, fy, s = POS[cid]; ch = CAST[IDS.index(cid)]
    if CINEMA and k is not None: x = layout(k).get(cid, x)
    elif ROSTER and k is not None: x = roster_x(cid, k) if roster_x(cid, k) is not None else x
    return x, fy + ch.head[1] * s, ch.head[2] * s

def frame(z, cx, hy, below):
    # portrait framings centre well below the head for a tall frame; for 16:9 keep the head(s) about 40% down
    if LANDSCAPE:
        zl = clamp(z * 0.8, 1.0, 1.9)
        return zl, cx, hy + 120 / zl
    return z, cx, hy + below / z

def shot_for(k):
    l = LINES[k]; shot = l.get('shot', 'CU'); spk = l['spk']
    if CINEMA and shot == 'EST': return EST
    if shot == 'W' or n == 1 and shot == 'TWO':
        return WIDE
    if shot == 'TWO' or len(spk) > 1:
        group = spk if len(spk) > 1 else [spk[0], next((LINES[j]['spk'][0] for j in range(k - 1, -1, -1) if LINES[j]['spk'][0] != spk[0]), IDS[(IDS.index(spk[0]) + 1) % n])]
        hs = [head_pos(c, k) for c in group]
        x0 = min(h[0] for h in hs); x1 = max(h[0] for h in hs)
        z = clamp(900 / max(400, x1 - x0 + 420), 1.0, 1.6)
        return frame(z, (x0 + x1) / 2, sum(h[1] for h in hs) / len(hs), 260)
    target = shot if shot in POS else spk[0]
    hx, hy, hr = head_pos(target, k)
    z = clamp(560 / (hr * 2.6), 1.3, 2.4)
    return frame(z, hx, hy, 330)

def camera(t):
    z, cx, cy = _camera(t)
    cy = min(cy, 2330 - (H / 2) / z); cx = max(-480 + (W / 2) / z, min(1560 - (W / 2) / z, cx))
    return z, cx, cy

def _camera(t):
    if t < INTRO:
        z, cx, cy = (EST if CINEMA else WIDE)
        if CINEMA: return z * (1 + 0.04 * t / INTRO), cx - 60 + 60 * t / INTRO, cy
        return z * (1 + 0.05 * t / INTRO), cx, cy
    d = dance_at(t)
    if d:  # dance breaks: wide shot that pulses on the beat
        z, cx, cy = WIDE; b = (t - d[0]) * BPM / 60
        if LANDSCAPE: cy = cy - 60
        elif EP.get('brand') == 'bem': z = z * 0.86   # portrait: room for arms and spins
        return z * (1.0 + 0.03 * abs(math.sin(math.pi * b))), cx, cy
    k = current_line(t)
    if k is None: return WIDE
    z, cx, cy = shot_for(k)
    if CINEMA and k > 0 and LINES[k].get('scene') == LINES[k - 1].get('scene') and LINES[k].get('shot') in ('W', 'EST', 'TWO') and LINES[k - 1].get('shot') in ('W', 'EST', 'TWO'):
        u0 = ease((t - LINES[k]['start'] + 0.2) / 1.2); z0, cx0, cy0 = shot_for(k - 1)
        z, cx, cy = lerp(z0, z, u0), lerp(cx0, cx, u0), lerp(cy0, cy, u0)
    nxt = LINES[k + 1]['start'] if k + 1 < len(LINES) else TOTAL
    u = clamp((t - LINES[k]['start']) / max(0.6, nxt - LINES[k]['start']))
    if t > END: u2 = ease((t - END) / 2.0); z, cx, cy = lerp(z, WIDE[0], u2), lerp(cx, WIDE[1], u2), lerp(cy, WIDE[2], u2)
    return z * (1 + 0.04 * u), cx, cy

def text_box(ctx, rows, y, sizes, colors, pad=26):
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ws, hs = [], []
    for txt, sz in zip(rows, sizes):
        ctx.set_font_size(sz); ws.append(ctx.text_extents(txt).x_advance); hs.append(sz * 1.22)
    bw = max(ws) + pad * 2; bh = sum(hs) + pad * 1.4; x0 = (W - bw) / 2; y0 = y - bh / 2
    rrect(ctx, x0, y0, bw, bh, 26); ctx.set_source_rgba(0, 0, 0, 0.55); ctx.fill()
    cy = y0 + pad * 0.7
    for txt, sz, col, w_, h_ in zip(rows, sizes, colors, ws, hs):
        ctx.set_font_size(sz); cy += h_
        ctx.move_to((W - w_) / 2, cy - sz * 0.28); ctx.text_path(txt)
        ctx.set_source_rgba(0, 0, 0, 1); ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        ctx.set_source_rgba(*col, 1); ctx.fill()

def wrap(ctx, text, size, maxw):
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    out, cur = [], ''
    for w_ in text.split():
        trial = (cur + ' ' + w_).strip()
        if ctx.text_extents(trial).x_advance > maxw and cur: out.append(cur); cur = w_
        else: cur = trial
    out.append(cur); return out

def label_color(cid):
    c = SPEC[cid].get('label_color') or SPEC[cid].get('color', '#ffffff')
    r, g, b, _ = hexc(c)
    if 0.299 * r + 0.587 * g + 0.114 * b < 0.45: r, g, b = r + (1 - r) * 0.55, g + (1 - g) * 0.55, b + (1 - b) * 0.55
    return (r, g, b)

def draw_captions(ctx, t):
    if t < INTRO + 0.2:
        it = EP.get('intro') or ['']
        ctx.push_group()
        text_box(ctx, it, H - 150 if LANDSCAPE else 330, [62] * (len(it) - 1) + [42 if len(it) > 1 else 62],
                 [(1, 1, 1)] * (len(it) - 1) + [(1, 0.75, 0.3) if len(it) > 1 else (1, 1, 1)])
        ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(t / 0.3) * clamp((INTRO + 0.2 - t) / 0.3)); return
    for k, l in enumerate(LINES):
        end = min(l['end'] + 0.35, LINES[k + 1]['start'] - 0.02) if k + 1 < len(LINES) else l['end'] + 0.6
        if l['start'] - 0.05 <= t < end:
            CAP = (70 if LANDSCAPE else 62) if EP.get('brand') == 'bem' else (52 if LANDSCAPE else 56)
            body = wrap(ctx, l['text'], CAP, 1600 if LANDSCAPE else 920)
            name = ' & '.join(SPEC[c].get('name', c).upper() for c in l['spk'])
            fs_ = CAP
            ctx.set_font_size(34 if LANDSCAPE else 36)
            if len(l['spk']) > 1 and ctx.text_extents(name).x_advance > (1500 if LANDSCAPE else 900):
                name = 'EVERYONE' if len(l['spk']) == len(IDS) else ' & '.join(SPEC[c].get('name', c).split()[-1].upper() for c in l['spk'])
            text_box(ctx, [name] + body, H - 70 - (CAP * 0.62) * len(body) if LANDSCAPE else 1360, [34 if LANDSCAPE else 36] + [fs_] * len(body), [label_color(l['spk'][0])] + [(1, 1, 1)] * len(body))
            return

# ---- look (Sello, 1 Dec 2026: better-looking cartoons) --------------------------------------------------------------
# Each frame is drawn in three layers: the set (slightly out of focus, like a real lens), the cast (with a soft shadow
# that grounds them on the set), then the furniture in front, followed by a gentle colour grade and fine grain.
# LOOK=0 renders the old flat look.
import cv2
LOOK = os.environ.get('LOOK', '1') != '0'
_layers = {k: cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H) for k in ('set', 'cast', 'front')}
_rng = np.random.default_rng(7)
_grain = [cv2.merge([np.clip(_rng.standard_normal((H, W)) * 2.2 + 128, 0, 255).astype(np.uint8)] * 3) for _ in range(4)]
_gneg = [cv2.subtract(np.full_like(g, 128), g) for g in _grain]; _gpos = [cv2.subtract(g, np.full_like(g, 128)) for g in _grain]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_light = (1.0 + 0.06 * np.exp(-(((_xx - W * 0.45) / (W * 0.55)) ** 2 + ((_yy - H * 0.38) / (H * 0.45)) ** 2)))
_light = np.dstack([_light] * 3).astype(np.float32)
_lut = np.clip((np.arange(256) / 255.0 - 0.5) * 1.08 + 0.52, 0, 1) * 255                      # a touch more contrast
_lut3 = [_lut.astype(np.uint8), _lut.astype(np.uint8), np.clip(_lut * 1.03, 0, 255).astype(np.uint8)]  # B, G, R: a little warmer
del _yy, _xx

def _view(surf):
    surf.flush(); return np.ndarray((H, W, 4), np.uint8, surf.get_data())

def _blur(img, sigma, f=4):
    small = cv2.resize(img, (W // f, H // f), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(0.6, sigma / f))
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)

def _over(dst, src_):
    """Premultiplied 'over' for uint8 BGRA: src + dst * (1 - src_alpha)."""
    inv = cv2.merge([255 - src_[..., 3]] * 4)
    return cv2.add(src_, cv2.multiply(dst, inv, scale=1 / 255.0))

def compose(t, z):
    bg = _view(_layers['set']); cast_ = _view(_layers['cast']); front = _view(_layers['front'])
    bg = _blur(bg, 2.0 + 2.5 * min(1.0, max(0.0, z - 0.9)))                 # closer shots, softer background
    sa = _blur(cast_[..., 3], 14)
    M = np.float32([[1, 0, 6 * z], [0, 1, 10 * z]])
    sa = cv2.warpAffine(sa, M, (W, H))
    sa = cv2.convertScaleAbs(sa, alpha=0.42)
    shadow = cv2.merge([np.zeros_like(sa)] * 3 + [sa])
    out = _over(_over(_over(bg, shadow), cast_), front)
    bgr = out[..., :3]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    bgr = cv2.addWeighted(bgr, 1.18, cv2.merge([gray] * 3), -0.18, 0)       # richer colour
    bgr = cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(bgr), _lut3)])
    bgr = cv2.multiply(bgr, _light, dtype=cv2.CV_8U)                          # soft key light
    gi = int(t * FPS) % len(_grain)
    bgr = cv2.add(cv2.subtract(bgr, _gneg[gi]), _gpos[gi])                    # fine film grain
    return cv2.merge([*cv2.split(bgr), np.full((H, W), 255, np.uint8)])

def draw_frame(ctx, t):
    if LOOK:
        z = camera(t)[0]
        for name, surf in _layers.items():
            c = cairo.Context(surf); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        _draw_layers(t)
        img = compose(t, z)
        surf = ctx.get_target(); surf.flush()
        np.ndarray((H, W, 4), np.uint8, surf.get_data())[:] = img; surf.mark_dirty()
        _finish(ctx, t); return
    ctx.set_operator(cairo.OPERATOR_SOURCE); ctx.set_source_rgb(0, 0, 0); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
    _draw_world(ctx, ctx, ctx, t)
    _finish(ctx, t)

def _cam(c, t):
    z, cx, cy = camera(t)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)

def _draw_layers(t):
    cs = {k: cairo.Context(v) for k, v in _layers.items()}
    cs['set'].set_source_rgb(0, 0, 0); cs['set'].paint()
    _draw_world(cs['set'], cs['cast'], cs['front'], t)

def _draw_world(cset, ccast, cfront, t):
    for c in {id(x): x for x in (cset, ccast, cfront)}.values(): _cam(c, t)
    ctx = ccast
    sc, nxt_sc, u = scene_state(t)
    pan = -1.0 if nxt_sc else 0.0   # walking direction flag for the cast
    if nxt_sc:
        span = 2080   # the set's width (scenes.X1 - scenes.X0), so the two sets meet edge to edge
        cset.save(); cset.translate(-u * span, 0); draw_scene(cset, sc, t); cset.restore()
        cset.save(); cset.translate((1 - u) * span, 0); draw_scene(cset, nxt_sc, t); cset.restore()
    else:
        (draw_world if CINEMA else draw_scene)(cset, sc, t)
        if CINEMA and sc == 'city_street' and EP.get('parking'):   # "parking": {"x", "color", "sign": [words]}; a line's "parked": false/true empties or fills the space from then on
            pk = EP['parking']; kk = current_line(t); kk = 0 if kk is None else kk
            if kk + 1 < len(LINES) and LINES[kk + 1]['scene'] == sc and (LINES[kk]['scene'] != sc or t >= LINES[kk + 1]['start'] - 0.45): kk += 1
            full = next((EP['lines'][j]['parked'] for j in range(min(kk, len(EP['lines']) - 1), -1, -1) if 'parked' in EP['lines'][j]), True)
            parked_car(cset, pk.get('x', 540), pk['color'] if full else None, pk.get('sign'))
    dz = dance_at(t)
    k = current_line(t); l = LINES[k] if k is not None else None
    speaking = l['spk'] if l and l['start'] <= t < l['end'] else []
    focus = (l['spk'][0] if l else IDS[0])
    cpos = cine_pos(t) if CINEMA else None
    order = sorted(zip(IDS, CAST), key=lambda p: (SPEC[p[0]].get('kind') != 'dog')) if CINEMA else list(zip(IDS, CAST))
    for cid, ch in order:
        x, fy, s = POS[cid]
        walking = False
        if ROSTER:   # half-way through a scene change the incoming scene's cast takes over
            x = roster_x(cid, k + 1 if (nxt_sc and u > 0.5 and k is not None and k + 1 < len(LINES)) else k)
            if x is None: continue
        if CINEMA:
            if cid not in cpos: continue
            x, walking = cpos[cid]
        talk = env(cid, t)
        gest = None
        if l and cid in l['spk'] and l.get('gesture') and t < l['end'] + 0.6: gest = l['gesture']
        jump = 0.0
        if l and cid in l['spk'] and l.get('jump'):
            u = (t - l['start']) / 0.6
            if 0 <= u <= 1: jump = 160 * math.sin(math.pi * u)
        if cid == focus:
            prev = next((LINES[j]['spk'][0] for j in range(k - 1, -1, -1) if LINES[j]['spk'][0] != cid), None) if k is not None else None
            tgt = POS[prev][0] if prev else 540
        else:
            tgt = POS[focus][0]
        look = clamp((tgt - x) / 300, -1, 1)
        bob = 5 * math.sin(t * 1.7 + IDS.index(cid)) + 8 * talk * abs(math.sin(t * 6))
        rot = 0.0
        if pan:  # travelling to the next place: a brisk walk (bounce and lean) while the set slides past
            bob += 22 * abs(math.sin(t * 11 + IDS.index(cid))); rot = -0.06 * (1 if pan < 0 else -1); look = 1.0
        if dz and cid in dz[2]:  # dance break: bounce on the beat, sway, spins of the arms, jumps on the downbeat
            ki = IDS.index(cid); b = (t - dz[0]) * BPM / 60 + ki * 0.5
            bob = 26 * abs(math.sin(math.pi * b)); x = x + 55 * math.sin(math.pi * b / 2 + ki)
            rot = 0.10 * math.sin(math.pi * b / 2 + ki)
            jump = 90 * max(0.0, math.sin(math.pi * (b % 4) / 1.0)) if int(b) % 4 == 0 else 0.0
            gest = ['arms_up', 'point', 'arms_up', 'shrug', 'cross', 'arms_up'][(int(b) + ki) % 6]
            look = math.sin(math.pi * b / 4 + ki)
        emo = None
        if CINEMA and l:
            emo = (l.get('react') or {}).get(cid) or (l.get('emotion') if cid in l['spk'] else None)
            if emo is None:   # keep the last emotion this character showed in this place
                for j in range(k - 1, -1, -1):
                    if LINES[j]['scene'] != l['scene']: break
                    e2 = (LINES[j].get('react') or {}).get(cid) or (LINES[j].get('emotion') if cid in LINES[j]['spk'] else None)
                    if e2: emo = e2 if e2 not in ('laugh', 'surprised', 'angry') else None; break
        if CINEMA and walking:
            bob = 10 * abs(math.sin(t * 9)); look = 1.0 if (cpos[cid][0] < POS[cid][0]) else -1.0
        if CINEMA and pan == 0 and l and l.get('cast') and cid in l['cast'] and k > 0 and cid not in present(k - 1) and t < l['start'] + 0.6 and LINES[k - 1]['scene'] == l['scene']:
            walking = True
        prop = None
        if CINEMA and l:   # "props" on a line: what each person carries from that line on, until the next "props" in the same place
            for j in range(k, -1, -1):
                if LINES[j]['scene'] != l['scene']: break
                if 'props' in EP['lines'][j]: prop = EP['lines'][j]['props'].get(cid); break
        ctx.save(); ctx.translate(x, fy); ctx.rotate(rot); ctx.scale(s, s)
        ch.draw(ctx, dict(prop=prop, t=t, talk=talk, gesture=gest, look=look, bob=bob, jump=jump, emotion=emo, walk=1.0 if walking else 0.0))
        ctx.restore()
    if nxt_sc:
        cfront.save(); cfront.translate(-u * 2080, 0); draw_front(cfront, sc, t, DESK); cfront.restore()
        cfront.save(); cfront.translate((1 - u) * 2080, 0); draw_front(cfront, nxt_sc, t, DESK); cfront.restore()
    elif CINEMA:
        draw_world_front(cfront, sc, t)
    else:
        draw_front(cfront, sc, t, DESK)
    for c in {id(x): x for x in (cset, ccast, cfront)}.values(): c.restore()

def _cine_finish(ctx, t):
    sc = scene_state(t)[0]; tintm, sun = GRADE.get(sc, ((1, 1, 1), None))
    ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.set_source_rgba(min(1, tintm[0]), min(1, tintm[1]), min(1, tintm[2]), 1); ctx.paint(); ctx.restore()
    if sun:
        sx, sy = sun[0] * W, sun[1] * H
        g = cairo.RadialGradient(sx, sy, 0, sx, sy, W * 0.7); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.22); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.paint()
        for k, (f, r, a) in enumerate(((0.35, 40, 0.10), (0.6, 70, 0.07), (1.25, 26, 0.12))):   # soft lens flare
            fx, fy = sx + (W / 2 - sx) * f * 2, sy + (H / 2 - sy) * f * 2
            g2 = cairo.RadialGradient(fx, fy, 0, fx, fy, r * (W / 1080)); g2.add_color_stop_rgba(0, 1, 0.85, 0.6, a); g2.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
            ctx.set_source(g2); ctx.paint()
        ctx.restore()
    g = cairo.RadialGradient(W / 2, H * 0.5, min(W, H) * 0.45, W / 2, H * 0.5, max(W, H) * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55); ctx.set_source(g); ctx.paint()
    fb = fade_black(t)
    if INTRO > 0 and t < 0.6: fb = max(fb, 1 - t / 0.6)   # Shorts (INTRO 0) show the scene from the first frame
    if INTRO > 0 and t > TOTAL - 1.2: fb = max(fb, clamp((t - TOTAL + 1.2) / 1.0))
    if fb > 0: ctx.set_source_rgba(0, 0, 0, fb); ctx.paint()
    if LANDSCAPE:
        bar = 68; ctx.rectangle(0, 0, W, bar); ctx.rectangle(0, H - bar, W, bar); ctx.set_source_rgb(0, 0, 0); ctx.fill()
    cine_captions(ctx, t)

def cine_captions(ctx, t):
    if INTRO > 0 and t < INTRO + 0.2:
        it = EP.get('intro') or ['']
        a = clamp((t - 0.4) / 0.5) * clamp((INTRO + 0.2 - t) / 0.4)
        ctx.select_font_face('DejaVu Serif', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        y = H * 0.78 if LANDSCAPE else H * 0.3
        g = cairo.LinearGradient(0, y - 140, 0, y + 140 + 60 * len(it)); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0.05, 0.03, 0.02, 0.45 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(0, y - 140, W, 280 + 60 * len(it)); ctx.set_source(g); ctx.fill()
        for i, row in enumerate(it):
            sz = (66 if LANDSCAPE else 70) if i == 0 else (44 if LANDSCAPE else 48)
            ctx.set_font_size(sz); e = ctx.text_extents(row)
            if e.x_advance > W * 0.9:  # shrink a long intro line so it never runs off the frame
                sz = sz * W * 0.9 / e.x_advance; ctx.set_font_size(sz); e = ctx.text_extents(row)
            x = (W - e.x_advance) / 2
            for d in range(10, 0, -2):
                ctx.move_to(x + 2, y + 3); ctx.text_path(row); ctx.set_source_rgba(0, 0, 0, 0.08 * a); ctx.set_line_width(d); ctx.stroke()
            ctx.move_to(x, y); ctx.text_path(row); ctx.set_source_rgba(1, 0.96, 0.88, a) if i == 0 else ctx.set_source_rgba(1, 0.8, 0.45, a); ctx.fill()
            y += sz * 1.35
        return
    for k, l in enumerate(LINES):
        end = min(l['end'] + 0.35, LINES[k + 1]['start'] - 0.02) if k + 1 < len(LINES) else l['end'] + 0.6
        if l['start'] - 0.05 <= t < end:
            fs_ = 46 if LANDSCAPE else 54
            body = wrap(ctx, l['text'], fs_, 1500 if LANDSCAPE else 920)
            name = ' & '.join(SPEC[c].get('name', c) for c in l['spk'])
            y = (H - 30 - (len(body) - 1) * fs_ * 1.2) if LANDSCAPE else 1660
            ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30 if LANDSCAPE else 34)
            e = ctx.text_extents(name); ny = y - fs_ * 1.05 - (0 if LANDSCAPE else 6)
            if True:
                ctx.move_to((W - e.x_advance) / 2, ny); ctx.text_path(name); ctx.set_source_rgba(0, 0, 0, 0.6); ctx.set_line_width(6); ctx.stroke_preserve(); ctx.set_source_rgb(*label_color(l['spk'][0])); ctx.fill()
            ctx.set_font_size(fs_)
            for row in body:
                e = ctx.text_extents(row); x = (W - e.x_advance) / 2
                ctx.move_to(x, y); ctx.text_path(row); ctx.set_source_rgba(0, 0, 0, 0.75); ctx.set_line_width(8); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
                ctx.set_source_rgb(1, 1, 1); ctx.fill(); y += fs_ * 1.2
            return

def _finish(ctx, t):
    if CINEMA: return _cine_finish(ctx, t)
    g = cairo.RadialGradient(W / 2, H * 0.5, 450, W / 2, H * 0.5, 1300 if not LANDSCAPE else 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5); ctx.set_source(g); ctx.paint()
    if t < 0.4: ctx.set_source_rgba(0, 0, 0, 1 - t / 0.4); ctx.paint()
    if BRAND == 'bem':
        draw_captions(ctx, t); _bem_overlay(ctx, t); return
    if t > TOTAL - 1.0: ctx.set_source_rgba(0, 0, 0, clamp((t - TOTAL + 1.0) / 0.8)); ctx.paint()
    draw_captions(ctx, t)

def _bem_logo(ctx, cx, cy, r):
    """Best Earthly Memes coin-planet: gold coin with a grin and a clay orbit ring."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(r / 100, r / 100)
    def ring(front):
        ctx.save(); ctx.rotate(-18 * math.pi / 180); ctx.scale(1, 30 / 96)
        ctx.arc(0, 0, 96, 0 if front else math.pi, math.pi if front else 2 * math.pi); ctx.restore()
        ctx.set_source_rgb(*hexc('#C8553D')[:3]); ctx.set_line_width(8); ctx.stroke()
    ring(False)
    ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.set_source_rgb(*hexc('#E8B23A')[:3]); ctx.fill()
    ctx.set_source_rgb(*hexc('#14211B')[:3])
    for ex in (-18, 20): ctx.arc(ex, 4, 8, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(-24, 24); ctx.curve_to(-10, 44, 14, 44, 28, 22); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ring(True); ctx.restore()

def _bem_overlay(ctx, t):
    # corner stamp, song credit during dance breaks, end card
    _bem_logo(ctx, 70, 70, 46)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30)
    ctx.move_to(130, 82); ctx.text_path('@BestEarthlyMemes'); ctx.set_source_rgba(0, 0, 0, 0.8); ctx.set_line_width(6); ctx.stroke_preserve()
    ctx.set_source_rgb(1, 1, 1); ctx.fill()
    d = dance_at(t)
    if d and EP.get('song_credit'):
        a = clamp((t - d[0]) / 0.3) * clamp((d[1] - t) / 0.3)
        ctx.push_group(); text_box(ctx, ['\u266a ' + EP['song_credit'] + ' \u266a'], 190 if LANDSCAPE else 260, [40], [(0.91, 0.70, 0.23)])
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    end0 = TOTAL - 1.6
    if t >= end0:
        a = clamp((t - end0) / 0.35)
        ctx.set_source_rgba(*hexc('#14211B')[:3], a); ctx.paint()
        ctx.push_group()
        _bem_logo(ctx, W / 2, H / 2 - 120, 150)
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for txt, sz, y, col in (('@BestEarthlyMemes', 64, H / 2 + 110, (0.95, 0.92, 0.87)), ('New memes every day', 40, H / 2 + 175, (0.91, 0.70, 0.23))):
            ctx.set_font_size(sz); w_ = ctx.text_extents(txt).x_advance; ctx.move_to((W - w_) / 2, y); ctx.set_source_rgb(*col); ctx.show_text(txt)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    if sys.argv[3] == 'frames':
        for ts in sys.argv[4].split(','):
            draw_frame(ctx, float(ts)); surf.write_to_png(f'{WD}/f_{float(ts):05.1f}.png')
        return
    out = sys.argv[4]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', f'{WD}/audio.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(TOTAL * FPS)
    for i in range(nf):
        draw_frame(ctx, i / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        if i % 300 == 0: print(f'frame {i}/{nf}', flush=True)
    p.stdin.close(); p.wait(); print('done')

if __name__ == '__main__':
    main()
