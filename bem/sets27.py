"""Best Earthly Memes sets added 27 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere: tip screens, carts, cards and shops are shapes and colours only.
Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875 (gap ~360-720)."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets26 import _firework

NEW27 = ['smoothie_bar', 'froyo_bar', 'pier_day', 'pier_dusk', 'party_store', 'pier_night', 'pier_night_sold',
         'card_table', 'mailbox_corner', 'gran_flat']
FRONT27 = []
FUN = ['#ff4081', '#ffd740', '#40c4ff', '#69f0ae', '#b388ff', '#ff6e40']


def _swirl(ctx, x, y, w, layers, cols, sprinkles=0, seed=1):
    """a froyo swirl: stacked soft blobs, narrowing upward, with optional sprinkles"""
    rng = random.Random(seed)
    for k in range(layers):
        ww = w * (1 - 0.55 * k / max(1, layers))
        ellipse(ctx, x + (k % 2 * 2 - 1) * w * 0.04, y - k * w * 0.32, ww * 0.55, w * 0.2); fs(ctx, cols[k % len(cols)], lw=5)
    ctx.move_to(x - w * 0.12, y - layers * w * 0.32 + 6); ctx.curve_to(x, y - layers * w * 0.32 - w * 0.4, x + w * 0.1, y - layers * w * 0.32 - w * 0.2, x + w * 0.16, y - layers * w * 0.32 - w * 0.34)
    src(ctx, cols[(layers - 1) % len(cols)]); ctx.set_line_width(w * 0.12); ctx.stroke()
    for k in range(sprinkles):
        sx = x + rng.uniform(-0.45, 0.45) * w * (1 - 0.5 * (k % layers) / layers); sy = y - rng.uniform(0, layers) * w * 0.32
        ctx.save(); ctx.translate(sx, sy); ctx.rotate(rng.uniform(0, 3)); rrect(ctx, -9, -3, 18, 6, 3); src(ctx, FUN[k % 6]); ctx.fill(); ctx.restore()


def _cart(ctx, x, col, goods, t, lights=False, w=380):
    """a pier vendor cart on two wheels with a striped canopy; goods = 'hats' | 'horns' | 'both'"""
    rrect(ctx, x - w / 2, 900, w, 260, 18); fs(ctx, col, lw=8)
    rrect(ctx, x - w / 2 + 20, 920, w - 40, 60, 10); fs(ctx, '#fff8e1', lw=5)
    for s in (-1, 1): ctx.move_to(x + s * (w / 2 - 20), 900); ctx.line_to(x + s * (w / 2 - 20), 560); src(ctx, '#5d4037'); ctx.set_line_width(14); ctx.stroke()
    for k in range(6):   # striped canopy
        x0 = x - w / 2 - 30 + k * (w + 60) / 6.0
        ctx.move_to(x0, 560); ctx.line_to(x0 + (w + 60) / 6.0, 560); ctx.line_to(x0 + (w + 60) / 6.0, 610); ctx.curve_to(x0 + (w + 60) / 9.0, 640, x0 + (w + 60) / 18.0, 640, x0, 610); ctx.close_path()
        src(ctx, ['#ffffff', col][k % 2]); ctx.fill()
    ctx.rectangle(x - w / 2 - 30, 540, w + 60, 24); src(ctx, col); ctx.fill()
    for s in (-1, 1): ctx.arc(x + s * (w / 2 - 70), 1180, 52, 0, 6.3); fs(ctx, '#37474f', lw=7); ctx.arc(x + s * (w / 2 - 70), 1180, 16, 0, 6.3); src(ctx, '#cfd8dc'); ctx.fill()
    n = 0 if goods == 'none' else 5
    for k in range(n):
        gx = x - w / 2 + 50 + k * (w - 100) / (n - 1); gy = 910 + 4 * math.sin(t * 4 + k)
        kind = goods if goods != 'both' else ('hats' if k % 2 == 0 else 'horns')
        if kind == 'hats':
            ctx.move_to(gx - 30, gy); ctx.line_to(gx, gy - 100); ctx.line_to(gx + 30, gy); ctx.close_path(); fs(ctx, FUN[k % 6], lw=4)
            ctx.arc(gx, gy - 104, 12, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
            for d in range(3): ctx.arc(gx - 8 + d * 9, gy - 30 - d * 22, 5, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
        else:
            ctx.save(); ctx.translate(gx, gy - 40); ctx.rotate(-0.5 + 0.1 * math.sin(t * 5 + k))
            rrect(ctx, -50, -10, 70, 20, 8); fs(ctx, FUN[(k + 2) % 6], lw=4)
            ctx.move_to(20, -10); ctx.line_to(56, -26); ctx.line_to(56, 26); ctx.line_to(20, 10); ctx.close_path(); fs(ctx, '#ffd740', lw=4)
            ctx.restore()
    if lights:
        for k in range(9):
            lx = x - w / 2 - 20 + k * (w + 40) / 8.0
            on = (int(t * 4) + k) % 2
            ctx.arc(lx, 535, 12, 0, 6.3); src(ctx, FUN[k % 6], 1.0 if on else 0.4); ctx.fill()
            if on: glow(ctx, lx, 535, 40, (1, 0.9, 0.6), 0.25)


def _crowd(ctx, xs, y, t, s=1.0, seed=3, cheer=False):
    """small background people (pier crowd), simple shapes, swaying"""
    rng = random.Random(seed)
    for k, x in enumerate(xs):
        top = rng.choice(['#e57373', '#64b5f6', '#81c784', '#ffb74d', '#ba68c8', '#4db6ac', '#f06292'])
        skin = rng.choice(['#ffdbac', '#f1c27d', '#c68642', '#8d5524', '#e0ac69'])
        hair = rng.choice(['#3e2723', '#1a1a1a', '#ffb300', '#6d4c41', '#bdbdbd'])
        h = rng.uniform(0.85, 1.1) * s; sw = 6 * math.sin(t * 3 + k) * s
        bx = x + sw
        rrect(ctx, bx - 34 * h, y - 150 * h, 68 * h, 150 * h, 24 * h); fs(ctx, top, lw=4)
        ctx.arc(bx, y - 185 * h, 34 * h, 0, 6.3); fs(ctx, skin, lw=4)
        ctx.arc(bx, y - 192 * h, 36 * h, math.pi, 0); src(ctx, hair); ctx.fill()
        if cheer:
            for sd in (-1, 1):
                ctx.move_to(bx + sd * 30 * h, y - 130 * h); ctx.line_to(bx + sd * 60 * h, y - (230 + 20 * math.sin(t * 6 + k)) * h)
                src(ctx, top); ctx.set_line_width(16 * h); ctx.stroke()


def _gull(ctx, x, y, t, k):
    f = 20 * math.sin(t * 6 + k)
    ctx.move_to(x - 40, y + f * 0.3); ctx.curve_to(x - 20, y - 20 - f, x - 5, y - 10, x, y); ctx.curve_to(x + 5, y - 10, x + 20, y - 20 - f, x + 40, y + f * 0.3)
    src(ctx, '#ffffff'); ctx.set_line_width(7); ctx.stroke()


def _pier(ctx, t, mode, sold=False):
    """the seaside pier: 'day' (two rival carts far apart), 'dusk' (sunset, a big crowd), 'night' (fireworks, the carts pushed together)"""
    if mode == 'day': vgrad(ctx, Y0, 860, '#4fc3f7', '#e1f5fe')
    elif mode == 'dusk': vgrad(ctx, Y0, 860, '#5e35b1', '#ffab91')
    else: vgrad(ctx, Y0, 860, '#0b1030', '#283593')
    if mode == 'day':
        ctx.arc(1350, 120, 90, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, 1350, 120, 300, (1, 1, 0.7), 0.3)
        for i in range(3):
            cx = -300 + ((i * 640 + t * 12) % 2100)
            for dx, r in ((0, 46), (50, 60), (108, 40)): ctx.arc(cx + dx, 160 + i * 60, r, 0, 6.3)
            src(ctx, '#ffffff', 0.9); ctx.fill()
        for k in range(3): _gull(ctx, -200 + ((k * 500 + t * 60) % 1900), 260 + k * 70, t, k)
    elif mode == 'dusk':
        ctx.arc(540, 860, 200, math.pi, 0); src(ctx, '#ff7043'); ctx.fill(); glow(ctx, 540, 820, 600, (1, 0.6, 0.3), 0.35)
    else:
        for k in range(40): ctx.arc(-500 + (k * 197) % 2080, -280 + (k * 113) % 900, 3, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.4 * math.sin(t * 3 + k)); ctx.fill()
        for k, (fx, fy, c) in enumerate(((-250, 200, '#ff4081'), (300, 120, '#ffd740'), (820, 220, '#69f0ae'), (1350, 140, '#40c4ff'))): _firework(ctx, fx, fy, t, k * 0.27, c)
    # far ferris wheel at the left
    wx, wy, R = -260, 560, 260
    ctx.arc(wx, wy, R, 0, 6.3); src(ctx, '#ffffff' if mode == 'day' else '#ffcc80', 0.8); ctx.set_line_width(10); ctx.stroke()
    for k in range(10):
        a = k * math.pi / 5 + t * 0.15
        ctx.move_to(wx, wy); ctx.line_to(wx + R * math.cos(a), wy + R * math.sin(a)); ctx.set_line_width(4); ctx.stroke()
        ctx.arc(wx + R * math.cos(a), wy + R * math.sin(a) + 20, 22, 0, 6.3); src(ctx, FUN[k % 6], 0.95); ctx.fill(); src(ctx, '#ffffff' if mode == 'day' else '#ffcc80', 0.8)
    ctx.move_to(wx - 140, 860); ctx.line_to(wx, wy); ctx.line_to(wx + 140, 860); src(ctx, '#90a4ae'); ctx.set_line_width(12); ctx.stroke()
    # the sea
    vgrad(ctx, 860, 1000, '#0288d1' if mode == 'day' else ('#7e57c2' if mode == 'dusk' else '#1a237e'), '#01579b' if mode == 'day' else '#311b92')
    for k in range(10): ctx.move_to(-500 + ((k * 230 + t * 50) % 2100), 900 + (k % 3) * 30); ctx.line_to(-430 + ((k * 230 + t * 50) % 2100), 900 + (k % 3) * 30); src(ctx, '#ffffff', 0.5); ctx.set_line_width(5); ctx.stroke()
    # railing
    ctx.rectangle(X0, 960, X1 - X0, 16); src(ctx, '#ffffff' if mode == 'day' else '#d7ccc8'); ctx.fill()
    for x in range(-500, 1600, 90): ctx.rectangle(x, 960, 12, 120); ctx.fill()
    ctx.rectangle(X0, 1060, X1 - X0, 14); ctx.fill()
    if mode in ('dusk', 'night'):   # string lights along the railing posts
        for k in range(22):
            lx = -490 + k * 98; ly = 940 + 18 * math.sin(k * 0.9)
            ctx.arc(lx, ly, 10, 0, 6.3); src(ctx, FUN[k % 6], 0.9); ctx.fill(); glow(ctx, lx, ly, 30, (1, 0.9, 0.6), 0.2)
    if mode == 'night':
        _crowd(ctx, [-430, -330, -230, 260, 330, 750, 820, 1250, 1350, 1450], 1170, t, 0.95, seed=11, cheer=True)
        g = 'none' if sold else 'both'
        _cart(ctx, 400, '#e53935', g, t, lights=True, w=300)
        _cart(ctx, 680, '#1e88e5', g, t, lights=True, w=300)
        glow(ctx, 540, 900, 420, (1, 0.85, 0.5), 0.15 + 0.07 * math.sin(t * 5))
    else:
        if mode == 'dusk':
            _crowd(ctx, [300, 380, 460, 540, 620, 700, 780], 1140, t, 0.85, seed=7, cheer=True)
            _crowd(ctx, [-120, 1200], 1170, t, 0.9, seed=9)
        else:
            _crowd(ctx, [420, 660], 1130, t, 0.8, seed=5)
        _cart(ctx, -250, '#e53935', 'hats', t, lights=(mode == 'dusk'))
        _cart(ctx, 1330, '#1e88e5', 'horns', t, lights=(mode == 'dusk'))
    floor_boards(ctx, '#bcaaa4' if mode == 'day' else '#8d6e63', '#a1887f' if mode == 'day' else '#6d4c41')
    ellipse(ctx, 540, 1480, 700, 110); src(ctx, '#000000', 0.08); ctx.fill()


def _card(ctx, x, y, w, ang=0.0):
    """a folded thank-you card standing up: cream, a red heart and a little flower (no lettering)"""
    h = w * 1.3
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.move_to(-w / 2, 0); ctx.line_to(-w / 2 - w * 0.12, -h); ctx.line_to(w * 0.02, -h - w * 0.06); ctx.line_to(0, 0); ctx.close_path(); fs(ctx, '#f3e5c8', lw=max(3, w * 0.03))
    rrect(ctx, 0, -h, w / 2 + w * 0.05, h, 4); fs(ctx, '#fff8e1', lw=max(3, w * 0.03))
    hx, hy, r = w * 0.26, -h * 0.6, w * 0.11
    ctx.move_to(hx, hy + r * 1.4); ctx.curve_to(hx - r * 2.2, hy - r * 0.2, hx - r * 0.8, hy - r * 1.8, hx, hy - r * 0.6)
    ctx.curve_to(hx + r * 0.8, hy - r * 1.8, hx + r * 2.2, hy - r * 0.2, hx, hy + r * 1.4); src(ctx, '#e53935'); ctx.fill()
    for k in range(5): a = k * 1.256; ctx.arc(w * 0.26 + math.cos(a) * w * 0.06, -h * 0.25 + math.sin(a) * w * 0.06, w * 0.04, 0, 6.3); src(ctx, '#7e57c2'); ctx.fill()
    ctx.arc(w * 0.26, -h * 0.25, w * 0.03, 0, 6.3); src(ctx, '#ffd740'); ctx.fill()
    ctx.restore()


def draw27(ctx, name, t):
    if name == 'smoothie_bar':   # a bright smoothie bar: fruit wall, blenders, and a big tip screen on a stand in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#b2dfdb', '#e0f2f1')
        for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 60, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.12); ctx.fill()
        for k in range(9):   # fruit icons along the top (no lettering)
            fx = -420 + k * 250; fy = 300
            if k % 3 == 0: ctx.arc(fx, fy, 50, 0, 6.3); fs(ctx, '#ff9800', lw=5)
            elif k % 3 == 1: ellipse(ctx, fx, fy, 30, 60, 0.6); fs(ctx, '#fdd835', lw=5)
            else: ctx.arc(fx, fy + 10, 46, 0, 6.3); fs(ctx, '#e53935', lw=5); ellipse(ctx, fx + 10, fy - 40, 18, 9, -0.5); src(ctx, '#43a047'); ctx.fill()
        for k, bx in enumerate((-380, -200, 1300, 1460)):   # blenders on the back counter
            rrect(ctx, bx - 40, 820, 80, 70, 8); fs(ctx, '#455a64', lw=5)
            ctx.move_to(bx - 36, 820); ctx.line_to(bx - 46, 640); ctx.line_to(bx + 46, 640); ctx.line_to(bx + 36, 820); ctx.close_path(); fs(ctx, FUN[k], '#263238', 5, 0.8)
            ctx.arc(bx, 720 + 20 * math.sin(t * 8 + k), 16, 0, 6.3); src(ctx, '#ffffff', 0.6); ctx.fill()
        ctx.rectangle(X0, 890, X1 - X0, 30); src(ctx, '#fafafa'); ctx.fill()
        rrect(ctx, X0, 1000, X1 - X0, 250, 0); fs(ctx, '#4db6ac', lw=6)   # the front counter
        for k in range(14): ctx.rectangle(-480 + k * 150, 1030, 90, 190); src(ctx, '#ffffff', 0.15); ctx.fill()
        # the tip screen on a stand, in the gap: three big round buttons that pulse
        rrect(ctx, 520, 900, 40, 110, 6); fs(ctx, '#78909c', lw=5)
        ctx.save(); ctx.translate(540, 760); ctx.rotate(-0.08)
        rrect(ctx, -170, -150, 340, 260, 24); fs(ctx, '#263238', lw=8); rrect(ctx, -150, -130, 300, 220, 12); src(ctx, '#e3f2fd'); ctx.fill()
        for k, c in enumerate(('#ffd740', '#ff9100', '#ff1744')):
            p = 1 + 0.12 * max(0, math.sin(t * 5 - k * 0.8))
            ctx.arc(-100 + k * 90 + (12 if k == 2 else 0), -20, (26, 34, 52)[k] * p, 0, 6.3); fs(ctx, c, lw=5)
        rrect(ctx, -110, 40, 220, 30, 10); fs(ctx, '#b0bec5', lw=4)
        ctx.restore()
        floor_boards(ctx, '#ffe0b2', '#ffcc80')
    elif name == 'froyo_bar':   # a pastel frozen-yogurt bar: a wall of swirl machines, a toppings bar, and a giant machine in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#f8bbd0', '#fce4ec')
        for k in range(10):   # hanging cone lamps
            lx = -450 + k * 230
            ctx.move_to(lx, Y0); ctx.line_to(lx, 150); src(ctx, '#6d4c41'); ctx.set_line_width(4); ctx.stroke()
            ctx.move_to(lx - 50, 230); ctx.line_to(lx, 150); ctx.line_to(lx + 50, 230); ctx.close_path(); fs(ctx, FUN[k % 6], lw=4)
            glow(ctx, lx, 250, 90, (1, 1, 0.85), 0.25)
        for k in range(8):   # the wall of small machines (skip the gap)
            mx = -440 + k * 290
            if 280 < mx < 800: continue
            rrect(ctx, mx - 80, 560, 160, 330, 16); fs(ctx, '#eceff1', '#607d8b', 6)
            for s in (-1, 1): rrect(ctx, mx + s * 40 - 12, 500, 24, 70, 8); fs(ctx, FUN[(k + (s > 0)) % 6], lw=4)
            rrect(ctx, mx - 20, 820, 40, 40, 6); fs(ctx, '#90a4ae', lw=4)
        # toppings bar: bowls of colourful dots on the counter
        rrect(ctx, X0, 960, X1 - X0, 40, 6); fs(ctx, '#ffffff', lw=6)
        rng = random.Random(4)
        for k in range(12):
            bx = -460 + k * 180
            if 300 < bx < 780: continue
            ellipse(ctx, bx, 950, 70, 26); fs(ctx, '#fafafa', lw=4)
            for d in range(9): ctx.arc(bx + rng.uniform(-50, 50), 940 + rng.uniform(-10, 4), 7, 0, 6.3); src(ctx, FUN[(k + d) % 6]); ctx.fill()
        rrect(ctx, X0, 1000, X1 - X0, 250, 0); fs(ctx, '#ce93d8', lw=6)
        # the giant machine in the gap, a swirl that grows on the beat
        rrect(ctx, 380, 420, 320, 540, 28); fs(ctx, '#f5f5f5', '#546e7a', 8)
        for k, c in enumerate(('#f48fb1', '#fff59d', '#a5d6a7')): rrect(ctx, 420 + k * 90, 360, 60, 90, 14); fs(ctx, c, lw=5)
        rrect(ctx, 500, 640, 80, 70, 10); fs(ctx, '#90a4ae', lw=5)
        beat = abs(math.sin(t * math.pi * 2.1))
        for k in range(5): ctx.arc(470 + k * 35, 480, 10, 0, 6.3); src(ctx, FUN[k], 0.4 + 0.6 * ((int(t * 4) + k) % 2)); ctx.fill()
        ctx.move_to(470, 910); ctx.line_to(490, 960); ctx.line_to(590, 960); ctx.line_to(610, 910); ctx.close_path(); fs(ctx, '#ffffff', lw=5)
        glow(ctx, 540, 760, 260, (1, 0.85, 0.95), 0.15 + 0.1 * beat)
        vgrad(ctx, FLOOR_Y, Y1, '#fafafa', '#e1bee7')
        for x in range(-500, 1600, 140):
            for y in range(FLOOR_Y, 2350, 140): ctx.rectangle(x + (70 if (y // 140) % 2 else 0), y, 70, 70); src(ctx, '#f8bbd0', 0.5); ctx.fill()
    elif name in ('pier_day', 'pier_dusk', 'pier_night', 'pier_night_sold'):
        _pier(ctx, t, name.split('_')[1], sold=name.endswith('sold'))
    elif name == 'party_store':   # a party-supply store at night: shelves of cone hats and horns, balloon bunches, a confetti tube in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#fff3e0', '#ffe0b2')
        for k in range(12): glow(ctx, -470 + k * 190, 60, 110, (1, 1, 0.9), 0.18)
        for sx in (-430, 1020):   # two tall shelves
            rrect(ctx, sx, 420, 540, 830, 10); fs(ctx, '#8d6e63', lw=7)
            for r in range(4):
                yy = 600 + r * 200; ctx.rectangle(sx + 10, yy, 520, 16); src(ctx, '#5d4037'); ctx.fill()
                for j in range(7):
                    gx = sx + 50 + j * 72
                    if r % 2 == 0:
                        ctx.move_to(gx - 26, yy); ctx.line_to(gx, yy - 110); ctx.line_to(gx + 26, yy); ctx.close_path(); fs(ctx, FUN[(r + j) % 6], lw=4)
                        ctx.arc(gx, yy - 114, 10, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
                    else:
                        rrect(ctx, gx - 30, yy - 70, 60, 70, 8); fs(ctx, FUN[(r + j + 3) % 6], lw=4)
                        ctx.arc(gx, yy - 36, 14, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
        for k, (bx, by) in enumerate(((330, 380), (750, 360))):   # balloon bunches above the gap
            for j in range(5):
                x = bx + (j - 2) * 46 + 8 * math.sin(t * 2 + j); y = by - (j % 2) * 60 + 6 * math.sin(t * 3 + j)
                ctx.move_to(x, y + 52); ctx.line_to(bx, by + 280); src(ctx, '#9e9e9e'); ctx.set_line_width(3); ctx.stroke()
                ellipse(ctx, x, y, 40, 52); fs(ctx, FUN[(j + k * 2) % 6], lw=4)
        # a giant confetti cannon display in the gap, puffing confetti
        rrect(ctx, 470, 760, 140, 400, 20); fs(ctx, '#ab47bc', lw=7)
        for k in range(4): ctx.rectangle(470, 820 + k * 80, 140, 20); src(ctx, '#ffd740'); ctx.fill()
        rng = random.Random(int(t * 3))
        for k in range(26):
            p = (t * 0.9 + k / 26.0) % 1
            cx = 540 + math.sin(k * 2.3) * 200 * p; cy = 750 - 380 * p + 300 * p * p
            ctx.save(); ctx.translate(cx, cy); ctx.rotate(k + t * 4); ctx.rectangle(-10, -5, 20, 10); src(ctx, FUN[k % 6], 1 - p * 0.6); ctx.fill(); ctx.restore()
        rrect(ctx, 450, 1150, 180, 100, 10); fs(ctx, '#6d4c41', lw=6)
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#b0bec5')
        for k in range(12): ctx.move_to(-500 + k * 200, FLOOR_Y); ctx.line_to(-900 + k * 300, Y1); src(ctx, '#90a4ae', 0.5); ctx.set_line_width(4); ctx.stroke()
    elif name == 'card_table':   # Ozzie's mom's kitchen at night: a table in the gap with a lamp, blank cards, pens and crumpled drafts
        vgrad(ctx, Y0, FLOOR_Y, '#ffe082', '#fff8e1')
        for x in range(-500, 1600, 160): ctx.rectangle(x, Y0, 80, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.18); ctx.fill()
        window(ctx, -300, 420, 420, 400, '#1a237e', '#3949ab', frame='#fafafa', night=True, t=t)
        ctx.save(); ctx.rectangle(-300, 420, 420, 400); ctx.clip()
        for k in range(40): ctx.arc(-300 + (k * 97) % 420, 420 + ((k * 61 + t * 70) % 400), 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        ctx.restore()
        ctx.arc(1300, 560, 90, 0, 6.3); fs(ctx, '#fff8e1', lw=7)   # clock, no numbers
        for a, l in ((t * 0.2 + 2, 55), (t * 2.4, 72)): ctx.move_to(1300, 560); ctx.line_to(1300 + l * math.sin(a), 560 - l * math.cos(a)); src(ctx, '#1b1418'); ctx.set_line_width(7); ctx.stroke()
        for k in range(4): rrect(ctx, 1180 + k * 70, 760, 50, 70, 8); fs(ctx, FUN[k], lw=4)   # jars on a shelf
        ctx.rectangle(1150, 830, 320, 14); src(ctx, '#8d6e63'); ctx.fill()
        # the table and lamp
        ctx.move_to(540, 380); ctx.line_to(540, 560); src(ctx, '#5d4037'); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(440, 640); ctx.line_to(490, 560); ctx.line_to(590, 560); ctx.line_to(640, 640); ctx.close_path(); fs(ctx, '#ef6c00', lw=5)
        glow(ctx, 540, 900, 380, (1, 0.9, 0.6), 0.3)
        rrect(ctx, 320, 1000, 440, 36, 8); fs(ctx, '#a1683a', lw=6)
        for lx in (345, 715): rrect(ctx, lx, 1036, 22, 214, 4); fs(ctx, '#8d5524', lw=4)
        for k in range(3): rrect(ctx, 560 + k * 14, 960 - k * 10, 150, 40, 4); fs(ctx, '#fffde7', lw=3)
        ctx.save(); ctx.translate(650, 980); ctx.rotate(-0.4); rrect(ctx, -60, -7, 120, 14, 6); fs(ctx, '#1e88e5', lw=3); ctx.restore()
        rng = random.Random(8)
        for k in range(9):   # crumpled drafts on the table and the floor
            cx = rng.uniform(340, 740) if k < 3 else rng.uniform(250, 830); cy = 985 if k < 3 else rng.uniform(1260, 1340)
            ctx.arc(cx, cy - 24, 26, 0, 6.3); fs(ctx, '#ffffff', lw=4)
            for j in range(3): ctx.move_to(cx - 16 + j * 10, cy - 40); ctx.line_to(cx - 6 + j * 10, cy - 12); src(ctx, '#bdbdbd'); ctx.set_line_width(3); ctx.stroke()
        floor_boards(ctx, '#bcaaa4', '#a1887f')
    elif name == 'mailbox_corner':   # a snowy small-town corner at dusk: lamp post, hedge, and a big blue mailbox in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#5c6bc0', '#ffccbc')
        x = -500; rng = random.Random(21)
        while x < 1580:   # little houses with lit windows
            w = rng.uniform(300, 400); h = rng.uniform(360, 480)
            ctx.rectangle(x, 980 - h, w - 20, h); src(ctx, rng.choice(['#a1887f', '#90a4ae', '#bcaaa4', '#9fa8da'])); ctx.fill()
            ctx.move_to(x - 20, 980 - h); ctx.line_to(x + (w - 20) / 2, 980 - h - 140); ctx.line_to(x + w, 980 - h); ctx.close_path(); src(ctx, '#fafafa'); ctx.fill()
            for j in range(2): rrect(ctx, x + 40 + j * (w - 140), 980 - h + 80, 70, 90, 6); src(ctx, '#ffe082'); ctx.fill()
            x += w
        ctx.rectangle(X0, 960, X1 - X0, 60); src(ctx, '#2e7d32'); ctx.fill()   # hedge
        for k in range(24): ctx.arc(-500 + k * 90, 960, 46, math.pi, 0); src(ctx, '#388e3c'); ctx.fill(); ellipse(ctx, -500 + k * 90, 930, 40, 12); src(ctx, '#ffffff'); ctx.fill()
        for lx in (-250, 1330):   # lamp posts
            ctx.rectangle(lx - 9, 640, 18, 610); src(ctx, '#263238'); ctx.fill(); ctx.arc(lx, 630, 34, 0, 6.3); fs(ctx, '#fff59d', lw=5); glow(ctx, lx, 630, 160, (1, 0.95, 0.6), 0.3)
        # the mailbox: round top, a slot, a little flag; snow cap
        rrect(ctx, 500, 1120, 80, 130, 6); fs(ctx, '#1565c0', lw=6)
        ctx.move_to(400, 1120); ctx.line_to(400, 820); ctx.curve_to(400, 680, 680, 680, 680, 820); ctx.line_to(680, 1120); ctx.close_path(); fs(ctx, '#1e88e5', lw=8)
        rrect(ctx, 460, 830, 160, 22, 10); src(ctx, '#0d47a1'); ctx.fill()
        ctx.rectangle(420, 960, 240, 12); src(ctx, '#1565c0'); ctx.fill()
        ctx.move_to(404, 770); ctx.curve_to(420, 690, 660, 690, 676, 770); ctx.curve_to(600, 740, 480, 760, 404, 770); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, 680, 840, 14, 90, 3); fs(ctx, '#c62828', lw=3); rrect(ctx, 694, 840, 50, 34, 4); fs(ctx, '#e53935', lw=3)
        vgrad(ctx, FLOOR_Y, Y1, '#fafafa', '#cfd8dc')
        for k in range(36): ctx.arc(-500 + (k * 173) % 2080, -300 + ((k * 211 + t * 90) % 1550), 7, 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name == 'gran_flat':   # Grandma Wren's lilac flat: armchair, knitting basket, a fireplace in the gap with a clock on the mantel
        vgrad(ctx, Y0, FLOOR_Y, '#d1c4e9', '#ede7f6')
        for x in range(-500, 1600, 100):
            for y in range(-300, FLOOR_Y, 100): ctx.arc(x + (50 if (y // 100) % 2 else 0), y, 8, 0, 6.3); src(ctx, '#b39ddb', 0.5); ctx.fill()
        window(ctx, 1150, 420, 360, 380, '#ffcc80', '#fff3e0', frame='#fafafa', t=t)
        # fireplace and mantel in the gap
        rrect(ctx, 330, 920, 420, 330, 8); fs(ctx, '#a1887f', lw=7)
        rrect(ctx, 430, 1010, 220, 240, 60); src(ctx, '#3e2723'); ctx.fill()
        for k in range(3):
            fy = 1200 - 30 * abs(math.sin(t * 5 + k)); ctx.move_to(470 + k * 60, 1240); ctx.curve_to(460 + k * 60, fy, 500 + k * 60, fy - 40, 510 + k * 60, 1240); src(ctx, '#ff9800'); ctx.fill()
        glow(ctx, 540, 1180, 200, (1, 0.6, 0.2), 0.25 + 0.08 * math.sin(t * 7))
        rrect(ctx, 300, 900, 480, 34, 6); fs(ctx, '#6d4c41', lw=6)
        ctx.arc(540, 800, 70, 0, 6.3); fs(ctx, '#fff8e1', '#6d4c41', 7)   # a mantel clock, no numbers
        for a, l in ((t * 0.2 + 1, 38), (t * 2, 52)): ctx.move_to(540, 800); ctx.line_to(540 + l * math.sin(a), 800 - l * math.cos(a)); src(ctx, '#1b1418'); ctx.set_line_width(6); ctx.stroke()
        for k, (fx, c) in enumerate(((360, '#80cbc4'), (720, '#f48fb1'))): rrect(ctx, fx - 30, 820, 60, 80, 6); fs(ctx, '#ffd54f', lw=4); rrect(ctx, fx - 20, 830, 40, 60, 4); src(ctx, c); ctx.fill()
        # armchair at the far left, knitting basket with yarn
        rrect(ctx, -440, 950, 320, 300, 60); fs(ctx, '#8e24aa', lw=7); rrect(ctx, -400, 1060, 240, 120, 30); fs(ctx, '#ab47bc', lw=5)
        ellipse(ctx, -60, 1220, 80, 36); fs(ctx, '#a1683a', lw=5)
        for k, c in enumerate(('#e53935', '#43a047', '#fdd835')): ctx.arc(-90 + k * 30, 1190, 26, 0, 6.3); fs(ctx, c, lw=4)
        plant(ctx, 1450, 1250, 1.1)
        floor_boards(ctx, '#a1887f', '#8d6e63')
        ellipse(ctx, 540, 1470, 680, 120); src(ctx, '#9575cd', 0.4); ctx.fill()


def draw_front27(ctx, name, t):
    pass
