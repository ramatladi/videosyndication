"""Best Earthly Memes sets added 25 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere: screens, signs and labels are shapes and colours only.
Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875 (gap ~360-720)."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import cairo
from cast import hexc, src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW25 = ['couple_flat', 'couple_flat_bigtv', 'tv_store', 'balloon_field', 'balloon_sky',
         'rink_gate', 'rink_park', 'leftover_table', 'minimal_flat', 'minimal_flat_full']
FRONT25 = ['balloon_sky']


def _sky_screen(ctx, x, y, w, h, t, figs=True):
    """a TV picture: live close-up of the balloon basket in the sky: Opal (brown curls, teal dotted top, orange scarf)
    dancing big in the middle, Captain Ruby (blue cap, red hair) beside her, the striped balloon above, a river far below"""
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    vgrad(ctx, y, y + h, '#4fc3f7', '#e1f5fe', x, x + w)
    for k in range(4):
        cx = x + ((k * 0.31 + t * 0.05) % 1.2 - 0.1) * w; cy = y + h * (0.15 + 0.2 * (k % 3))
        for dx, r in ((0, 0.04), (0.04, 0.055), (0.09, 0.035)): ctx.arc(cx + dx * w, cy, r * w, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
    _balloon(ctx, x + w * 0.5, y - h * 0.05, h * 0.42, t)
    for s_ in (-1, 1): ctx.move_to(x + w * 0.5 + s_ * h * 0.13, y + h * 0.4); ctx.line_to(x + w * 0.5 + s_ * w * 0.3, y + h * 0.72); src(ctx, '#5d4037'); ctx.set_line_width(5); ctx.stroke()
    a = t * 0.5; hx = x + w * (0.5 + 0.4 * math.cos(a)); hy = y + h * 0.2
    ctx.save(); ctx.translate(hx, hy); ctx.scale(h / 900, h / 900)
    ellipse(ctx, 0, 0, 80, 46); fs(ctx, '#ff7043', lw=5); ctx.move_to(70, -4); ctx.line_to(190, -10); ctx.line_to(190, 10); ctx.line_to(70, 14); ctx.close_path(); fs(ctx, '#ff7043', lw=5)
    bl = 140 * math.cos(t * 30); ctx.move_to(-bl, -56); ctx.line_to(bl, -56); src(ctx, '#263238'); ctx.set_line_width(8); ctx.stroke(); ctx.restore()
    u = h / 600.0
    def fig(fx, skin, hair, top, extra, ph):
        b = math.sin(t * 7 + ph) * 18 * u; sw = math.sin(t * 7 + ph)
        for s_ in (-1, 1):   # waving arms
            ctx.move_to(fx + s_ * 50 * u, y + h * 0.62 + b); ctx.line_to(fx + s_ * 120 * u, y + h * 0.45 + b - s_ * sw * 50 * u); src(ctx, top); ctx.set_line_width(26 * u); ctx.stroke()
            ctx.arc(fx + s_ * 120 * u, y + h * 0.45 + b - s_ * sw * 50 * u, 16 * u, 0, 6.3); src(ctx, skin); ctx.fill()
        rrect(ctx, fx - 60 * u, y + h * 0.58 + b, 120 * u, 200 * u, 30 * u); fs(ctx, top, lw=5)
        if extra == 'opal':
            for k in range(6): ctx.arc(fx - 35 * u + (k % 3) * 35 * u, y + h * 0.65 + b + (k // 3) * 50 * u, 7 * u, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        ctx.arc(fx, y + h * 0.5 + b, 62 * u, 0, 6.3); fs(ctx, skin, lw=5)
        if extra == 'opal':
            for k in range(9): a = math.pi + k * math.pi / 8; ctx.arc(fx + math.cos(a) * 60 * u, y + h * 0.5 + b + math.sin(a) * 58 * u, 26 * u, 0, 6.3); src(ctx, hair); ctx.fill()
            rrect(ctx, fx - 56 * u, y + h * 0.58 + b, 112 * u, 26 * u, 12 * u); src(ctx, '#ff7043'); ctx.fill()
        else:
            ctx.arc(fx, y + h * 0.5 + b, 62 * u, math.pi, 0); src(ctx, hair); ctx.fill()
            ctx.arc(fx, y + h * 0.47 + b, 64 * u, math.pi, 0); src(ctx, '#3949ab'); ctx.fill(); rrect(ctx, fx, y + h * 0.455 + b, 90 * u, 20 * u, 8 * u); src(ctx, '#3949ab'); ctx.fill()
        for ex in (-22, 22): ctx.arc(fx + ex * u, y + h * 0.5 + b, 7 * u, math.pi, 0); src(ctx, '#1b1418'); ctx.set_line_width(5 * u); ctx.stroke()
        ctx.arc(fx, y + h * 0.53 + b, 22 * u, 0.2, math.pi - 0.2); src(ctx, '#1b1418'); ctx.set_line_width(5 * u); ctx.stroke()
    if figs:
        fig(x + w * 0.42, '#ffdbac', '#4e342e', '#80cbc4', 'opal', 0)
        fig(x + w * 0.66, '#f1c27d', '#c62828', '#6d4c41', 'ruby', 2)
    rrect(ctx, x + w * 0.2, y + h * 0.72, w * 0.6, h * 0.4, 20 * u); fs(ctx, '#a1887f', lw=6)
    for k in range(3): ctx.move_to(x + w * 0.2, y + h * (0.79 + k * 0.07)); ctx.line_to(x + w * 0.8, y + h * (0.79 + k * 0.07)); src(ctx, '#795548'); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def _balloon(ctx, x, y, R, t, cols=('#e53935', '#ffca28', '#1e88e5', '#ffca28')):
    """a striped hot-air balloon envelope centred at (x, y), radius R, with ropes down to y + 1.28 R"""
    ctx.save()
    ctx.move_to(x - R * 0.32, y + R * 1.05); ctx.curve_to(x - R * 1.25, y + R * 0.2, x - R * 1.1, y - R * 1.05, x, y - R * 1.05)
    ctx.curve_to(x + R * 1.1, y - R * 1.05, x + R * 1.25, y + R * 0.2, x + R * 0.32, y + R * 1.05); ctx.close_path()
    ctx.save(); ctx.clip_preserve()
    n = 8
    for k in range(n):
        ctx.rectangle(x - R * 1.2 + k * 2.4 * R / n, y - R * 1.2, 2.4 * R / n + 1, R * 2.5); src(ctx, cols[k % len(cols)]); ctx.fill()
    ctx.restore()
    src(ctx, '#1b1418'); ctx.set_line_width(max(2, R * 0.025)); ctx.stroke()
    for s in (-1, 1):
        ctx.move_to(x + s * R * 0.32, y + R * 1.05); ctx.line_to(x + s * R * 0.3, y + R * 1.28); src(ctx, '#5d4037'); ctx.set_line_width(max(2, R * 0.02)); ctx.stroke()
    ctx.restore()


def _bigtv(ctx, x, y, w, h, t, on=True, sky=False):
    rrect(ctx, x - 18, y - 18, w + 36, h + 36, 18); fs(ctx, '#212121', lw=8)
    if not on:
        ctx.rectangle(x, y, w, h); src(ctx, '#0a0a0a'); ctx.fill()
        ctx.move_to(x + 40, y + 40); ctx.line_to(x + 200, y + 40); src(ctx, '#ffffff', 0.14); ctx.set_line_width(12); ctx.stroke()
    elif sky:
        _sky_screen(ctx, x, y, w, h, t)
        glow(ctx, x + w / 2, y + h / 2, w * 0.7, (0.6, 0.85, 1), 0.16)
    else:   # a calm nature picture: mountains and a lake, slowly shifting colours
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
        ph = 0.5 + 0.5 * math.sin(t * 0.5 + x)
        vgrad(ctx, y, y + h * 0.6, '#ff8a65' if ph > 0.5 else '#7e57c2', '#ffe0b2', x, x + w)
        ctx.move_to(x, y + h * 0.65); ctx.line_to(x + w * 0.3, y + h * 0.25); ctx.line_to(x + w * 0.55, y + h * 0.6); ctx.line_to(x + w * 0.75, y + h * 0.35); ctx.line_to(x + w, y + h * 0.65); ctx.close_path(); src(ctx, '#5e35b1'); ctx.fill()
        ctx.rectangle(x, y + h * 0.62, w, h * 0.4); src(ctx, '#29b6f6'); ctx.fill()
        ctx.restore()


def _container(ctx, x, y, w, h, food):
    rrect(ctx, x, y, w, h, h * 0.18); fs(ctx, '#e3f2fd', '#78909c', 5, 0.9)
    rrect(ctx, x + w * 0.08, y + h * 0.3, w * 0.84, h * 0.6, h * 0.12); src(ctx, food); ctx.fill()
    rrect(ctx, x - 4, y - h * 0.14, w + 8, h * 0.22, 6); fs(ctx, '#42a5f5', '#1565c0', 4)


FOODS = ('#f4b860', '#8d5524', '#fff59d', '#c62828', '#81c784', '#d7a86e', '#ffccbc')


def _stack(ctx, x, y, n, seed, w=150, h=80):
    rng = random.Random(seed)
    for k in range(n):
        _container(ctx, x + rng.uniform(-10, 10), y - (k + 1) * (h + 10), w, h, FOODS[(seed + k) % len(FOODS)])


def _sofa(ctx, x, y, col):
    rrect(ctx, x, y - 260, 520, 200, 50); fs(ctx, col, lw=7); rrect(ctx, x - 40, y - 140, 600, 140, 40); fs(ctx, col, lw=7)
    for k in range(2): rrect(ctx, x + 20 + k * 250, y - 150, 230, 70, 24); fs(ctx, '#ffffff', lw=5, a=0.25)


def _skater(ctx, x, y, s, col, skin, t, k):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.15 * math.sin(t * 2 + k))
    ctx.arc(0, -150, 34, 0, 6.3); fs(ctx, skin, lw=5); ctx.arc(0, -172, 30, math.pi, 0); src(ctx, col); ctx.fill()
    rrect(ctx, -34, -116, 68, 90, 20); fs(ctx, col, lw=5)
    ctx.move_to(-12, -28); ctx.line_to(-30 - 14 * math.sin(t * 2 + k), 40); ctx.move_to(12, -28); ctx.line_to(30 + 14 * math.sin(t * 2 + k), 40)
    src(ctx, '#37474f'); ctx.set_line_width(14); ctx.stroke()
    ctx.restore()


def draw25(ctx, name, t):
    rng = random.Random(name)
    if name in ('couple_flat', 'couple_flat_bigtv'):   # a cosy small flat: sage walls, a window on rooftops, a sofa; a tiny old TV, or the giant new one filling the wall
        big = name.endswith('bigtv')
        vgrad(ctx, Y0, FLOOR_Y, '#a5d6a7', '#c8e6c9')
        for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 60, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.08); ctx.fill()
        window(ctx, -460, 420, 300, 380, '#4fc3f7', '#e1f5fe', frame='#fafafa', t=t)
        for k in range(4): ctx.rectangle(-450 + k * 75, 700 - 40 * (k % 2), 60, 120); src(ctx, '#90a4ae'); ctx.fill()
        if big:
            _bigtv(ctx, 20, 380, 1040, 600, t, on=True, sky=True)
            ctx.save(); ctx.translate(-250, 1250); ctx.rotate(-0.12)   # the front door, off its hinges, leaning on the wall
            rrect(ctx, -110, -700, 220, 700, 8); fs(ctx, '#c62828', lw=7)
            for yy in (-640, -330): rrect(ctx, -80, yy, 160, 260, 6); fs(ctx, '#d84343', lw=4)
            ctx.arc(80, -360, 14, 0, 6.3); fs(ctx, '#ffd54f', lw=4)
            for yy in (-600, -120): rrect(ctx, -124, yy, 22, 60, 4); fs(ctx, '#9e9e9e', lw=3)
            ctx.restore()
            rrect(ctx, 200, 1060, 680, 70, 12); fs(ctx, '#6d4c41', lw=6)
            for k in range(6): rrect(ctx, 1120 + k * 30, 1180 - k * 52, 80, 40, 6); fs(ctx, '#d7ccc8', lw=4)   # the huge TV box, flattened in a pile
        else:
            rrect(ctx, 360, 900, 360, 180, 12); fs(ctx, '#6d4c41', lw=6)
            rrect(ctx, 430, 760, 220, 150, 20); fs(ctx, '#8d6e63', lw=6); rrect(ctx, 450, 778, 150, 112, 14); src(ctx, '#90a4ae'); ctx.fill()
            ctx.move_to(520, 760); ctx.line_to(470, 680); ctx.move_to(540, 760); ctx.line_to(610, 690); src(ctx, '#424242'); ctx.set_line_width(5); ctx.stroke()   # rabbit ears
            for k in range(3): ctx.move_to(460, 800 + k * 30); ctx.line_to(590, 800 + k * 30); src(ctx, '#ffffff', 0.2 + 0.2 * math.sin(t * 9 + k)); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, 820, 380, 220, 160, 10); fs(ctx, '#fff8e1', '#795548', 10)   # a framed picture of a balloon on the wall
            _balloon(ctx, 930, 445, 42, t)
        _sofa(ctx, 1150, 1260, '#ef6c00')
        plant(ctx, -330 if not big else -470, 1250, 1.0)
        floor_boards(ctx, '#d7ccc8', '#bcaaa4')
        ellipse(ctx, 540, 1480, 700, 120); src(ctx, '#ffcc80', 0.6); ctx.fill()
    elif name == 'tv_store':   # an electronics store: a whole wall of blank glowing screens in rising sizes, one gigantic screen in the middle
        vgrad(ctx, Y0, FLOOR_Y, '#263238', '#37474f')
        for k in range(10): ctx.move_to(-500 + k * 230, Y0); ctx.line_to(-420 + k * 230, 200); src(ctx, '#ffffff', 0.06); ctx.set_line_width(30); ctx.stroke()
        sizes = [(-470, 520, 220, 130), (-470, 700, 220, 130), (-200, 470, 280, 170), (-200, 680, 280, 170),
                 (1100, 470, 280, 170), (1100, 680, 280, 170), (1410, 520, 160, 110), (1410, 700, 160, 110)]
        for i, (x, y, w, h) in enumerate(sizes):
            rrect(ctx, x - 8, y - 8, w + 16, h + 16, 8); fs(ctx, '#111111', lw=5)
            ph = (t * 0.4 + i * 0.13) % 1
            vgrad(ctx, y, y + h, ['#ff7043', '#ab47bc', '#29b6f6', '#66bb6a'][i % 4], ['#ffe082', '#80deea', '#f8bbd0', '#fff59d'][(i + int(ph * 4)) % 4], x, x + w)
        _bigtv(ctx, 150, 330, 780, 480, t, on=True)   # the biggest one, with its own weather
        for k in range(5):
            ph = (t * 0.5 + k / 5) % 1; ctx.move_to(250 + k * 150, 360 + ph * 300); ctx.line_to(240 + k * 150, 390 + ph * 300); src(ctx, '#e1f5fe', 0.8 * (1 - ph)); ctx.set_line_width(5); ctx.stroke()
        ctx.rectangle(X0, 1000, X1 - X0, 30); src(ctx, '#546e7a'); ctx.fill()
        for k in range(14): glow(ctx, -470 + k * 150, 80, 90, (1, 1, 0.9), 0.15)
        vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#b0bec5')
        for k in range(8): ctx.move_to(-500 + k * 300, FLOOR_Y); ctx.line_to(-800 + k * 420, Y1); src(ctx, '#90a4ae', 0.5); ctx.set_line_width(4); ctx.stroke()
    elif name == 'balloon_field':   # sunrise meadow: three balloons rising far off, our big balloon inflating with its basket in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#ff8a65', '#ffe0b2')
        ctx.arc(-200, 980, 160, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, -200, 980, 500, (1, 0.9, 0.5), 0.4)
        for k, (bx, by, r, c) in enumerate(((-380, 300, 60, ('#8e24aa', '#ffffff')), (1250, 220, 80, ('#43a047', '#fff59d')), (1480, 520, 45, ('#1e88e5', '#ff7043')))):
            _balloon(ctx, bx + 12 * math.sin(t * 0.5 + k), by - (t * 6 % 200), r, t, c)
        ctx.move_to(X0, 1000);
        for k in range(12): ctx.line_to(-500 + k * 190, 960 + 40 * math.sin(k * 1.7))
        ctx.line_to(X1, FLOOR_Y); ctx.line_to(X0, FLOOR_Y); ctx.close_path(); src(ctx, '#7cb342'); ctx.fill()
        R = 260 + 6 * math.sin(t * 1.2)
        _balloon(ctx, 540, 420, R, t)
        ctx.move_to(540, 420 + R * 1.25); ctx.line_to(540, 1010); src(ctx, '#5d4037'); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, 440, 1020, 200, 170, 16); fs(ctx, '#a1887f', lw=7)
        for k in range(4): ctx.move_to(450, 1050 + k * 38); ctx.line_to(630, 1050 + k * 38); src(ctx, '#795548'); ctx.set_line_width(4); ctx.stroke()
        glow(ctx, 540, 990, 90, (1, 0.6, 0.1), 0.5 + 0.3 * math.sin(t * 10))   # burner flame
        vgrad(ctx, FLOOR_Y, Y1, '#8bc34a', '#558b2f')
        for k in range(40): gx = -490 + (k * 211) % 2060; gy = FLOOR_Y + 40 + (k * 149) % 900; ctx.move_to(gx, gy); ctx.line_to(gx + 8, gy - 30); ctx.line_to(gx + 16, gy); src(ctx, '#c5e1a5', 0.6); ctx.set_line_width(5); ctx.stroke()
    elif name == 'balloon_sky':   # high above a tiny town: clouds drifting past, a little news helicopter circling; the basket rim is drawn in front of the cast
        vgrad(ctx, Y0, Y1, '#29b6f6', '#e1f5fe')
        for k in range(6):
            cx = -500 + ((k * 397 - t * 60) % 2200); cy = 100 + (k * 173) % 700
            for dx, r in ((0, 70), (80, 95), (170, 60)): ctx.arc(cx + dx, cy, r, 0, 6.3); src(ctx, '#ffffff', 0.92); ctx.fill()
        # the town and river far below, peeking over the basket rim
        ctx.rectangle(X0, 1060, X1 - X0, 200); src(ctx, '#81c784'); ctx.fill()
        for k in range(36):
            hx_ = -500 + k * 60; hy_ = 1100 + 25 * math.sin(k * 1.3)
            ctx.rectangle(hx_, hy_, 40, 30); src(ctx, ['#ef9a9a', '#fff59d', '#ce93d8', '#80cbc4'][k % 4]); ctx.fill()
            ctx.move_to(hx_ - 5, hy_); ctx.line_to(hx_ + 20, hy_ - 20); ctx.line_to(hx_ + 45, hy_); src(ctx, '#8d6e63'); ctx.fill()
        ctx.move_to(X0, 1170); ctx.curve_to(200, 1140, 700, 1220, X1, 1160); ctx.line_to(X1, 1200); ctx.curve_to(700, 1260, 200, 1180, X0, 1215); ctx.close_path(); src(ctx, '#1e88e5'); ctx.fill()
        for k in range(30):
            hx = -500 + k * 72; hy = 1800 + 30 * math.sin(k * 1.3)
            ctx.rectangle(hx, hy, 50, 40); src(ctx, ['#ef9a9a', '#fff59d', '#ce93d8', '#80cbc4'][k % 4]); ctx.fill()
            ctx.move_to(hx - 6, hy); ctx.line_to(hx + 25, hy - 26); ctx.line_to(hx + 56, hy); src(ctx, '#8d6e63'); ctx.fill()
        ctx.move_to(X0, 1950); ctx.curve_to(200, 1880, 700, 2050, X1, 1900); ctx.line_to(X1, 2000); ctx.curve_to(700, 2120, 200, 1960, X0, 2030); ctx.close_path(); src(ctx, '#1e88e5'); ctx.fill()   # the river
        # the balloon above the cast, ropes down to the basket
        R = 300; BY = 250
        _balloon(ctx, 540, BY, R, t)
        for x0, x1 in ((540 - R * 0.3, -260), (540 + R * 0.3, 1340)):
            ctx.move_to(x0, BY + R * 1.05); ctx.line_to(x1, 1180); src(ctx, '#5d4037'); ctx.set_line_width(8); ctx.stroke()
        glow(ctx, 540, BY + R * 1.1, 120, (1, 0.6, 0.1), 0.35 + 0.25 * math.sin(t * 9))
        # the news helicopter circling in the distance (no markings)
        a = t * 0.5; hx = 540 + 640 * math.cos(a); hy = 470 + 60 * math.sin(a)
        ctx.save(); ctx.translate(hx, hy); ctx.scale(0.8, 0.8)
        ellipse(ctx, 0, 0, 80, 46); fs(ctx, '#ff7043', lw=5); ctx.move_to(70, -4); ctx.line_to(190, -10); ctx.line_to(190, 10); ctx.line_to(70, 14); ctx.close_path(); fs(ctx, '#ff7043', lw=5)
        ellipse(ctx, -30, -8, 34, 24); src(ctx, '#b3e5fc'); ctx.fill()
        bl = 140 * math.cos(t * 30); ctx.move_to(-bl, -56); ctx.line_to(bl, -56); src(ctx, '#263238'); ctx.set_line_width(8); ctx.stroke()
        ctx.move_to(0, -46); ctx.line_to(0, -56); ctx.stroke(); ctx.move_to(-50, 50); ctx.line_to(50, 50); ctx.stroke()
        ctx.restore()
    elif name in ('rink_gate', 'rink_park'):   # a park pond frozen for winter: rental hut with skates on the wall / the ice itself with skaters circling behind
        night = True
        vgrad(ctx, Y0, FLOOR_Y, '#1a237e', '#5c6bc0')
        for k in range(30): ctx.arc(-480 + (k * 173) % 2050, -260 + (k * 97) % 700, 4, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.5 * math.sin(t * 2 + k)); ctx.fill()
        for k in range(9):   # pines behind
            px = -480 + k * 250; ph = 520 + (k % 3) * 80
            ctx.move_to(px, 1000 - ph); ctx.line_to(px - 110, 1000); ctx.line_to(px + 110, 1000); ctx.close_path(); src(ctx, '#1b5e20'); ctx.fill()
            ctx.move_to(px, 1000 - ph); ctx.line_to(px - 40, 1000 - ph + 120); ctx.line_to(px + 40, 1000 - ph + 120); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()
        for k in range(16): lx = -470 + k * 140; ctx.arc(lx, 300 + 40 * math.sin(k * 0.8), 12, 0, 6.3); src(ctx, ['#ffd740', '#ff5252', '#69f0ae', '#40c4ff'][k % 4]); ctx.fill()
        ctx.move_to(X0, 300);
        for k in range(16): ctx.line_to(-470 + k * 140, 300 + 40 * math.sin(k * 0.8))
        src(ctx, '#263238'); ctx.set_line_width(3); ctx.stroke()
        if name == 'rink_gate':
            rrect(ctx, 260, 500, 560, 600, 14); fs(ctx, '#8d6e63', lw=8)
            ctx.move_to(220, 520); ctx.line_to(540, 330); ctx.line_to(860, 520); ctx.close_path(); fs(ctx, '#c62828', lw=8)
            ctx.move_to(220, 520); ctx.line_to(540, 330); ctx.line_to(860, 520); src(ctx, '#ffffff'); ctx.set_line_width(22); ctx.stroke()
            rrect(ctx, 320, 600, 440, 250, 10); fs(ctx, '#ffe082', lw=6)
            for k in range(5):   # skates hanging in the window
                sx = 360 + k * 85; sy = 640 + 20 * math.sin(t * 1.5 + k) * 0.3
                ctx.move_to(sx, 610); ctx.line_to(sx, sy); src(ctx, '#5d4037'); ctx.set_line_width(3); ctx.stroke()
                rrect(ctx, sx - 22, sy, 44, 80, 10); fs(ctx, '#ffffff', lw=4); ctx.move_to(sx - 30, sy + 96); ctx.line_to(sx + 34, sy + 96); src(ctx, '#90a4ae'); ctx.set_line_width(6); ctx.stroke()
            rrect(ctx, 300, 900, 480, 40, 8); fs(ctx, '#6d4c41', lw=5)
            for bx in (-420, 1140): rrect(ctx, bx, 1080, 300, 40, 8); fs(ctx, '#a1887f', lw=5); rrect(ctx, bx + 20, 1120, 24, 120, 4); rrect(ctx, bx + 256, 1120, 24, 120, 4); src(ctx, '#5d4037'); ctx.fill()
            vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#cfd8dc')
            for k in range(26): ctx.arc(-480 + (k * 211) % 2060, FLOOR_Y + 60 + (k * 149) % 900, 8, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        else:
            ctx.rectangle(X0, 960, X1 - X0, 50); src(ctx, '#ffffff'); ctx.fill()   # snowbank around the pond
            for k in range(7):   # skaters gliding round behind the cast
                ph = (t * 0.07 + k / 7) % 1; sx = X0 + ph * (X1 - X0); sy = 1010 + 20 * (k % 2)
                _skater(ctx, sx, sy, 0.75, ['#e53935', '#8e24aa', '#00897b', '#fb8c00', '#3949ab', '#d81b60', '#7cb342'][k], ['#ffdbac', '#c68642', '#8d5524', '#f1c27d'][k % 4], t, k)
            vgrad(ctx, 1010, Y1, '#b3e5fc', '#81d4fa')
            rrect(ctx, -500, 1080, 760, 170, 10); fs(ctx, '#ffffff', '#90a4ae', 6); rrect(ctx, -500, 1060, 770, 34, 10); fs(ctx, '#e53935', lw=5)   # the rink wall
            ph = (t * 0.16) % 1; kx = 1500 - ph * 2100
            _skater(ctx, kx, 1240, 1.6, '#ffb300', '#ffdbac', t * 2, 9)   # the four-year-old, gliding past backwards
            for k in range(14): ctx.move_to(-480 + k * 160, 1100 + (k * 97) % 900); ctx.curve_to(-380 + k * 160, 1060 + (k * 97) % 900, -260 + k * 160, 1140 + (k * 97) % 900, -160 + k * 160, 1100 + (k * 97) % 900); src(ctx, '#ffffff', 0.7); ctx.set_line_width(4); ctx.stroke()
            for k in range(4): glow(ctx, -300 + k * 560, 1500, 260, (1, 1, 1), 0.12)
    elif name == 'leftover_table':   # Mom's dining room after Christmas dinner: red wallpaper, a long table in the gap stacked with towers of lidded leftover containers
        vgrad(ctx, Y0, FLOOR_Y, '#b71c1c', '#e57373')
        for k in range(30): ctx.arc(-480 + (k * 137) % 2060, -200 + (k * 211) % 1100, 14, 0, 6.3); src(ctx, '#ffcdd2', 0.35); ctx.fill()
        ctx.rectangle(X0, 980, X1 - X0, 270); src(ctx, '#6d4c41'); ctx.fill(); ctx.rectangle(X0, 970, X1 - X0, 20); src(ctx, '#4e342e'); ctx.fill()
        window(ctx, -460, 360, 300, 400, '#0d1b3a', '#283593', frame='#fafafa', night=True, t=t)
        rrect(ctx, 1150, 380, 330, 230, 10); fs(ctx, '#fff8e1', '#ffb300', 12); ctx.arc(1315, 500, 60, 0, 6.3); src(ctx, '#ffcc80'); ctx.fill()
        ctx.arc(540, 150, 60, 0, 6.3); fs(ctx, '#fff59d', lw=5); glow(ctx, 540, 160, 300, (1, 0.95, 0.7), 0.3)   # lamp
        ctx.move_to(540, Y0); ctx.line_to(540, 90); src(ctx, '#424242'); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, 330, 1000, 420, 40, 10); fs(ctx, '#ffffff', lw=6); rrect(ctx, 360, 1040, 30, 210, 6); rrect(ctx, 690, 1040, 30, 210, 6); src(ctx, '#5d4037'); ctx.fill()
        for i, n in enumerate((4, 6, 5)):
            _stack(ctx, 370 + i * 120, 1000, n, 3 + i, w=100, h=56)
        floor_boards(ctx, '#a1887f', '#8d6e63')
    elif name in ('minimal_flat', 'minimal_flat_full'):   # Ruth's minimalist flat: white walls, one chair, one plant, one shelf with four spoons; '_full' has leftovers everywhere
        full = name.endswith('full')
        vgrad(ctx, Y0, FLOOR_Y, '#fafafa', '#eeeeee')
        window(ctx, 380, 360, 320, 420, '#0d1b3a', '#3949ab', frame='#ffffff', night=True, t=t)
        rrect(ctx, 1140, 520, 360, 24, 6); fs(ctx, '#d7ccc8', lw=4)   # the one shelf
        for k in range(4): ctx.move_to(1200 + k * 60, 516); ctx.line_to(1200 + k * 60, 450); src(ctx, '#9e9e9e'); ctx.set_line_width(8); ctx.stroke(); ellipse(ctx, 1200 + k * 60, 442, 14, 20); src(ctx, '#9e9e9e'); ctx.fill()
        rrect(ctx, -360, 960, 200, 30, 6); fs(ctx, '#ffffff', '#bdbdbd', 5)   # the one chair
        for x in (-350, -180): ctx.rectangle(x, 990, 14, 260); src(ctx, '#bdbdbd'); ctx.fill()
        ctx.rectangle(-180, 700, 14, 260); src(ctx, '#bdbdbd'); ctx.fill()
        plant(ctx, 1380, 1250, 1.1)
        rrect(ctx, 760, 840, 260, 410, 10); fs(ctx, '#ffffff', '#bdbdbd', 5)   # a slim white fridge
        ctx.rectangle(980, 900, 10, 120); src(ctx, '#9e9e9e'); ctx.fill()
        if full:
            _stack(ctx, 330, 1250, 6, 1, w=110, h=60); _stack(ctx, 460, 1250, 4, 2, w=110, h=60); _stack(ctx, 590, 1250, 7, 5, w=110, h=60)
            _stack(ctx, 1170, 516, 2, 4, w=110, h=56); _stack(ctx, 1320, 516, 2, 6, w=110, h=56)
            _stack(ctx, -350, 960, 3, 0, w=90, h=50)
            _stack(ctx, 800, 840, 3, 3, w=90, h=50)
            ctx.save(); ctx.translate(890, 1100); ctx.rotate(0.3 * math.sin(t * 2))   # the fridge door bursting open
            rrect(ctx, 0, -230, 240, 400, 10); fs(ctx, '#ffffff', '#bdbdbd', 5); ctx.restore()
            for k in range(4): _container(ctx, 790, 880 + k * 90, 150, 70, FOODS[k])
        floor_boards(ctx, '#e0e0e0', '#cfcfcf')
    else:
        raise ValueError(f'unknown set {name}')


def draw_front25(ctx, name, t):
    if name == 'balloon_sky':   # the wicker basket rim, in front of the cast up to their waists
        top = 1250
        rrect(ctx, -320, top, 1720, 900, 40); fs(ctx, '#a1887f', lw=10)
        for k in range(9): ctx.move_to(-320, top + 50 + k * 90); ctx.line_to(1400, top + 50 + k * 90); src(ctx, '#795548'); ctx.set_line_width(6); ctx.stroke()
        for k in range(30): ctx.move_to(-300 + k * 58, top); ctx.line_to(-300 + k * 58, top + 900); src(ctx, '#8d6e63', 0.6); ctx.set_line_width(4); ctx.stroke()
        rrect(ctx, -340, top - 30, 1760, 60, 30); fs(ctx, '#6d4c41', lw=8)
