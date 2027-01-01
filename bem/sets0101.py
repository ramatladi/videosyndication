"""Best Earthly Memes sets added 1 Jan 2027 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering or numbers anywhere. Video casts stand at x 150 / 930 (gap ~360-720);
Shorts at 205 / 875 (set pieces the joke needs sit big at x 450-650). In the 16:9 video only y ~430-1250 shows."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets27 import _crowd, FUN

NEW0101 = ['orange_kitchen', 'orange_kitchen_pile', 'orange_kitchen_peeled', 'orange_market',
           'gear_store', 'plunge_beach', 'plunge_water', 'warm_tent',
           'curb_street', 'curb_street_empty', 'gwen_den']
FRONT0101 = ['plunge_water']


def _snow(ctx, t, n=30, a=0.85, x0=-500, w=2080, y0=-300, h=1550):
    for k in range(n): ctx.arc(x0 + (k * 173) % w, y0 + ((k * 211 + t * 90) % h), 7, 0, 6.3); src(ctx, '#ffffff', a); ctx.fill()


# ---------------------------------------------------------------- oranges
def _orange(ctx, x, y, r=34, peeled=False):
    if peeled:   # a peeled orange: pale segments
        ctx.arc(x, y, r, 0, 6.3); fs(ctx, '#ffcc80', lw=3)
        for k in range(6):
            a = k * math.pi / 3; ctx.move_to(x, y); ctx.line_to(x + r * math.cos(a), y + r * math.sin(a)); src(ctx, '#fb8c00', 0.6); ctx.set_line_width(3); ctx.stroke()
        return
    ctx.arc(x, y, r, 0, 6.3); fs(ctx, '#fb8c00', lw=3)
    ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.25, 0, 6.3); src(ctx, '#ffcc80', 0.7); ctx.fill()
    ellipse(ctx, x + 4, y - r - 4, r * 0.35, r * 0.15, -0.5); src(ctx, '#43a047'); ctx.fill()


def _pyramid(ctx, cx, base_y, rows, r=30):
    for j in range(rows):
        n = rows - j
        for i in range(n): _orange(ctx, cx - (n - 1) * r + i * 2 * r, base_y - r - j * r * 1.7, r)


def _crate(ctx, x, y, w=200, h=110, full=True):
    if full:
        for i in range(int(w // 56)): _orange(ctx, x + 30 + i * 52, y - 6, 28)
    rrect(ctx, x, y, w, h, 6); fs(ctx, '#c49a6c', lw=5)
    for k in range(3): ctx.rectangle(x + 8, y + 14 + k * 32, w - 16, 10); src(ctx, '#8d6e63', 0.7); ctx.fill()


def _peel(ctx, x, y, a, s=1.4):
    """a curl of orange peel: a fat bright crescent, pale inside"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s)
    ctx.move_to(-34, 0); ctx.curve_to(-20, -40, 20, -40, 34, 0); ctx.curve_to(18, -18, -18, -18, -34, 0); ctx.close_path()
    src(ctx, '#ff9800'); ctx.fill_preserve(); src(ctx, '#e65100'); ctx.set_line_width(2); ctx.stroke()
    ctx.move_to(-22, -8); ctx.curve_to(-10, -22, 10, -22, 22, -8); src(ctx, '#ffe0b2'); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def _kitchen(ctx, t, mode):
    vgrad(ctx, Y0, FLOOR_Y, '#b2ebf2', '#e0f7fa')
    for x in range(-500, 1600, 90): ctx.rectangle(x, 860, 44, 44); src(ctx, '#ffffff', 0.5); ctx.fill()   # tiles
    window(ctx, 380, 330, 320, 300, '#81d4fa', '#e1f5fe', frame='#fafafa', t=t)
    # cupboards and counter at the left and right
    for cx in (-480, 1130):
        for k in range(2): rrect(ctx, cx + k * 180, 380, 160, 300, 8); fs(ctx, '#4db6ac', lw=5)
        rrect(ctx, cx, 940, 340, 40, 6); fs(ctx, '#eceff1', lw=5)
        rrect(ctx, cx + 10, 980, 320, 270, 6); fs(ctx, '#26a69a', lw=5)
    ctx.move_to(-300, 940); ctx.line_to(-300, 860); src(ctx, '#90a4ae'); ctx.set_line_width(10); ctx.stroke()   # a tap
    # the breakfast table in the gap
    rrect(ctx, 390, 1060, 300, 26, 8); fs(ctx, '#ffffff', lw=5)
    for lx in (405, 660): ctx.rectangle(lx, 1086, 16, 164); src(ctx, '#b0bec5'); ctx.fill()
    floor_boards(ctx, '#ffe0b2', '#ffcc80')
    if mode == 'one':
        ellipse(ctx, 540, 1052, 80, 14); fs(ctx, '#ffffff', lw=4)
        _orange(ctx, 540, 1008, 44)
    elif mode == 'pile':
        _pyramid(ctx, 540, 1060, 6, 30)
        for cx in (-440, -260, 1130, 1300): _crate(ctx, cx, 830, 150, 100)
        for row in range(2):   # oranges heaped along the floor, all the way across
            for k in range(24): _orange(ctx, -180 + k * 62 + row * 31, 1285 + row * 40 - (k % 3) * 8, 30)
        for cx in (-480, -300, 1130, 1310): _pyramid(ctx, cx + 80, 380, 3, 22)   # on top of the cupboards
        _pyramid(ctx, 540, 330, 3, 24)   # even on the window sill
    elif mode == 'peeled':
        ellipse(ctx, 540, 1040, 130, 26); fs(ctx, '#ffffff', lw=5)   # the big bowl of peeled oranges
        ctx.move_to(410, 1040); ctx.curve_to(430, 1110, 650, 1110, 670, 1040); fs(ctx, '#ffffff', lw=5)
        for j in range(3):
            for i in range(5 - j): _orange(ctx, 460 + j * 20 + i * 40, 1020 - j * 30, 24, peeled=True)
        for k in range(14):   # a heap of peel on the floor
            _peel(ctx, -400 + k * 140 + (k % 3) * 20, 1275 + (k % 2) * 20, k * 0.7)
        for k in range(26):   # peel flying in the air
            u = (t * 0.25 + k * 0.071) % 1
            _peel(ctx, -460 + (k * 211) % 2020 + 30 * math.sin(t * 2 + k), -200 + u * 1500, t * 3 + k, 1.2)


def _market(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#ffe082', '#fff8e1')
    for k in range(8):   # striped awning
        ctx.move_to(-500 + k * 270, 360); ctx.line_to(-230 + k * 270, 360); ctx.line_to(-250 + k * 270, 480); ctx.line_to(-480 + k * 270, 480); ctx.close_path()
        src(ctx, '#e53935' if k % 2 else '#fafafa'); ctx.fill()
    ctx.rectangle(X0, 300, X1 - X0, 60); src(ctx, '#2e7d32'); ctx.fill()
    _crowd(ctx, [-420, -300, 1220, 1340, 1460], 900, t, 0.9, seed=107)
    # tiered stall of crates, the biggest orange tower in the gap
    for j in range(3):
        for k in range(9): _crate(ctx, -480 + k * 240, 1150 - j * 120 - 110, 220, 110)
    rrect(ctx, 400, 760, 280, 30, 6); fs(ctx, '#8d6e63', lw=5)
    _pyramid(ctx, 540, 760, 6, 24)
    ctx.rectangle(X0, FLOOR_Y, X1 - X0, Y1 - FLOOR_Y); src(ctx, '#bcaaa4'); ctx.fill()
    for k in range(16): ctx.rectangle(-500 + k * 140, FLOOR_Y, 4, Y1 - FLOOR_Y); src(ctx, '#000000', 0.08); ctx.fill()


# ---------------------------------------------------------------- polar plunge
def _mannequin_wetsuit(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -70, -20, 140, 20, 6); fs(ctx, '#90a4ae', lw=4)
    ctx.rectangle(-8, -140, 16, 120); src(ctx, '#90a4ae'); ctx.fill()
    for sd in (-1, 1): rrect(ctx, sd * 38 - 22, -330, 44, 200, 18); fs(ctx, '#212121', lw=4)
    rrect(ctx, -70, -560, 140, 250, 40); fs(ctx, '#212121', lw=5)
    ctx.rectangle(-70, -480, 140, 24); src(ctx, '#fdd835'); ctx.fill()
    for sd in (-1, 1): rrect(ctx, sd * 80 - 20, -550, 40, 200, 18); fs(ctx, '#212121', lw=4)
    ctx.arc(0, -600, 44, 0, 6.3); fs(ctx, '#cfd8dc', lw=4)
    ctx.arc(0, -612, 46, math.pi, 0); src(ctx, '#212121'); ctx.fill()
    ctx.restore()


def _sock_wall(ctx, x, y, cols, rows):
    for j in range(rows):
        for i in range(cols):
            c = FUN[(i + j * 2) % 6]; sx = x + i * 80; sy = y + j * 120
            ctx.move_to(sx, sy); ctx.line_to(sx, sy + 70); ctx.curve_to(sx, sy + 100, sx + 50, sy + 100, sx + 50, sy + 80); ctx.line_to(sx + 24, sy + 60); ctx.line_to(sx + 24, sy)
            ctx.close_path(); fs(ctx, c, lw=3)
            ctx.rectangle(sx, sy, 24, 12); src(ctx, '#ffffff', 0.8); ctx.fill()


def _coat_rack(ctx, x, y, n):
    ctx.rectangle(x, y, n * 70 + 20, 10); src(ctx, '#78909c'); ctx.fill()
    for k in range(n):
        rrect(ctx, x + 10 + k * 70, y + 10, 62, 230, 20); fs(ctx, ['#e53935', '#1e88e5', '#43a047', '#fb8c00', '#8e24aa'][k % 5], lw=4)


def _store(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#eceff1')
    ctx.rectangle(X0, 380, X1 - X0, 30); src(ctx, '#1565c0'); ctx.fill()
    _coat_rack(ctx, -480, 480, 5)
    _sock_wall(ctx, -470, 800, 5, 3)
    _coat_rack(ctx, 1170, 480, 5)
    _sock_wall(ctx, 1180, 800, 5, 3)
    rrect(ctx, 400, 1150, 280, 100, 10); fs(ctx, '#90a4ae', lw=5)   # plinth in the gap
    _mannequin_wetsuit(ctx, 540, 1150, 1.0)
    glow(ctx, 540, 800, 260, (1, 1, 0.8), 0.25)
    floor_boards(ctx, '#b0bec5', '#90a4ae')


def _swimmer(ctx, x, y, t, k, s=1.0, cheer=False):
    """a background plunger in a bright swimsuit and bobble hat"""
    rng = random.Random(k * 13 + 5)
    top = rng.choice(['#e53935', '#1e88e5', '#43a047', '#fb8c00', '#8e24aa', '#00acc1', '#f06292'])
    skin = rng.choice(['#ffdbac', '#f1c27d', '#c68642', '#8d5524', '#e0ac69']); hat = rng.choice(FUN)
    b = 6 * math.sin(t * 5 + k) * s
    ctx.save(); ctx.translate(x, y + b); ctx.scale(s, s)
    for sd in (-1, 1): ctx.move_to(sd * 14, -60); ctx.line_to(sd * 18, 0); src(ctx, skin); ctx.set_line_width(20); ctx.stroke()
    rrect(ctx, -34, -190, 68, 140, 24); fs(ctx, skin, lw=4)
    rrect(ctx, -34, -150, 68, 90, 18); fs(ctx, top, lw=4)
    for sd in (-1, 1):
        ctx.move_to(sd * 30, -170)
        ctx.line_to(sd * 60, -260 - 20 * math.sin(t * 6 + k) if cheer else -110); src(ctx, skin); ctx.set_line_width(16); ctx.stroke()
    ctx.arc(0, -225, 34, 0, 6.3); fs(ctx, skin, lw=4)
    ctx.arc(0, -236, 36, math.pi, 0); src(ctx, hat); ctx.fill(); ctx.arc(0, -276, 12, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
    ctx.restore()


def _lake_sky(ctx, t):
    vgrad(ctx, Y0, 760, '#b3e5fc', '#e1f5fe')
    ctx.arc(1200, 200, 70, 0, 6.3); src(ctx, '#fff9c4'); ctx.fill()
    for k in range(6):   # pines on the far shore
        x = -460 + k * 380
        for q in range(3):
            w = 110 - q * 30; ty = 760 - q * 80
            ctx.move_to(x - w, ty); ctx.line_to(x, ty - 140); ctx.line_to(x + w, ty); ctx.close_path(); src(ctx, '#2e7d32'); ctx.fill()
    vgrad(ctx, 760, 1080, '#4fc3f7', '#0288d1')
    for k in range(9):   # ice chunks drifting
        x = -450 + ((k * 250 + t * 20) % 2050); y = 800 + (k * 53) % 240
        ctx.move_to(x, y); ctx.line_to(x + 70, y - 10); ctx.line_to(x + 90, y + 14); ctx.line_to(x + 10, y + 20); ctx.close_path(); fs(ctx, '#ffffff', lw=3)


def _beach(ctx, t):
    _lake_sky(ctx, t)
    ctx.rectangle(X0, 1060, X1 - X0, FLOOR_Y - 1060); src(ctx, '#eceff1'); ctx.fill()   # snowy sand
    _swimmers = [(-440, 1120), (-330, 1110), (-220, 1125), (-110, 1110), (360, 1100), (440, 1115), (520, 1100), (600, 1115), (680, 1100),
                 (1180, 1110), (1290, 1125), (1400, 1110), (1510, 1120)]
    for k, (x, y) in enumerate(_swimmers): _swimmer(ctx, x, y, t, k, 0.75)
    for k, x in enumerate(range(-470, 1580, 95)): _swimmer(ctx, x + 40, 1060, t, k + 40, 0.5)   # the crowd further back
    ctx.rectangle(X0, FLOOR_Y, X1 - X0, Y1 - FLOOR_Y); src(ctx, '#e0e0e0'); ctx.fill()
    _snow(ctx, t, 20, 0.8)


def _water(ctx, t):
    _lake_sky(ctx, t)
    ctx.rectangle(X0, 1080, X1 - X0, Y1 - 1080); src(ctx, '#0288d1'); ctx.fill()
    # the shore far behind: a cheering crowd along the beach
    ctx.rectangle(X0, 740, X1 - X0, 40); src(ctx, '#eceff1'); ctx.fill()
    for k, x in enumerate(range(-470, 1580, 75)): _swimmer(ctx, x, 770, t, k + 80, 0.42, cheer=True)


def _water_front(ctx, t):
    """the lake in front of the cast: waist-deep water with ripples and little ice chunks"""
    y = 1000
    ctx.move_to(X0, y)
    for k in range(43):
        x = X0 + k * 50; ctx.line_to(x, y + 12 * math.sin(t * 2.5 + k * 0.6))
    ctx.line_to(X1, Y1); ctx.line_to(X0, Y1); ctx.close_path(); src(ctx, '#039be5', 0.93); ctx.fill()
    for k in range(10):
        x = -450 + ((k * 230 + t * 30) % 2050); yy = 1040 + (k * 37) % 180
        ellipse(ctx, x, yy, 60, 8); src(ctx, '#e1f5fe', 0.6); ctx.fill()
    for k in range(5):
        x = -400 + ((k * 420 + t * 15) % 2050); yy = 1010 + (k * 29) % 60
        ctx.move_to(x, yy); ctx.line_to(x + 60, yy - 8); ctx.line_to(x + 80, yy + 12); ctx.line_to(x + 8, yy + 16); ctx.close_path(); fs(ctx, '#ffffff', lw=3)


def _tent(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#ffcc80', '#fff3e0')
    for k in range(12):   # striped canvas
        ctx.move_to(540, Y0); ctx.line_to(-500 + k * 190, 1250); ctx.line_to(-405 + k * 190, 1250); ctx.close_path(); src(ctx, '#e53935' if k % 2 else '#fff3e0', 0.8); ctx.fill()
    ctx.rectangle(528, Y0, 24, 1550); src(ctx, '#6d4c41'); ctx.fill()   # tent pole
    for k in range(7): ctx.arc(-420 + k * 330, 420 + 30 * math.sin(k), 14, 0, 6.3); src(ctx, '#fff59d', 0.7 + 0.3 * math.sin(t * 4 + k)); ctx.fill()
    for hx in (-250, 1330):   # two glowing patio heaters
        ctx.rectangle(hx - 10, 560, 20, 690); src(ctx, '#78909c'); ctx.fill()
        ellipse(ctx, hx, 560, 90, 24); fs(ctx, '#90a4ae', lw=4)
        glow(ctx, hx, 620, 220, (1, 0.5, 0.1), 0.5)
    _crowd(ctx, list(range(-440, 1560, 85)), 1010, t, 0.7, seed=137, cheer=True)   # the whole tent, further back
    _crowd(ctx, [-300, -200, -100, 1180, 1280, 1380], 1180, t, 1.0, seed=131, cheer=True)
    # towels draped over the crowd: stripes across their shoulders
    for k, x in enumerate((-300, -200, -100, 1180, 1280, 1380)):
        rrect(ctx, x - 44, 1040, 88, 40, 12); src(ctx, FUN[k % 6], 0.9); ctx.fill()
    floor_boards(ctx, '#a1887f', '#8d6e63')


# ---------------------------------------------------------------- the tree at the curb
def _house(ctx, x, w, wall, roof, lights=False, t=0):
    rrect(ctx, x, 560, w, 560, 6); fs(ctx, wall, lw=6)
    ctx.move_to(x - 40, 570); ctx.line_to(x + w / 2, 330); ctx.line_to(x + w + 40, 570); ctx.close_path(); fs(ctx, roof, lw=6)
    ctx.move_to(x - 30, 560); ctx.line_to(x + w / 2, 340); ctx.line_to(x + w + 30, 560); src(ctx, '#ffffff'); ctx.set_line_width(14); ctx.stroke()
    rrect(ctx, x + w / 2 - 70, 880, 140, 240, 6); fs(ctx, '#5d4037', lw=5)
    for wx in (x + 40, x + w - 190):
        rrect(ctx, wx, 650, 150, 150, 6); fs(ctx, '#fff59d' if lights else '#b3e5fc', lw=5)
    if lights:
        ctx.arc(x + w / 2, 870, 44, 0, 6.3); src(ctx, '#2e7d32'); ctx.set_line_width(18); ctx.stroke()   # a wreath
        for k in range(14):
            lx = x - 30 + k * (w + 60) / 13; ly = 560 - (min(lx - x + 30, x + w + 30 - lx)) * 0.62
            ctx.arc(lx, ly + 10, 11, 0, 6.3); src(ctx, FUN[k % 6], 0.6 + 0.4 * ((int(t * 3) + k) % 2)); ctx.fill()


def _lying_tree(ctx, x, y, s=1.0):
    """a bare undecorated tree lying on its side at the curb, trunk to the right"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, 160, -50, 90, 36, 6); fs(ctx, '#6d4c41', lw=4)
    for q in range(4):
        w = (120 - q * 22); tx = 160 - q * 90
        ctx.move_to(tx, -32 - w); ctx.line_to(tx - 130, -32); ctx.line_to(tx, -32 + w * 0.2); ctx.close_path(); fs(ctx, '#2e7d32', lw=5)
    for k in range(8): ctx.arc(-200 + k * 50, -20 + (k % 2) * 6, 6, 0, 6.3); src(ctx, '#1b5e20'); ctx.fill()   # a few dropped needles
    ctx.restore()


def _curb_tree(ctx, x, y, s):
    """a bare, undecorated tree put out on the curb, leaning over at an angle, a few needles dropped"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.32)
    for q in range(4):
        w = (240 - q * 48) * s; ty = -40 * s - q * 160 * s
        ctx.move_to(-w, ty); ctx.line_to(0, ty - 240 * s); ctx.line_to(w, ty); ctx.close_path(); fs(ctx, '#2e7d32', lw=6)
    rrect(ctx, -30 * s, -50 * s, 60 * s, 50 * s, 6); fs(ctx, '#6d4c41', lw=5)
    ctx.restore()
    for k in range(9): ctx.arc(x - 200 + k * 50, y + 8 + (k % 2) * 6, 6, 0, 6.3); src(ctx, '#1b5e20'); ctx.fill()


def _street(ctx, t, tree=True):
    vgrad(ctx, Y0, 1120, '#90caf9', '#e3f2fd')
    _house(ctx, -470, 560, '#cfd8dc', '#546e7a')   # his house: plain, tidy, nothing left up
    _house(ctx, 1000, 560, '#ffccbc', '#c62828', lights=True, t=t)   # hers: still lit
    ctx.rectangle(X0, 1120, X1 - X0, FLOOR_Y - 1120); src(ctx, '#fafafa'); ctx.fill()   # snowy lawns
    ctx.rectangle(X0, 1205, X1 - X0, 45); src(ctx, '#b0bec5'); ctx.fill()   # the curb
    if tree: _curb_tree(ctx, 545, 1228, 0.6)
    ctx.rectangle(X0, FLOOR_Y, X1 - X0, Y1 - FLOOR_Y); src(ctx, '#e0e0e0'); ctx.fill()   # the snowy sidewalk
    for k in range(18): ctx.rectangle(-500 + k * 130, FLOOR_Y, 5, Y1 - FLOOR_Y); src(ctx, '#000000', 0.08); ctx.fill()
    _snow(ctx, t, 22, 0.8)


def _tree2(ctx, x, y, s, t, lean=0.0, seed=0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(lean)
    for q in range(4):
        w = (240 - q * 48) * s; ty = -40 * s - q * 160 * s
        ctx.move_to(-w, ty); ctx.line_to(0, ty - 240 * s); ctx.line_to(w, ty); ctx.close_path(); fs(ctx, '#2e7d32', lw=6)
    rrect(ctx, -30 * s, -50 * s, 60 * s, 50 * s, 6); fs(ctx, '#6d4c41', lw=5)
    for k in range(16):
        bx = ((k * 53 + seed * 31) % 300 - 150) * s * (0.4 + (k % 4) * 0.2); by = -90 * s - (k * 47) % 540 * s
        ctx.arc(bx, by, 15 * s, 0, 6.3); src(ctx, FUN[k % 6], 0.6 + 0.4 * abs(math.sin(t * 3 + k))); ctx.fill()
    sy = -40 * s - 3 * 160 * s - 240 * s
    for k in range(10):
        r = 44 * s if k % 2 == 0 else 20 * s; a = k * math.pi / 5 - math.pi / 2; (ctx.line_to if k else ctx.move_to)(r * math.cos(a), sy + r * math.sin(a))
    ctx.close_path(); fs(ctx, '#ffd54f', lw=4)
    ctx.restore()


def _gwen_den(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#f8bbd0', '#fce4ec')
    for x in range(-500, 1600, 100): ctx.rectangle(x, Y0, 8, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.3); ctx.fill()
    window(ctx, -420, 380, 300, 320, '#90caf9', '#e3f2fd', frame='#fafafa', t=t)
    ctx.save(); ctx.rectangle(-420, 380, 300, 320); ctx.clip(); _snow(ctx, t, 10, 0.9, -420, 300, 380, 320); ctx.restore()
    for k in range(16):   # string of lights along the ceiling
        ctx.arc(-460 + k * 130, 330 + 30 * math.sin(k * 0.9), 12, 0, 6.3); src(ctx, FUN[k % 6], 0.6 + 0.4 * ((int(t * 3) + k) % 2)); ctx.fill()
    # her own tree, and next to it the adopted curb tree (a bit lopsided, now fully decorated), side by side in the gap
    _tree2(ctx, 420, 1250, 0.78, t, 0.0, 1)
    _tree2(ctx, 680, 1250, 0.72, t, 0.06, 7)
    for k in range(5): rrect(ctx, 340 + k * 85, 1190, 70, 60, 6); fs(ctx, FUN[(k + 2) % 6], lw=4)   # presents
    rrect(ctx, 1150, 900, 420, 160, 30); fs(ctx, '#7e57c2', lw=6); rrect(ctx, 1150, 1040, 420, 210, 20); fs(ctx, '#673ab7', lw=6)   # sofa
    floor_boards(ctx, '#d7ccc8', '#bcaaa4')
    ellipse(ctx, 540, 1300, 560, 44); src(ctx, '#ffffff', 0.5); ctx.fill()


def draw0101(ctx, name, t):
    if name == 'orange_kitchen': return _kitchen(ctx, t, 'one')
    if name == 'orange_kitchen_pile': return _kitchen(ctx, t, 'pile')
    if name == 'orange_kitchen_peeled': return _kitchen(ctx, t, 'peeled')
    if name == 'orange_market': return _market(ctx, t)
    if name == 'gear_store': return _store(ctx, t)
    if name == 'plunge_beach': return _beach(ctx, t)
    if name == 'plunge_water': return _water(ctx, t)
    if name == 'warm_tent': return _tent(ctx, t)
    if name == 'curb_street': return _street(ctx, t, True)
    if name == 'curb_street_empty': return _street(ctx, t, False)
    if name == 'gwen_den': return _gwen_den(ctx, t)
    raise ValueError(name)


def draw_front0101(ctx, name, t):
    if name == 'plunge_water': _water_front(ctx, t)
