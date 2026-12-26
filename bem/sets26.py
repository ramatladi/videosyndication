"""Best Earthly Memes sets added 26 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere: cards, shops and boxes are shapes and colours only.
Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875 (gap ~360-720)."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW26 = ['saver_den', 'saver_den_big', 'mall_court', 'pj_flat', 'jog_river', 'pj_flat_nye',
         'flatpack_room', 'tool_store', 'flatpack_built', 'flatpack_morning']
FRONT26 = []


def _gift_card(ctx, x, y, w):
    """a blank gift card: teal with a gold stripe and a little bow shape (no lettering)"""
    h = w * 0.62
    rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.08); fs(ctx, '#26a69a', lw=max(3, w * 0.03))
    ctx.rectangle(x - w / 2, y - h * 0.12, w, h * 0.16); src(ctx, '#ffd54f'); ctx.fill()
    for s in (-1, 1): ellipse(ctx, x + s * w * 0.1, y - h * 0.04, w * 0.1, w * 0.06, s * 0.5); fs(ctx, '#ef5350', lw=max(2, w * 0.02))


def _frame(ctx, x, y, w, h, b):
    """an ornate gold picture frame, outer size w x h, border b"""
    rrect(ctx, x - w / 2, y - h / 2, w, h, b * 0.3); fs(ctx, '#e8b23a', '#7a5a10', max(5, b * 0.12))
    rrect(ctx, x - w / 2 + b * 0.35, y - h / 2 + b * 0.35, w - b * 0.7, h - b * 0.7, b * 0.2); src(ctx, '#ffe082'); ctx.fill()
    for cx in (x - w / 2 + b * 0.5, x + w / 2 - b * 0.5):
        for cy in (y - h / 2 + b * 0.5, y + h / 2 - b * 0.5): ctx.arc(cx, cy, b * 0.32, 0, 6.3); fs(ctx, '#fff3c4', '#7a5a10', max(3, b * 0.06))
    rrect(ctx, x - w / 2 + b, y - h / 2 + b, w - 2 * b, h - 2 * b, 6); fs(ctx, '#5d1f2b', '#7a5a10', max(4, b * 0.08))


def _flat_box(ctx, x, y, w, h, rot, col='#c19a6b'):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -w / 2, -h, w, h, 6); fs(ctx, col, lw=6)
    ctx.rectangle(-w / 2, -h * 0.55, w, h * 0.08); src(ctx, '#8d6e63', 0.6); ctx.fill()
    ctx.restore()


def _bunk(ctx, x, w, top, kids=False, t=0):
    """a big wooden bunk bed standing on the floor, centred at x, reaching up to y=top"""
    H = FLOOR_Y - top
    for px in (x - w / 2, x + w / 2 - 40): rrect(ctx, px, top, 40, H, 8); fs(ctx, '#a1683a', lw=7)
    for yy in (top + H * 0.38, FLOOR_Y - H * 0.2):
        rrect(ctx, x - w / 2 + 20, yy, w - 40, 50, 8); fs(ctx, '#bf7f45', lw=7)
        rrect(ctx, x - w / 2 + 40, yy - 40, w - 80, 44, 14); fs(ctx, '#64b5f6' if yy < FLOOR_Y - H * 0.3 else '#f48fb1', lw=6)
        rrect(ctx, x - w / 2 + 50, yy - 66, 110, 40, 16); fs(ctx, '#ffffff', lw=5)
        if kids:   # a sleeping child in each bunk: head on the pillow, blanket up to the chin
            hx = x - w / 2 + 105; hy = yy - 70
            ctx.arc(hx, hy, 34, 0, 6.3); fs(ctx, '#d9a066' if yy < FLOOR_Y - H * 0.3 else '#8d5524', lw=5)
            ctx.arc(hx, hy - 6, 36, math.pi, 0); src(ctx, '#3e2723' if yy < FLOOR_Y - H * 0.3 else '#ffb300'); ctx.fill()
            for s in (-1, 1): ctx.move_to(hx + s * 12 - 8, hy + 2); ctx.line_to(hx + s * 12 + 8, hy + 2); src(ctx, '#1b1418'); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, hx + 20, yy - 62, w - 200, 50, 18); fs(ctx, '#fff59d' if yy < FLOOR_Y - H * 0.3 else '#b39ddb', lw=5)
            zz = (t * 0.6) % 1
            ctx.arc(hx + 60 + zz * 50, hy - 60 - zz * 60, 8 + zz * 6, 0, 6.3); src(ctx, '#ffffff', 0.8 * (1 - zz)); ctx.fill()
    rrect(ctx, x - w / 2 + 20, top + 10, w - 40, 30, 8); fs(ctx, '#bf7f45', lw=6)   # top guard rail
    lx = x + w / 2 - 120   # ladder
    for s in (0, 60): ctx.move_to(lx + s, top + H * 0.38); ctx.line_to(lx + s + 30, FLOOR_Y); src(ctx, '#8d5524'); ctx.set_line_width(14); ctx.stroke()
    for k in range(5):
        f = (k + 1) / 6.0; yy = top + H * 0.38 + f * H * 0.62
        ctx.move_to(lx + f * 30, yy); ctx.line_to(lx + 60 + f * 30, yy); src(ctx, '#8d5524'); ctx.set_line_width(10); ctx.stroke()


def _door(ctx, x, top, w, col='#8d6e63'):
    rrect(ctx, x - 18, top - 18, w + 36, FLOOR_Y - top + 18, 6); fs(ctx, '#fafafa', lw=6)
    rrect(ctx, x, top, w, FLOOR_Y - top, 4); fs(ctx, col, lw=6)
    for yy in (top + 40, top + (FLOOR_Y - top) * 0.55): rrect(ctx, x + 25, yy, w - 50, (FLOOR_Y - top) * 0.35, 4); fs(ctx, col, '#5d4037', 4)
    ctx.arc(x + w - 30, top + (FLOOR_Y - top) * 0.5, 12, 0, 6.3); fs(ctx, '#ffd54f', lw=4)


def _tool(ctx, x, y, k):
    """a tool silhouette on pegboard: hammer, wrench, saw or screwdriver"""
    c = ['#e53935', '#1e88e5', '#fdd835', '#43a047'][k % 4]
    kind = k % 4
    if kind == 0:   # hammer
        rrect(ctx, x - 8, y - 20, 16, 120, 5); fs(ctx, '#8d6e63', lw=4); rrect(ctx, x - 40, y - 40, 80, 30, 6); fs(ctx, '#78909c', lw=4)
    elif kind == 1:   # wrench
        ctx.move_to(x, y - 40); ctx.line_to(x, y + 90); src(ctx, '#90a4ae'); ctx.set_line_width(18); ctx.stroke(); ctx.arc(x, y - 50, 26, 0, 6.3); fs(ctx, '#90a4ae', lw=4); ctx.arc(x, y - 62, 12, 0, 6.3); src(ctx, '#5d4037'); ctx.fill()
    elif kind == 2:   # saw
        ctx.move_to(x - 30, y - 40); ctx.line_to(x + 40, y - 40); ctx.line_to(x + 40, y + 90); ctx.close_path(); fs(ctx, '#cfd8dc', lw=4); rrect(ctx, x - 50, y - 60, 40, 50, 10); fs(ctx, c, lw=4)
    else:   # screwdriver
        rrect(ctx, x - 14, y - 50, 28, 70, 10); fs(ctx, c, lw=4); ctx.move_to(x, y + 20); ctx.line_to(x, y + 95); src(ctx, '#90a4ae'); ctx.set_line_width(8); ctx.stroke()


def _firework(ctx, x, y, t, ph, col):
    p = (t * 0.7 + ph) % 1.0
    if p < 0.25:
        ctx.arc(x, y + (0.25 - p) * 800, 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill(); return
    r = (p - 0.25) * 260; a = max(0, 1 - (p - 0.25) / 0.75)
    for k in range(14):
        ang = k * math.pi / 7; ctx.arc(x + math.cos(ang) * r, y + math.sin(ang) * r + (p - 0.25) * 40, 7, 0, 6.3); src(ctx, col, a); ctx.fill()
    glow(ctx, x, y, r * 1.2 + 10, (1, 0.9, 0.6), 0.25 * a)


def _cheese(ctx, x, y):
    ellipse(ctx, x, y, 170, 40); fs(ctx, '#a1683a', lw=6)
    ctx.move_to(x - 120, y - 10); ctx.line_to(x - 40, y - 70); ctx.line_to(x - 20, y - 10); ctx.close_path(); fs(ctx, '#ffd54f', lw=5)
    for hx, hy in ((-60, -30), (-40, -48)): ctx.arc(x + hx, y + hy, 6, 0, 6.3); src(ctx, '#f9a825'); ctx.fill()
    ctx.arc(x + 40, y - 30, 34, 0, 6.3); fs(ctx, '#fff8e1', lw=5)
    rrect(ctx, x + 85, y - 50, 60, 40, 6); fs(ctx, '#ff8f00', lw=5)
    for k in range(4): ctx.arc(x - 140 + k * 26, y + 8, 10, 0, 6.3); fs(ctx, '#7b1fa2', lw=3)   # grapes


def _sofa(ctx, x, y, col, plastic=False):
    rrect(ctx, x - 230, y - 260, 460, 150, 40); fs(ctx, col, lw=7)
    rrect(ctx, x - 260, y - 150, 520, 120, 30); fs(ctx, col, lw=7)
    for s in (-1, 1): rrect(ctx, x + s * 240 - 40, y - 210, 80, 180, 30); fs(ctx, col, lw=7)
    if plastic:   # the plastic cover over the good sofa
        rrect(ctx, x - 290, y - 280, 580, 260, 50); src(ctx, '#e3f2fd', 0.35); ctx.fill_preserve(); src(ctx, '#ffffff', 0.8); ctx.set_line_width(5); ctx.stroke()
        for k in range(4): ctx.move_to(x - 200 + k * 120, y - 260); ctx.line_to(x - 230 + k * 120, y - 140); src(ctx, '#ffffff', 0.7); ctx.set_line_width(6); ctx.stroke()


def draw26(ctx, name, t):
    rng = random.Random(name)
    if name in ('saver_den', 'saver_den_big'):   # Uncle Ferris's tidy den: china cabinet of the good plates, a plastic-covered sofa, the gift card framed on the wall
        big = name.endswith('big')
        vgrad(ctx, Y0, FLOOR_Y, '#e6c79c', '#f3e0c0')
        for x in range(-500, 1600, 90): ctx.rectangle(x, Y0, 8, FLOOR_Y - Y0); src(ctx, '#c49a6c', 0.35); ctx.fill()
        ctx.rectangle(X0, 1040, X1 - X0, 24); src(ctx, '#8d6e63'); ctx.fill()   # dado rail
        # china cabinet of the good plates (left)
        rrect(ctx, -480, 420, 330, 830, 12); fs(ctx, '#6d4c41', lw=7)
        for k in range(3):
            rrect(ctx, -455, 450 + k * 200, 280, 170, 6); src(ctx, '#d7ccc8', 0.6); ctx.fill()
            for j in range(3): ctx.arc(-410 + j * 92, 540 + k * 200, 40, 0, 6.3); fs(ctx, '#ffffff', lw=4); ctx.arc(-410 + j * 92, 540 + k * 200, 24, 0, 6.3); src(ctx, '#64b5f6', 0.7); ctx.set_line_width(4); ctx.stroke()
        # shelf of unlit good candles (right)
        ctx.rectangle(1150, 640, 360, 24); fs(ctx, '#8d6e63', lw=5)
        for k in range(5): rrect(ctx, 1170 + k * 68, 520 + (k % 2) * 20, 40, 120 - (k % 2) * 20, 6); fs(ctx, ['#ef9a9a', '#fff59d', '#ce93d8'][k % 3], lw=4)
        window(ctx, 1170, 760, 330, 260, '#90caf9', '#e3f2fd', frame='#fafafa', t=t)
        if big:   # the enormous new gold frame, the little empty card inside
            _frame(ctx, 540, 700, 470, 520, 70); _gift_card(ctx, 540, 700, 140)
            for k in range(3): glow(ctx, 540, 700, 260 + k * 30, (1, 0.85, 0.4), 0.08 + 0.04 * math.sin(t * 3 + k))
        else:
            _frame(ctx, 540, 660, 260, 210, 34); _gift_card(ctx, 540, 660, 150)
        _sofa(ctx, 1180, 1250, '#7cb342', plastic=True)
        floor_boards(ctx, '#a1887f', '#8d6e63')
        ellipse(ctx, 540, 1470, 680, 120); src(ctx, '#c62828', 0.45); ctx.fill()
    elif name == 'mall_court':   # a bright mall atrium: glass roof, shop fronts with coloured awnings, a dancing fountain in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#b3e5fc', '#fffde7')
        for k in range(9): ctx.move_to(-500 + k * 260, Y0); ctx.line_to(-380 + k * 260, 300); src(ctx, '#ffffff', 0.5); ctx.set_line_width(14); ctx.stroke()
        ctx.rectangle(X0, 300, X1 - X0, 30); src(ctx, '#90a4ae'); ctx.fill()
        ctx.rectangle(X0, 330, X1 - X0, 130); src(ctx, '#eceff1'); ctx.fill()   # upper gallery with a railing
        for k in range(40): ctx.move_to(-500 + k * 54, 400); ctx.line_to(-500 + k * 54, 460); src(ctx, '#78909c'); ctx.set_line_width(5); ctx.stroke()
        cols = ['#ef5350', '#ab47bc', '#26a69a', '#ffa726', '#42a5f5', '#66bb6a', '#ec407a']
        for i in range(7):   # shop fronts
            x = -500 + i * 300
            rrect(ctx, x + 10, 500, 280, 560, 6); fs(ctx, '#fafafa', lw=6)
            ctx.rectangle(x + 30, 600, 240, 430); src(ctx, '#e1f5fe'); ctx.fill()
            for k in range(6): ctx.move_to(x + 10 + k * 47, 500); ctx.line_to(x + 34 + k * 47, 590); ctx.line_to(x + 57 + k * 47, 500); src(ctx, cols[i] if k % 2 else '#ffffff'); ctx.fill()
            if i == 1:   # a window of sneakers on stands
                for k in range(3): ellipse(ctx, x + 85 + k * 65, 860, 30, 16); fs(ctx, ['#76ff03', '#ff4081', '#40c4ff'][k], lw=4); ctx.rectangle(x + 78 + k * 65, 875, 14, 150); src(ctx, '#b0bec5'); ctx.fill()
            elif i == 5:   # a window of frames
                for k in range(2): _frame(ctx, x + 100 + k * 100, 780, 80, 100, 16)
            else:
                for k in range(3): rrect(ctx, x + 55 + k * 70, 820 - (k % 2) * 60, 50, 80 + (k % 2) * 60, 8); fs(ctx, cols[(i + k) % 7], lw=4)
        # fountain between the cast
        ellipse(ctx, 540, 1200, 260, 60); fs(ctx, '#b0bec5', lw=7); ellipse(ctx, 540, 1190, 220, 42); src(ctx, '#4fc3f7'); ctx.fill()
        rrect(ctx, 510, 1000, 60, 190, 10); fs(ctx, '#cfd8dc', lw=6)
        beat = abs(math.sin(t * math.pi * 126 / 60))
        hh = 220 + 140 * beat
        for s in (-1, 0, 1):
            ctx.move_to(540, 1000); ctx.curve_to(540 + s * 40, 1000 - hh, 540 + s * 160, 1000 - hh, 540 + s * 200, 1180); src(ctx, '#b3e5fc', 0.9); ctx.set_line_width(12); ctx.stroke()
        for k in range(10): ctx.arc(540 + 180 * math.sin(k * 2.1 + t * 3), 1000 - hh * 0.6 + 120 * math.cos(k * 1.3 + t * 2), 7, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
        for px in (-430, 1480): plant(ctx, px, 1250, 1.3)
        vgrad(ctx, FLOOR_Y, Y1, '#f5f5f5', '#cfd8dc')
        for k in range(12): ctx.move_to(-500 + k * 200, FLOOR_Y); ctx.line_to(-900 + k * 300, Y1); src(ctx, '#b0bec5', 0.6); ctx.set_line_width(4); ctx.stroke()
    elif name in ('pj_flat', 'pj_flat_nye'):   # a cosy shared flat: blanket fort on the couch, cheese board on the coffee table; morning snow, or New Year's Eve fireworks
        nye = name.endswith('nye')
        vgrad(ctx, Y0, FLOOR_Y, '#4a3b6b' if nye else '#ffccbc', '#6a5a8c' if nye else '#ffe0d6')
        ctx.rectangle(-220, 380, 820, 520); fs(ctx, '#fafafa', lw=8)
        if nye:
            vgrad(ctx, 400, 880, '#0d1b3e', '#283593', -200, 580)
            ctx.save(); ctx.rectangle(-200, 400, 780, 480); ctx.clip()
            for k in range(14): ctx.rectangle(-200 + k * 60, 760 - (k * 37) % 120, 50, 200); src(ctx, '#1a237e'); ctx.fill()
            for k, (fx, fy, c) in enumerate(((-60, 560, '#ff4081'), (200, 500, '#ffd740'), (440, 580, '#69f0ae'), (100, 640, '#40c4ff'))): _firework(ctx, fx, fy, t, k * 0.27, c)
            ctx.restore()
            for k in range(12):   # a paper garland across the top
                ctx.move_to(-450 + k * 170, 300); ctx.line_to(-365 + k * 170, 380); ctx.line_to(-280 + k * 170, 300); src(ctx, ['#ffd740', '#ff4081', '#40c4ff'][k % 3]); ctx.fill()
        else:
            vgrad(ctx, 400, 880, '#b3e5fc', '#ffffff', -200, 580)
            ctx.save(); ctx.rectangle(-200, 400, 780, 480); ctx.clip()
            for k in range(50): ctx.arc(-200 + (k * 137) % 780, 400 + ((k * 89 + t * 60) % 480), 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
            ctx.restore()
        ctx.move_to(190, 380); ctx.line_to(190, 900); ctx.move_to(-220, 640); ctx.line_to(600, 640); src(ctx, '#fafafa'); ctx.set_line_width(14); ctx.stroke()
        ctx.arc(1250, 560, 90, 0, 6.3); fs(ctx, '#fff8e1', lw=7)   # a clock with no numbers
        for a, l in ((t * 0.3, 60), (t * 3, 75)): ctx.move_to(1250, 560); ctx.line_to(1250 + l * math.sin(a), 560 - l * math.cos(a)); src(ctx, '#1b1418'); ctx.set_line_width(7); ctx.stroke()
        # couch with a blanket fort
        _sofa(ctx, 1260, 1250, '#5c6bc0')
        ctx.move_to(1000, 1100); ctx.curve_to(1060, 760, 1460, 760, 1520, 1100); ctx.close_path(); fs(ctx, '#ffb74d', lw=7)
        for k in range(5): ctx.arc(1080 + k * 90, 980, 14, 0, 6.3); src(ctx, '#ffffff', 0.7); ctx.fill()
        rrect(ctx, 380, 1120, 320, 30, 8); fs(ctx, '#795548', lw=6)   # coffee table
        for lx in (400, 660): rrect(ctx, lx, 1150, 20, 100, 4); fs(ctx, '#5d4037', lw=4)
        _cheese(ctx, 540, 1105)
        plant(ctx, -400, 1250, 1.1)
        floor_boards(ctx, '#8d6e63', '#795548')
        ellipse(ctx, 540, 1470, 680, 120); src(ctx, '#80cbc4', 0.5); ctx.fill()
        if nye: glow(ctx, 200, 640, 700, (1, 0.6, 0.9), 0.12 + 0.08 * math.sin(t * 6))
    elif name == 'jog_river':   # a snowy riverside path at dawn: lamp posts, bare trees, ducks on the river, a little bridge far off
        vgrad(ctx, Y0, 900, '#ff8a65', '#ffe0b2')
        ctx.arc(1300, 760, 110, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, 1300, 760, 400, (1, 0.85, 0.5), 0.35)
        ctx.move_to(X0, 900); ctx.curve_to(0, 820, 900, 860, X1, 820); ctx.line_to(X1, 960); ctx.line_to(X0, 960); ctx.close_path(); src(ctx, '#eceff1'); ctx.fill()
        ctx.move_to(200, 900); ctx.curve_to(400, 760, 700, 760, 900, 900); src(ctx, '#8d6e63'); ctx.set_line_width(22); ctx.stroke()   # bridge
        for k in range(6): ctx.move_to(260 + k * 110, 840 - 40 * math.sin(k / 5 * math.pi)); ctx.line_to(260 + k * 110, 900); src(ctx, '#6d4c41'); ctx.set_line_width(8); ctx.stroke()
        vgrad(ctx, 950, 1120, '#4fc3f7', '#0288d1')
        for k in range(8): ctx.move_to(-500 + ((k * 290 + t * 40) % 2100), 1000 + (k % 3) * 35); ctx.line_to(-420 + ((k * 290 + t * 40) % 2100), 1000 + (k % 3) * 35); src(ctx, '#ffffff', 0.6); ctx.set_line_width(5); ctx.stroke()
        for k, dx in enumerate((400, 520, 640, 1380)):   # ducks bobbing
            x = dx + 30 * math.sin(t * 0.8 + k); y = 1060 + 6 * math.sin(t * 3 + k)
            ellipse(ctx, x, y, 44, 22); fs(ctx, '#8d6e63' if k % 2 else '#fafafa', lw=4); ctx.arc(x + 34, y - 26, 18, 0, 6.3); fs(ctx, '#2e7d32' if k % 2 else '#fafafa', lw=4)
            ctx.move_to(x + 50, y - 26); ctx.line_to(x + 72, y - 20); ctx.line_to(x + 50, y - 16); src(ctx, '#ff9800'); ctx.fill()
        for tx in (-380, 1450):   # bare trees with snow
            ctx.move_to(tx, 1250); ctx.line_to(tx, 600); src(ctx, '#4e342e'); ctx.set_line_width(30); ctx.stroke()
            for k in range(5): ctx.move_to(tx, 700 + k * 90); ctx.line_to(tx + (-1) ** k * 130, 620 + k * 90); src(ctx, '#4e342e'); ctx.set_line_width(14); ctx.stroke(); ctx.arc(tx + (-1) ** k * 120, 612 + k * 90, 18, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        for lx in (-120, 1200):   # lamp posts
            ctx.rectangle(lx - 8, 700, 16, 550); src(ctx, '#37474f'); ctx.fill(); ctx.arc(lx, 690, 30, 0, 6.3); fs(ctx, '#fff59d', lw=5)
        vgrad(ctx, 1120, Y1, '#fafafa', '#cfd8dc')
        rrect(ctx, X0, 1180, X1 - X0, 200, 0); src(ctx, '#bcaaa4', 0.55); ctx.fill()   # the cleared path
        for k in range(30): ctx.arc(-500 + (k * 173) % 2080, -300 + ((k * 211 + t * 90) % 1500), 6, 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name in ('flatpack_room', 'flatpack_built', 'flatpack_morning'):   # Rudy's living room: the door to the hall at the left; flat boxes everywhere, then the finished giant bunk bed
        night = name == 'flatpack_built'
        vgrad(ctx, Y0, FLOOR_Y, '#37474f' if night else '#b2dfdb', '#546e7a' if night else '#e0f2f1')
        for x in range(-500, 1600, 140): ctx.rectangle(x, Y0, 70, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.05 if night else 0.12); ctx.fill()
        _door(ctx, -400, 700, 230)
        window(ctx, 1170, 420, 340, 380, '#0d1b3e' if night else '#81d4fa', '#283593' if night else '#e1f5fe', frame='#fafafa', night=night, t=t)
        if night: ctx.arc(1400, 520, 40, 0, 6.3); src(ctx, '#fff9c4'); ctx.fill()
        if name == 'flatpack_room':
            for k, (bx, rot) in enumerate(((420, -0.05), (500, 0.04), (590, -0.02), (660, 0.06))):
                _flat_box(ctx, bx, 1250, 110, 520 - k * 40, rot, ['#c19a6b', '#d2a679', '#b58b5a', '#c8a27a'][k])
            for k in range(26): ctx.arc(-120 + (k * 131) % 1500, 1270 + (k * 53) % 120, 7, 0, 6.3); src(ctx, '#9e9e9e'); ctx.fill()   # screws everywhere
            # a half-built wooden something: a wonky frame of planks on the floor at the right
            for a, l in ((-0.6, 300), (0.4, 260), (1.2, 220)):
                ctx.save(); ctx.translate(-60, 1240); ctx.rotate(a); rrect(ctx, -l / 2, -18, l, 36, 6); fs(ctx, '#bf7f45', lw=6); ctx.restore()
            # the two kids sitting on a box, waiting (right)
            rrect(ctx, 1110, 1100, 220, 150, 8); fs(ctx, '#c19a6b', lw=6)
            for k, (kx, skin, hair, top) in enumerate(((1170, '#d9a066', '#3e2723', '#ff7043'), (1270, '#8d5524', '#ffb300', '#7e57c2'))):
                rrect(ctx, kx - 34, 1000, 68, 100, 18); fs(ctx, top, lw=5)
                ctx.arc(kx, 960 + 4 * math.sin(t * 2 + k), 40, 0, 6.3); fs(ctx, skin, lw=5); ctx.arc(kx, 952 + 4 * math.sin(t * 2 + k), 42, math.pi, 0); src(ctx, hair); ctx.fill()
                for s in (-1, 1): ctx.arc(kx + s * 14, 962 + 4 * math.sin(t * 2 + k), 5, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
        else:
            _bunk(ctx, 540, 440, 360, kids=(name == 'flatpack_morning'), t=t)
            if night:
                for k in range(5): _flat_box(ctx, -60 + k * 70, 1250, 140, 60 + k * 10, 0.05 * k, '#a1887f')
                glow(ctx, 540, 800, 500, (1, 0.9, 0.6), 0.12)
            else:
                rrect(ctx, 1250, 880, 260, 170, 10); fs(ctx, '#212121', lw=6); rrect(ctx, 1265, 895, 230, 140, 6); src(ctx, '#4fc3f7'); ctx.fill()   # the TV, right in view
                rrect(ctx, 1240, 1050, 280, 200, 10); fs(ctx, '#6d4c41', lw=6)
        floor_boards(ctx, '#6d4c41' if night else '#bcaaa4', '#5d4037' if night else '#a1887f')
        ellipse(ctx, 540, 1470, 680, 120); src(ctx, '#ffb74d', 0.4); ctx.fill()
    elif name == 'tool_store':   # a hardware store: pegboard walls of tool shapes, pyramids of paint tins, a counter with the giant red toolbox in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#ffe0b2', '#fff3e0')
        for k in range(12): glow(ctx, -470 + k * 190, 60, 110, (1, 1, 0.9), 0.18)
        ctx.rectangle(X0, 420, X1 - X0, 560); src(ctx, '#d7a86e'); ctx.fill()
        for x in range(-490, 1580, 40):
            for y in range(440, 980, 40): ctx.arc(x, y, 4, 0, 6.3); src(ctx, '#8d6e63', 0.6); ctx.fill()
        for k in range(18):
            x = -440 + k * 115
            if 300 < x < 780: continue
            _tool(ctx, x, 560 + (k % 2) * 220, k)
        for px, base in ((-330, 1250), (1320, 1250)):   # paint tins
            for row in range(3):
                for j in range(3 - row):
                    x = px + (j - (2 - row) / 2.0) * 110; y = base - row * 110
                    rrect(ctx, x - 48, y - 100, 96, 100, 10); fs(ctx, ['#e53935', '#1e88e5', '#fdd835', '#43a047', '#ab47bc', '#ff7043'][(row * 3 + j) % 6], lw=5)
        rrect(ctx, 330, 1060, 420, 190, 8); fs(ctx, '#78909c', lw=7)   # the counter
        rrect(ctx, 380, 860, 320, 200, 18); fs(ctx, '#d32f2f', lw=8)   # the giant red toolbox
        rrect(ctx, 480, 820, 120, 50, 20); src(ctx, '#1b1418'); ctx.set_line_width(12); ctx.stroke()
        ctx.rectangle(380, 940, 320, 16); src(ctx, '#b71c1c'); ctx.fill(); rrect(ctx, 520, 930, 40, 36, 6); fs(ctx, '#ffd54f', lw=4)
        glow(ctx, 540, 960, 260, (1, 0.9, 0.6), 0.18 + 0.06 * math.sin(t * 4))
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#90a4ae')
        for k in range(12): ctx.move_to(-500 + k * 200, FLOOR_Y); ctx.line_to(-900 + k * 300, Y1); src(ctx, '#78909c', 0.5); ctx.set_line_width(4); ctx.stroke()


def draw_front26(ctx, name, t):
    pass
