#!/usr/bin/env python3
"""Best Earthly Memes 4K renderer (Sello's video standard, 11-12 Dec 2026).
Narrator only: the narrator (cast member with "kind": "narrator") is heard, never drawn; the cartoon characters do not
speak (they react, laugh, jump, gesture, walk and dance). No text is drawn anywhere. The official coin-planet logo opens
and closes the item, with a small corner mark in the safe area in between.

usage: python3 bem/render4k.py SPEC WORKDIR video OUT.mp4 [WORKERS]
       python3 bem/render4k.py SPEC WORKDIR frames t1,t2,...
Per-line spec fields (besides engine/audio.py's): "shot": "W" | "<char id>" | "TWO" (with "who": [ids]),
"acts": {"<id>": gesture}, "jump": [ids], "laugh": [ids], "cast": [ids] (who is on screen from this line on)."""
import cairo, math, sys, json, subprocess, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine')); sys.path.insert(0, HERE)
from cast import Character, hexc, clamp, lerp
from scenes import draw_scene as _draw_scene, draw_front as _draw_front
import sets as bemsets
import cv2

EP = json.load(open(sys.argv[1])); WD = sys.argv[2]
LANDSCAPE = EP['format'] == 'video'
W, H = (1920, 1080) if LANDSCAPE else (1080, 1920)          # logical canvas (the engine's world units)
SC = 2                                                        # drawn natively at 3840x2160 / 2160x3840
PW, PH = W * SC, H * SC
FPS = int(EP.get('fps', 25)); ENV_FPS = 30
TL = json.load(open(f'{WD}/timeline.json'))
TOTAL, INTRO, END, LINES = TL['total'], TL['intro'], TL['end'], TL['lines']
DANCES = TL.get('dances', []); BPM = float(EP.get('music_bpm', 120))
IDENT = float(EP.get('ident_seconds', 1.1)); OUTRO_CARD = float(EP.get('outro_card_seconds', 2.0))
SPECS = [c for c in EP['cast'] if c.get('kind') != 'narrator']
CAST = [Character(c) for c in SPECS]
IDS = [c['id'] for c in SPECS]; SPEC = {c['id']: c for c in SPECS}
n = len(CAST)
for l in LINES:   # extra per-line fields from the spec
    src_ = EP['lines'][l['i']]
    for k in ('acts', 'laugh', 'who', 'props', 'at', 'frame', 'face'): l[k] = src_.get(k)
    l['jumpers'] = src_.get('jump') if isinstance(src_.get('jump'), list) else []
    l['skippers'] = src_.get('skip') if isinstance(src_.get('skip'), list) else []   # "skip": [ids] hop all line long (skipping rope, 31 Dec 2026)
    l['shot'] = src_.get('shot', 'W')
FEET_Y = 1700


def present(k):
    for j in range(min(k, len(LINES) - 1), -1, -1):
        if LINES[j].get('cast'): return [c for c in IDS if c in LINES[j]['cast']]
    return list(IDS)


def xs_for(m):
    if LANDSCAPE: return {1: [540], 2: [150, 930], 3: [-140, 540, 1220], 4: [-180, 300, 780, 1260]}[min(4, m)]
    return {1: [540], 2: [205, 875], 3: [80, 540, 1000], 4: [-60, 330, 750, 1140]}[min(4, m)]


def base_scale(m):
    b = {1: 1.0, 2: 0.9 if LANDSCAPE else 0.84, 3: 0.78, 4: 0.66}[min(4, m)]
    return b * 1.12 if LANDSCAPE else b


def layout(k):
    pr = present(k); xs = xs_for(len(pr))
    at = LINES[k].get('at') or {}     # "at": {id: x} stands someone elsewhere for this line (next to a prop in the set)
    return {c: at.get(c, xs[i]) for i, c in enumerate(pr[:4])}


WIDE_P = {1: (1.3, 540, FEET_Y - 560), 2: (1.15, 540, FEET_Y - 560), 3: (1.0, 540, FEET_Y - 560), 4: (0.92, 540, FEET_Y - 560)}
WIDE_L = (0.7, 540, 1180)           # whole bodies with jump room: heads ~14% down, feet ~84% down (clear of the player controls)


def wide(k):
    if LANDSCAPE: return WIDE_L
    # Shorts: fit every character whole into the left 84% of the frame (the right 15% belongs to the Shorts buttons)
    lay = layout(k); s = base_scale(len(lay)); xs = list(LINES[k].get('frame') or lay.values()) or [540]   # "frame": [x0, x1] widens the shot to show a prop
    span = max(xs) - min(xs) + 2 * 265 * s + 120   # arms out, plus the dance slide
    z = min(1.05, 0.8 * W / span)
    cx = (min(xs) + max(xs)) / 2 + (0.5 - 0.46) * W / z
    top = FEET_Y - 1080 * s                       # head top (with hair/hats) about 12% down
    return z, cx, top + (0.5 - 0.12) * H / z


def ki_skip(cid): return 0.5 * IDS.index(cid)


def ease(u): u = clamp(u); return u * u * (3 - 2 * u)


def current_line(t):
    cur = None
    for k, l in enumerate(LINES):
        if l['start'] - 0.05 <= t: cur = k
    return cur


def dance_at(t):
    for a0, a1, who in DANCES:
        if a0 <= t < a1: return a0, a1, [w for w in who if w in IDS]
    return None


def scene_state(t):
    for k in range(1, len(LINES)):
        if LINES[k]['scene'] != LINES[k - 1]['scene']:
            tc = LINES[k]['start'] - 0.35
            if tc - 0.9 <= t < tc + 0.9: return LINES[k - 1]['scene'], LINES[k]['scene'], ease((t - (tc - 0.9)) / 1.8), k
    k = current_line(t)
    return (LINES[k]['scene'] if k is not None else LINES[0]['scene']), None, 0.0, None


def draw_set(ctx, name, t):
    if name in bemsets.NEW: bemsets.draw(ctx, name, t)
    else: _draw_scene(ctx, name, t)


def draw_front(ctx, name, t):
    if name in bemsets.FRONT: bemsets.draw_front(ctx, name, t)
    elif name not in bemsets.NEW: _draw_front(ctx, name, t, False)


def char_x(cid, k):
    return layout(k).get(cid)


def shot_for(k):
    l = LINES[k]; shot = l.get('shot', 'W')
    if shot == 'W' or shot not in IDS and shot != 'TWO': return wide(k)
    lay = layout(k); s = base_scale(len(lay))
    group = [c for c in (l.get('who') or []) if c in lay] if shot == 'TWO' else [shot]
    if not group or any(c not in lay for c in group): return wide(k)
    xs = [lay[c] for c in group]
    hy = FEET_Y + CAST[IDS.index(group[0])].head[1] * s
    if LANDSCAPE:   # closer, but still the whole body with room for a jump: head top ~8% down, feet ~85% down
        z = 0.78 if len(group) == 1 else 0.74
        top = FEET_Y - 1060 * s
        half = W / 2 / (z * 1.05); lo, hi = max(lay.values()) + 300 - half, min(lay.values()) - 300 + half   # everyone stays whole
        cx = (min(xs) + max(xs)) / 2
        return z, (clamp(cx, lo, hi) if lo < hi else (lo + hi) / 2), top + 0.42 * H / z
    z, cx, cy = wide(k)          # Shorts keep everyone whole: a gentle push-in towards the subject
    z2 = z * 1.02
    return z2, cx, cy - 0.04 * H / z2


def cast_change(k):
    """Shorts: someone walks in or out before line k + 1, in the same place (17 Dec 2026)."""
    return not LANDSCAPE and k + 1 < len(LINES) and LINES[k]['scene'] == LINES[k + 1]['scene'] and layout(k) != layout(k + 1)


def _camera(t):
    if t < INTRO: z, cx, cy = wide(0); return z * (1 + 0.05 * t / max(0.1, INTRO)), cx, cy
    d = dance_at(t); k = current_line(t)
    if d:
        z, cx, cy = wide(k if k is not None else 0); b = (t - d[0]) * BPM / 60
        if LANDSCAPE: cy -= 60
        else: z *= 1 - 0.08 * ease((t - d[0]) / 0.5) * ease((d[1] - t) / 0.5)   # room for outstretched arms on the slide (17 Dec 2026)
        return z * (1.0 + 0.03 * abs(math.sin(math.pi * b))), cx, cy
    if k is None: return wide(0)
    z, cx, cy = shot_for(k)
    if k > 0:   # glide from the previous framing instead of cutting
        u0 = ease((t - LINES[k]['start'] + 0.25) / 0.9); z0, cx0, cy0 = shot_for(k - 1)
        if LINES[k - 1]['scene'] != LINES[k]['scene'] or cast_change(k - 1): z0, cx0, cy0 = wide(k) if LINES[k - 1]['scene'] != LINES[k]['scene'] else (z, cx, cy)
        z, cx, cy = lerp(z0, z, u0), lerp(cx0, cx, u0), lerp(cy0, cy, u0)
    if cast_change(k) and t >= LINES[k + 1]['start'] - 1.6:   # reframe before the arrivals walk in, so nobody already there slides out of the frame
        u1 = ease((t - LINES[k + 1]['start'] + 1.6) / 0.9); z1, cx1, cy1 = shot_for(k + 1); z, cx, cy = lerp(z, z1, u1), lerp(cx, cx1, u1), lerp(cy, cy1, u1)
    nxt = LINES[k + 1]['start'] if k + 1 < len(LINES) else TOTAL
    u = clamp((t - LINES[k]['start']) / max(0.6, nxt - LINES[k]['start']))
    if t > END: u2 = ease((t - END) / 2.0); wz, wx, wy = wide(k); z, cx, cy = lerp(z, wz, u2), lerp(cx, wx, u2), lerp(cy, wy, u2)
    return z * (1 + (0.03 if LANDSCAPE else 0.015) * u), cx, cy


def camera(t):
    """(z for the cast, z for the set, cx, cy). The set is 2080 units wide, so it never zooms out further than it fills the frame."""
    sc, nx, u, kk = scene_state(t)
    if nx:   # travelling: hold a wide framing of the incoming cast
        z, cx, cy = wide(kk if u > 0.5 else kk - 1)
    else:
        z, cx, cy = _camera(t)
    zs = max(z, W / 2040.0, H / 2610.0)
    cy = max(-290 + (H / 2) / zs, min(cy, 2330 - (H / 2) / zs))   # the set always fills the frame top to bottom
    cx = max(-490 + (W / 2) / zs, min(1570 - (W / 2) / zs, cx))
    return z, zs, cx, cy


# ---- layers and look ---------------------------------------------------------------------------------------------
_layers = {k: cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH) for k in ('set', 'cast', 'front')}
_lut = np.clip((np.arange(256) / 255.0 - 0.5) * 1.08 + 0.52, 0, 1) * 255
_lut3 = [_lut.astype(np.uint8), _lut.astype(np.uint8), np.clip(_lut * 1.03, 0, 255).astype(np.uint8)]
_vig = None


def _view(surf):
    surf.flush(); return np.ndarray((PH, PW, 4), np.uint8, surf.get_data())


def _blur(img, sigma, f=8):
    small = cv2.resize(img, (PW // f, PH // f), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(0.6, sigma / f))
    return cv2.resize(small, (PW, PH), interpolation=cv2.INTER_LINEAR)


def _over(dst, s):
    inv = cv2.merge([255 - s[..., 3]] * 4)
    return cv2.add(s, cv2.multiply(dst, inv, scale=1 / 255.0))


def compose(z):
    global _vig
    bg = _view(_layers['set']); cast_ = _view(_layers['cast']); front = _view(_layers['front'])
    bg = _blur(bg, 4.0 + 5.0 * min(1.0, max(0.0, z - 0.9)))
    sa = _blur(cast_[..., 3], 28)
    sa = cv2.warpAffine(sa, np.float32([[1, 0, 12 * z], [0, 1, 20 * z]]), (PW, PH))
    sa = cv2.convertScaleAbs(sa, alpha=0.42)
    out = _over(_over(_over(bg, cv2.merge([np.zeros_like(sa)] * 3 + [sa])), cast_), front)
    bgr = out[..., :3]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    bgr = cv2.addWeighted(bgr, 1.18, cv2.merge([gray] * 3), -0.18, 0)
    bgr = cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(bgr), _lut3)])
    if _vig is None:
        yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
        r = np.sqrt(((xx - PW / 2) / (PW / 2)) ** 2 + ((yy - PH / 2) / (PH / 2)) ** 2)
        _vig = cv2.merge([np.clip(1.0 - 0.32 * np.clip(r - 0.55, 0, 1) ** 1.5, 0, 1).astype(np.float32)] * 3)
    bgr = cv2.multiply(bgr, _vig, dtype=cv2.CV_8U)
    return cv2.merge([*cv2.split(bgr), np.full((PH, PW), 255, np.uint8)])


def _cam(c, t, layer):
    z, zs, cx, cy = camera(t)
    if layer != 'cast':
        z = zs
        if LANDSCAPE: cy = max(-290 + (H / 2) / zs, cy - 170)   # show more of the place and less floor (16 Dec 2026)
    c.save(); c.scale(SC, SC); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)


def draw_world(t):
    cs = {k: cairo.Context(v) for k, v in _layers.items()}
    for c in cs.values():
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    cs['set'].set_source_rgb(0, 0, 0); cs['set'].paint()
    for k_, c in cs.items(): _cam(c, t, k_)
    cset, ctx, cfront = cs['set'], cs['cast'], cs['front']
    sc, nxt_sc, u, kk = scene_state(t)
    span = 2080
    if nxt_sc:
        cset.save(); cset.translate(-u * span, 0); draw_set(cset, sc, t); cset.restore()
        cset.save(); cset.translate((1 - u) * span, 0); draw_set(cset, nxt_sc, t); cset.restore()
    else:
        draw_set(cset, sc, t)
    dz = dance_at(t)
    k = current_line(t); l = LINES[k] if k is not None else None
    if nxt_sc: k_use = kk if u > 0.5 else kk - 1
    else: k_use = k if k is not None else 0
    lay = layout(k_use)
    # people arriving / leaving inside one place walk in from (or out to) the side
    walk_lay = None
    if not nxt_sc and k is not None and k + 1 < len(LINES) and LINES[k + 1]['scene'] == LINES[k]['scene'] and LINES[k + 1]['start'] - 1.6 <= t:
        nl = layout(k + 1)
        if nl != lay:
            uu = ease((t - (LINES[k + 1]['start'] - 1.6)) / 1.6); walk_lay = {}
            for c in set(lay) | set(nl):
                a = lay.get(c); b = nl.get(c)
                # arrivals wait until departures are fully off screen, so nobody ever walks through anybody (15 Dec 2026)
                if a is None: a = -1000 if b < 540 else 2100; uc = ease(max(0.0, (uu - 0.5) / 0.5))
                elif b is None: b = -1000 if a < 540 else 2100; uc = ease(min(1.0, uu / 0.5))
                else: uc = uu
                walk_lay[c] = (lerp(a, b, uc), abs(a - b) > 5 and 0 < uc < 1)
    s_base = base_scale(len(lay))
    for cid, ch in zip(IDS, CAST):
        walking = False
        if walk_lay is not None:
            if cid not in walk_lay: continue
            x, walking = walk_lay[cid]
        else:
            if cid not in lay: continue
            x = lay[cid]
        s = s_base * float(SPEC[cid].get('scale', 1.0))
        gest = None; jump = 0.0; talk = 0.0
        ch._prop = (LINES[k_use].get('props') or {}).get(cid)   # held for this line: right hand, or the outer (left) hand of the left one of a Short's pair
        ch._prop_side = -1 if not LANDSCAPE and len(lay) > 1 and lay.get(cid, 540) < 540 else 1
        if l and t < (LINES[k + 1]['start'] if k + 1 < len(LINES) else TOTAL):
            gest = (l.get('acts') or {}).get(cid)
            if cid in (l.get('jumpers') or []):
                uj = (t - l['start'] - 0.2) / 0.6
                if 0 <= uj <= 1: jump = 160 * math.sin(math.pi * uj)
            if cid in (l.get('skippers') or []) and t >= l['start'] + 0.2:
                jump = 70 * abs(math.sin(math.pi * (t - l['start']) * 2.2 + ki_skip(cid)))
            if cid in (l.get('laugh') or []) and l['start'] + 0.2 <= t < l['start'] + 2.0:
                talk = 0.35 + 0.3 * abs(math.sin((t - l['start']) * 14))   # a laugh: ha-ha-ha, not speech
        tgt = 540
        if l and l.get('shot') in IDS and l['shot'] != cid and l['shot'] in lay: tgt = lay[l['shot']]
        elif l and l.get('shot') == cid:
            others = [lay[c] for c in lay if c != cid]; tgt = sum(others) / len(others) if others else 540
        look = clamp((tgt - x) / 300, -1, 1)
        ki = IDS.index(cid)
        bob = 5 * math.sin(t * 1.7 + ki)
        rot = 0.0
        if nxt_sc:   # travelling to the next place: a brisk walk while the set slides past
            bob += 24 * abs(math.sin(t * 11 + ki)); rot = -0.07; look = 1.0
            x = x + 30 * math.sin(t * 5.5 + ki)
        if walking:
            bob += 18 * abs(math.sin(t * 10)); look = 1.0 if walk_lay[cid][0] < (layout(k + 1).get(cid, 1500)) else -1.0
        if dz and cid in dz[2]:   # dance: bounce on the beat, sway, slide, arm moves, jumps on the downbeat
            b = (t - dz[0]) * BPM / 60 + ki * 0.5
            bob = 30 * abs(math.sin(math.pi * b)); x = x + (60 if LANDSCAPE else 30) * math.sin(math.pi * (t - dz[0]) * BPM / 120)   # everyone slides the same way: no collisions
            b0 = (t - dz[0]) * BPM / 60   # everyone leans the same way at once, so heads never meet
            rot = (0.13 if LANDSCAPE else 0.08) * math.sin(math.pi * b0 / 2)
            jump = 100 * max(0.0, math.sin(math.pi * (b % 4))) if int(b) % 4 == 0 else 0.0
            gest = ['arms_up', 'point', 'arms_up', 'shrug', 'cross', 'arms_up', 'hips', 'point'][(int(b) + ki) % 8]
            look = math.sin(math.pi * b / 4 + ki)
            talk = 0.0   # a closed smile while dancing: an open mouth reads as talking in stills (reviewer, 18 Dec 2026)
        ctx.save(); ctx.translate(x, FEET_Y); ctx.rotate(rot); ctx.scale(s, s)
        # "face": {id: {"eye","brows","mouth","tears"}} changes an expression for this line only
        fo = (LINES[k_use].get('face') or {}).get(cid) or {}; ch._tears = bool(fo.get('tears')) and not (dz and cid in dz[2])
        base_s = ch.s; ch.s = {**base_s, **{q: v for q, v in fo.items() if q != 'tears'}}
        ch.draw(ctx, dict(t=t, talk=talk, gesture=gest, look=look, bob=bob, jump=jump))
        ch.s = base_s
        ctx.restore()
    if nxt_sc:
        cfront.save(); cfront.translate(-u * span, 0); draw_front(cfront, sc, t); cfront.restore()
        cfront.save(); cfront.translate((1 - u) * span, 0); draw_front(cfront, nxt_sc, t); cfront.restore()
    else:
        draw_front(cfront, sc, t)
    for c in cs.values(): c.restore()
    return camera(t)[1]


# ---- the official logo (coin-planet: gold grinning coin, clay orbit ring, earth-green field) --------------------------
GOLD, CLAY, GREEN = hexc('#E8B23A')[:3], hexc('#C8553D')[:3], hexc('#14211B')[:3]


def logo(ctx, cx, cy, r, spin=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(r / 100, r / 100)

    def ring(front):
        ctx.save(); ctx.rotate((-18 + 4 * math.sin(spin)) * math.pi / 180); ctx.scale(1, 30 / 96)
        ctx.arc(0, 0, 96, 0 if front else math.pi, math.pi if front else 2 * math.pi); ctx.restore()
        ctx.set_source_rgb(*CLAY); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ring(False)
    ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.set_source_rgb(*GOLD); ctx.fill()
    ctx.set_source_rgb(*GREEN)
    for ex in (-18, 20): ctx.arc(ex, 4, 8, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(-24, 24); ctx.curve_to(-10, 44, 14, 44, 28, 22); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ring(True); ctx.restore()


def logo_card(ctx, t, a, grow):
    """Full-frame ident: the logo on the earth-green field."""
    ctx.save(); ctx.scale(SC, SC)
    ctx.set_source_rgba(*GREEN, a); ctx.paint()
    g = cairo.RadialGradient(W / 2, H / 2, 0, W / 2, H / 2, max(W, H) * 0.6)
    g.add_color_stop_rgba(0, 0.12, 0.22, 0.17, 0.9 * a); g.add_color_stop_rgba(1, 0.08, 0.13, 0.1, 0)
    ctx.set_source(g); ctx.paint()
    r = min(W, H) * 0.2 * (0.6 + 0.4 * ease(grow)) * (1 + 0.04 * math.sin(t * 6))
    ctx.push_group(); logo(ctx, W / 2, H / 2, r, t * 5); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()


def corner_mark(ctx, a):
    # Shorts: below the top 8%, away from the right 15% and the bottom 20%; video: top-left, far above the controls
    cx, cy, r = (78, 78, 46) if LANDSCAPE else (90, 250, 52)
    ctx.save(); ctx.scale(SC, SC)
    ctx.arc(cx, cy, r * 1.08, 0, 2 * math.pi); ctx.set_source_rgba(*GREEN, 0.82 * a); ctx.fill()
    ctx.push_group(); logo(ctx, cx, cy, r * 0.82); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.95 * a)
    ctx.restore()


def draw_frame(ctx, surf, t):
    z = draw_world(t)
    img = compose(z)
    surf.flush(); np.ndarray((PH, PW, 4), np.uint8, surf.get_data())[:] = img; surf.mark_dirty()
    end0 = TOTAL - OUTRO_CARD
    if IDENT * 0.6 < t < end0 - 0.3: corner_mark(ctx, clamp((t - IDENT * 0.6) / 0.4) * clamp((end0 - 0.3 - t) / 0.3))
    if t < IDENT:
        logo_card(ctx, t, 1.0 - ease((t - IDENT * 0.55) / (IDENT * 0.45)), t / (IDENT * 0.5))
    if t >= end0:
        logo_card(ctx, t, ease((t - end0) / 0.45), (t - end0) / 0.6)


def render_range(f0, f1, out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); ctx = cairo.Context(surf)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(f0, f1):
        draw_frame(ctx, surf, i / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        if (i - f0) % 100 == 0: print(f'[{f0}-{f1}] frame {i}', flush=True)
    p.stdin.close(); p.wait()


def main():
    if sys.argv[3] == 'frames':
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); ctx = cairo.Context(surf)
        for ts in sys.argv[4].split(','):
            draw_frame(ctx, surf, float(ts)); surf.write_to_png(f'{WD}/f_{float(ts):05.1f}.png')
        return
    if sys.argv[3] == 'range':
        render_range(int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]); return
    out = sys.argv[4]; workers = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    nf = int(round(TOTAL * FPS)); step = math.ceil(nf / workers); procs = []; parts = []
    for w in range(workers):
        a, b = w * step, min(nf, (w + 1) * step)
        if a >= b: continue
        part = f'{WD}/part{w}.mp4'; parts.append(part)
        procs.append(subprocess.Popen([sys.executable, __file__, sys.argv[1], WD, 'range', str(a), str(b), part]))
    for p in procs:
        if p.wait() != 0: sys.exit('render worker failed')
    with open(f'{WD}/parts.txt', 'w') as f:
        for p in parts: f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{WD}/parts.txt', '-i', f'{WD}/audio.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.7:level=false:attack=2:release=60',   # the limiter stops single-pass loudnorm overshooting to clipping (22 Dec 2026)
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-shortest', '-movflags', '+faststart', out], check=True)
    print('done', out)


if __name__ == '__main__':
    main()
