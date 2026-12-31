"""Best Earthly Memes sets added 31 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering or numbers anywhere. Video casts stand at x 150 / 930 (gap ~360-720);
Shorts at 205 / 875 (set pieces the joke needs sit big at x 450-650). In the 16:9 video only y ~430-1250 shows."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets27 import _crowd, FUN
from sets28 import _bigfirework
from sets26 import _firework

NEW31 = ['sib_flat', 'sib_flat_nobike', 'sib_flat_uni', 'swap_market', 'swap_market_dance', 'nye_den_fw', 'stair_hall', 'jan_gym', 'gym_lot', 'gym_lot_class',
         'nye_den', 'nye_den_alone', 'nye_balcony', 'nye_den_party']
FRONT31 = []


def _snow(ctx, t, n=30, a=0.85, x0=-500, w=2080, y0=-300, h=1550):
    for k in range(n): ctx.arc(x0 + (k * 173) % w, y0 + ((k * 211 + t * 90) % h), 7, 0, 6.3); src(ctx, '#ffffff', a); ctx.fill()


def _bike(ctx, x, y, s=1.0, col='#00acc1'):
    """a big side-on city bike leaning on its stand, wheels on the floor at y, basket at the front"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for wx in (-150, 150):
        ctx.arc(wx, -110, 110, 0, 6.3); src(ctx, '#263238'); ctx.set_line_width(18); ctx.stroke()
        ctx.arc(wx, -110, 92, 0, 6.3); src(ctx, '#b0bec5'); ctx.set_line_width(4); ctx.stroke()
        for k in range(8):
            a = k * math.pi / 4; ctx.move_to(wx, -110); ctx.line_to(wx + 90 * math.cos(a), -110 + 90 * math.sin(a)); src(ctx, '#cfd8dc'); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(wx, -110, 12, 0, 6.3); src(ctx, '#455a64'); ctx.fill()
    # frame
    for a, b in (((-150, -110), (-20, -110)), ((-20, -110), (-60, -280)), ((-60, -280), (110, -260)), ((110, -260), (-20, -110)),
                 ((-150, -110), (-60, -280)), ((110, -260), (150, -110))):
        ctx.move_to(*a); ctx.line_to(*b); src(ctx, col); ctx.set_line_width(16); ctx.stroke()
    ctx.move_to(-60, -280); ctx.line_to(-75, -330); src(ctx, '#455a64'); ctx.set_line_width(12); ctx.stroke()
    ellipse(ctx, -80, -340, 50, 16); fs(ctx, '#5d4037', lw=4)   # saddle
    ctx.move_to(110, -260); ctx.line_to(120, -340); src(ctx, '#455a64'); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(90, -345); ctx.line_to(160, -345); src(ctx, '#212121'); ctx.set_line_width(12); ctx.stroke()
    rrect(ctx, 150, -330, 90, 70, 8); fs(ctx, '#d7a86e', lw=5)   # basket
    for k in range(3): ctx.move_to(165 + k * 25, -330); ctx.line_to(165 + k * 25, -260); src(ctx, '#a1887f'); ctx.set_line_width(3); ctx.stroke()
    ctx.arc(-20, -110, 22, 0, 6.3); fs(ctx, '#90a4ae', lw=4)
    ctx.restore()


def _bookshelf(ctx, x, y, w, h):
    rrect(ctx, x, y, w, h, 6); fs(ctx, '#6d4c41', lw=6)
    rows = int(h // 150)
    for j in range(rows):
        sy = y + 20 + j * 150
        ctx.rectangle(x + 8, sy + 120, w - 16, 10); src(ctx, '#4e342e'); ctx.fill()
        bx = x + 16; k = 0
        while bx < x + w - 40:
            bw = 22 + (k * 7) % 18; bh = 80 + (k * 13) % 36
            ctx.rectangle(bx, sy + 120 - bh, bw, bh); src(ctx, FUN[(k + j) % 6]); ctx.fill(); bx += bw + 4; k += 1


def _unicycle(ctx, x, y, s=1.0):
    """a tall shiny unicycle leaning on the wall: one wheel on the floor at y, a long post, a red saddle"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.12)
    ctx.arc(0, -120, 120, 0, 6.3); src(ctx, '#263238'); ctx.set_line_width(20); ctx.stroke()
    ctx.arc(0, -120, 100, 0, 6.3); src(ctx, '#b0bec5'); ctx.set_line_width(4); ctx.stroke()
    for k in range(10):
        a = k * math.pi / 5; ctx.move_to(0, -120); ctx.line_to(100 * math.cos(a), -120 + 100 * math.sin(a)); src(ctx, '#cfd8dc'); ctx.set_line_width(3); ctx.stroke()
    for sd in (-1, 1): ctx.move_to(sd * 18, -120); ctx.line_to(sd * 10, -470); src(ctx, '#e8b23a'); ctx.set_line_width(14); ctx.stroke()
    for sd in (-1, 1): rrect(ctx, sd * 50 - 20, -128 + sd * 40, 40, 14, 5); fs(ctx, '#455a64', lw=3)
    ellipse(ctx, 0, -490, 80, 30); fs(ctx, '#e53935', lw=6)
    ctx.restore()


def _sib_room(ctx, t, bike=True, uni=False):
    vgrad(ctx, Y0, FLOOR_Y, '#b3e5fc', '#e1f5fe')
    for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 6, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.35); ctx.fill()
    window(ctx, 380, 300, 320, 360, '#90a4ae', '#eceff1', frame='#fafafa', t=t, clouds=False)
    ctx.save(); ctx.rectangle(380, 300, 320, 360); ctx.clip(); _snow(ctx, t, 14, 0.9, 380, 320, 300, 360); ctx.restore()
    _bookshelf(ctx, -460, 560, 360, 690)
    _bookshelf(ctx, 1180, 560, 360, 690)
    # a little round wall clock with no numbers, and a rug
    ctx.arc(860, 420, 46, 0, 6.3); fs(ctx, '#fff8e1', lw=6)
    ctx.move_to(860, 420); ctx.line_to(860, 390); ctx.move_to(860, 420); ctx.line_to(885, 432); src(ctx, '#263238'); ctx.set_line_width(5); ctx.stroke()
    plant(ctx, -40, 1250, 0.8)
    floor_boards(ctx, '#d7ccc8', '#bcaaa4')
    ellipse(ctx, 540, 1300, 520, 50); src(ctx, '#ef9a9a', 0.85); ctx.fill()
    if uni:
        _unicycle(ctx, 540, 1250, 0.95)
    elif bike:
        _bike(ctx, 540, 1250, 0.68)
    else:   # where the bike stood: a little side table with a teapot
        rrect(ctx, 430, 1060, 220, 22, 6); fs(ctx, '#8d6e63', lw=5)
        for lx in (445, 620): ctx.rectangle(lx, 1082, 14, 168); src(ctx, '#5d4037'); ctx.fill()
        ellipse(ctx, 540, 1010, 60, 48); fs(ctx, '#fafafa', lw=5); ctx.move_to(595, 1000); ctx.line_to(640, 975); src(ctx, '#fafafa'); ctx.set_line_width(12); ctx.stroke()
        for k in range(2): ph = (t * 0.8 + k / 2) % 1; ctx.arc(530 + k * 25, 940 - ph * 70, 10 + ph * 8, 0, 6.3); src(ctx, '#ffffff', 0.7 * (1 - ph)); ctx.fill()


def _lamp(ctx, x, y, col):
    ctx.move_to(x, y); ctx.line_to(x, y - 130); src(ctx, '#5d4037'); ctx.set_line_width(8); ctx.stroke()
    ctx.move_to(x - 50, y - 130); ctx.line_to(x + 50, y - 130); ctx.line_to(x + 30, y - 200); ctx.line_to(x - 30, y - 200); ctx.close_path(); fs(ctx, col, lw=4)


def _swap_table(ctx, x, y, w, seed):
    """a trestle table of swap-meet odds and ends (lamps, records, teapots, boxes), cloth in front"""
    rng = random.Random(seed)
    rrect(ctx, x, y, w, 24, 4); fs(ctx, '#a1887f', lw=5)
    ctx.rectangle(x, y + 24, w, 150); src(ctx, ['#ef5350', '#42a5f5', '#66bb6a', '#ffca28'][seed % 4], 0.9); ctx.fill()
    for k in range(int(w // 90) + 1): ctx.move_to(x + k * 90, y + 24); ctx.line_to(x + k * 90, y + 174); src(ctx, '#ffffff', 0.3); ctx.set_line_width(10); ctx.stroke()
    px = x + 30
    while px < x + w - 50:
        kind = rng.randint(0, 3); c = FUN[rng.randint(0, 5)]
        if kind == 0: _lamp(ctx, px + 20, y, c); px += 110
        elif kind == 1:
            ctx.arc(px + 40, y - 42, 42, 0, 6.3); src(ctx, '#212121'); ctx.fill(); ctx.arc(px + 40, y - 42, 12, 0, 6.3); src(ctx, c); ctx.fill(); px += 100
        elif kind == 2:
            ellipse(ctx, px + 40, y - 36, 40, 34); fs(ctx, c, lw=4); ctx.move_to(px + 78, y - 40); ctx.line_to(px + 105, y - 62); src(ctx, c); ctx.set_line_width(9); ctx.stroke(); px += 120
        else: rrect(ctx, px, y - 70, 70, 70, 6); fs(ctx, c, lw=4); px += 95


def _treadmill(ctx, x, y, s, t, k, runner=True):
    """a treadmill side-on with a jogging background figure on it"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -150, -50, 300, 50, 16); fs(ctx, '#37474f', lw=5)
    for j in range(6): ctx.rectangle(-140 + ((j * 50 + t * 120) % 280), -44, 6, 38); src(ctx, '#546e7a'); ctx.fill()
    ctx.move_to(120, -50); ctx.line_to(140, -260); src(ctx, '#78909c'); ctx.set_line_width(14); ctx.stroke()
    rrect(ctx, 100, -300, 90, 50, 8); fs(ctx, '#263238', lw=4); rrect(ctx, 110, -292, 70, 34, 4); src(ctx, '#4dd0e1', 0.8); ctx.fill()
    if runner:
        rng = random.Random(k)
        top = rng.choice(['#e57373', '#64b5f6', '#81c784', '#ffb74d', '#ba68c8', '#4db6ac', '#f06292'])
        skin = rng.choice(['#ffdbac', '#f1c27d', '#c68642', '#8d5524', '#e0ac69']); hair = rng.choice(['#3e2723', '#1a1a1a', '#ffb300', '#6d4c41'])
        b = 10 * abs(math.sin(t * 7 + k))
        for sd in (-1, 1):
            ctx.move_to(0, -200 - b); ctx.line_to(sd * 40 * math.sin(t * 7 + k), -50); src(ctx, '#37474f'); ctx.set_line_width(22); ctx.stroke()
        rrect(ctx, -34, -350 - b, 68, 160, 24); fs(ctx, top, lw=4)
        ctx.arc(0, -385 - b, 34, 0, 6.3); fs(ctx, skin, lw=4); ctx.arc(0, -392 - b, 36, math.pi, 0); src(ctx, hair); ctx.fill()
    ctx.restore()


def _jumper(ctx, x, y, s, t, k):
    """a small background person skipping a jump rope"""
    rng = random.Random(k * 7 + 1)
    top = rng.choice(['#e57373', '#64b5f6', '#81c784', '#ffb74d', '#ba68c8', '#4db6ac', '#f06292'])
    skin = rng.choice(['#ffdbac', '#f1c27d', '#c68642', '#8d5524', '#e0ac69']); hair = rng.choice(['#3e2723', '#1a1a1a', '#ffb300', '#6d4c41', '#bdbdbd'])
    ph = t * 5 + k * 0.7; hop = 26 * abs(math.sin(ph)) * s
    ctx.save(); ctx.translate(x, y - hop); ctx.scale(s, s)
    ry = 40 + 260 * (0.5 + 0.5 * math.cos(ph * 2))   # the rope's lowest point swings over the head and under the feet
    ctx.move_to(-60, -120); ctx.curve_to(-70, -120 + ry * 1.3 - 200, 70, -120 + ry * 1.3 - 200, 60, -120); src(ctx, '#ffeb3b'); ctx.set_line_width(6); ctx.stroke()
    for sd in (-1, 1):
        ctx.move_to(sd * 16, -60); ctx.line_to(sd * 20, 0); src(ctx, '#37474f'); ctx.set_line_width(20); ctx.stroke()
        ctx.move_to(sd * 30, -180); ctx.line_to(sd * 60, -120); src(ctx, top); ctx.set_line_width(16); ctx.stroke()
    rrect(ctx, -34, -210, 68, 150, 24); fs(ctx, top, lw=4)
    ctx.arc(0, -245, 34, 0, 6.3); fs(ctx, skin, lw=4); ctx.arc(0, -252, 36, math.pi, 0); src(ctx, hair); ctx.fill()
    ctx.restore()


def _gym_facade(ctx, t, busy=True):
    """the fancy gym across the lot: a long glass front full of silhouettes, a queue at the door"""
    rrect(ctx, -480, 380, 2040, 560, 10); fs(ctx, '#37474f', lw=6)
    ctx.rectangle(-480, 380, 2040, 50); src(ctx, '#e8b23a'); ctx.fill()
    for k in range(6):
        wx = -440 + k * 340
        ctx.rectangle(wx, 470, 300, 330); src(ctx, '#fff59d', 0.85); ctx.fill()
        if busy:
            for j in range(4):
                b = 8 * abs(math.sin(t * 6 + j + k))
                ctx.arc(wx + 40 + j * 72, 640 - b, 22, 0, 6.3); src(ctx, '#455a64'); ctx.fill()
                rrect(ctx, wx + 22 + j * 72, 664 - b, 36, 110, 12); src(ctx, '#455a64'); ctx.fill()
    rrect(ctx, 470, 760, 140, 180, 6); fs(ctx, '#80deea', lw=5)   # the doors


def _parked_car(ctx, x, y, col, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -160, -120, 320, 90, 30); fs(ctx, col, lw=6)
    rrect(ctx, -100, -180, 200, 80, 26); fs(ctx, col, lw=6); rrect(ctx, -84, -168, 168, 56, 14); src(ctx, '#b3e5fc'); ctx.fill()
    rrect(ctx, -110, -186, 220, 22, 10); src(ctx, '#ffffff'); ctx.fill()   # snow on the roof
    for wx in (-100, 100): ctx.arc(wx, -30, 34, 0, 6.3); fs(ctx, '#263238', lw=4)
    ctx.restore()


def _lot(ctx, t, full=False):
    vgrad(ctx, Y0, FLOOR_Y, '#90caf9', '#e3f2fd')
    _gym_facade(ctx, t)
    _crowd(ctx, list(range(640, 1000, 60)), 940, t, 0.85, seed=41)   # the queue at the door
    for lx in (-250, 1330):   # lamp posts
        ctx.rectangle(lx - 8, 520, 16, 730); src(ctx, '#546e7a'); ctx.fill(); ellipse(ctx, lx + 30, 520, 50, 16); fs(ctx, '#78909c', lw=4)
    ctx.rectangle(X0, 940, X1 - X0, FLOOR_Y - 940 + 40); src(ctx, '#cfd8dc'); ctx.fill()
    for k in range(-2, 8): ctx.rectangle(-500 + k * 260, 1000, 12, 200); src(ctx, '#ffffff', 0.9); ctx.fill()   # parking lines
    _parked_car(ctx, -330, 1120, '#e53935', 0.9)
    _parked_car(ctx, 1420, 1120, '#1e88e5', 0.9)
    if full:   # the lot packed with people skipping in rows
        for row, (yy, sc, n) in enumerate(((1040, 0.62, 13), (1150, 0.72, 11))):
            for k in range(n):
                _jumper(ctx, -420 + k * (1900 / (n - 1)) + 40 * row, yy, sc, t, k + row * 20)
    ctx.rectangle(X0, FLOOR_Y, X1 - X0, Y1 - FLOOR_Y); src(ctx, '#b0bec5'); ctx.fill()
    _snow(ctx, t, 26)


def _tv_ball(ctx, x, y, w, h, t, drop=0.0, cheer=False):
    """a wide TV on a low cabinet showing a lit city tower with a glowing ball (no numbers); drop 0..1 lowers the ball"""
    rrect(ctx, x - 30, y + h + 10, w + 60, 150, 10); fs(ctx, '#5d4037', lw=6)
    rrect(ctx, x - 16, y - 16, w + 32, h + 32, 14); src(ctx, '#212121'); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    vgrad(ctx, y, y + h, '#1a237e', '#4a148c', x, x + w)
    for k in range(9):
        bh = 60 + (k * 37) % 90; ctx.rectangle(x + k * w / 9, y + h - bh, w / 9 - 6, bh); src(ctx, '#283593'); ctx.fill()
        for j in range(3): ctx.rectangle(x + k * w / 9 + 8, y + h - bh + 12 + j * 22, 10, 10); src(ctx, '#ffee58', 0.8); ctx.fill()
    cx = x + w / 2; ctx.rectangle(cx - 16, y + 60, 32, h - 60); src(ctx, '#90a4ae'); ctx.fill()
    by = y + 70 + drop * (h - 150)
    glow(ctx, cx, by, 120, (1, 0.9, 0.6), 0.45)
    ctx.arc(cx, by, 42, 0, 6.3); src(ctx, '#e1f5fe'); ctx.fill()
    for k in range(8): ctx.arc(cx + 26 * math.cos(k + t * 2), by + 26 * math.sin(k + t * 2), 8, 0, 6.3); src(ctx, FUN[k % 6]); ctx.fill()
    if cheer:
        for k in range(10): _firework(ctx, x + 40 + (k * 97) % (w - 80), y + 60 + (k * 53) % 80, t, k * 0.13, FUN[k % 6])
    ctx.restore()


def _den(ctx, t, mode):
    vgrad(ctx, Y0, FLOOR_Y, '#4a148c', '#7b1fa2')
    for x in range(-500, 1600, 160): ctx.rectangle(x, Y0, 70, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.04); ctx.fill()
    # the balcony door at the far right: glass, fireworks beyond
    rrect(ctx, 1150, 380, 360, 870, 8); fs(ctx, '#311b92', lw=8)
    ctx.save(); rrect(ctx, 1170, 400, 320, 850, 6); ctx.clip(); vgrad(ctx, 400, 1250, '#0d1b3d', '#283593', 1170, 1490)
    if mode != 'guests':
        for k in range(3): _firework(ctx, 1240 + k * 100, 560 + (k % 2) * 140, t, k * 0.3, FUN[k * 2 % 6])
        if mode == 'fw':   # the moment they start: two big bright bursts filling the door
            for k in range(2): _bigfirework(ctx, 1280 + k * 120, 620 + k * 200, t, k * 0.45, FUN[(k * 3 + 1) % 6])
    else:
        for k in range(8): ctx.arc(1190 + (k * 53) % 290, 440 + (k * 97) % 500, 4, 0, 6.3); src(ctx, '#ffffff', 0.7); ctx.fill()
    ctx.restore()
    # a mantel clock with no numbers above the TV, hands at midnight
    ctx.arc(540, 330, 54, 0, 6.3); fs(ctx, '#ffe082', lw=6)
    mm = -math.pi / 2 if mode == 'party' else -math.pi / 2 - 0.5   # minute hand: at twelve once it's midnight, five to before
    ctx.move_to(540, 330); ctx.line_to(540 + 44 * math.cos(mm), 330 + 44 * math.sin(mm)); ctx.move_to(540, 330); ctx.line_to(540 + 30 * math.cos(-math.pi / 2 - 0.05), 330 + 30 * math.sin(-math.pi / 2 - 0.05)); src(ctx, '#263238'); ctx.set_line_width(6); ctx.stroke()
    # paper garland
    for k in range(14):
        gx = -480 + k * 150; ctx.move_to(gx, 400); ctx.line_to(gx + 75, 470); ctx.line_to(gx + 150, 400); ctx.close_path(); src(ctx, FUN[k % 6]); ctx.fill()
    _tv_ball(ctx, 360, 640, 360, 250, t, drop=1.0 if mode == 'party' else 0.25, cheer=(mode == 'party'))
    if mode == 'guests':   # guests on two sofas, waiting for midnight
        for sx, sd in ((-80, 1), (760, -1)):
            rrect(ctx, sx, 960, 400, 140, 40); fs(ctx, '#ff7043', lw=6)
        _crowd(ctx, [-40, 50, 140, 230], 1010, t, 0.8, seed=71)
        _crowd(ctx, [850, 940, 1030, 1120], 1010, t, 0.8, seed=72)
        for sx in (-80, 760): rrect(ctx, sx - 20, 1040, 440, 110, 34); fs(ctx, '#f4511e', lw=6)
    elif mode == 'fw':   # fireworks outside: the sofas empty, every guest crowding out through the balcony door
        for sx in (-80, 760):
            rrect(ctx, sx, 960, 400, 140, 40); fs(ctx, '#ff7043', lw=6)
            rrect(ctx, sx - 20, 1040, 440, 110, 34); fs(ctx, '#f4511e', lw=6)
        _crowd(ctx, [620, 700, 1000, 1080, 1160, 1240, 1320, 1400], 1130, t, 0.85, seed=74, cheer=True)
    elif mode == 'alone':   # the guests have gone to the balcony: empty sofas, a dropped party hat
        for sx in (-80, 760):
            rrect(ctx, sx, 960, 400, 140, 40); fs(ctx, '#ff7043', lw=6)
            rrect(ctx, sx - 20, 1040, 440, 110, 34); fs(ctx, '#f4511e', lw=6)
        ctx.move_to(140, 1040); ctx.line_to(180, 960); ctx.line_to(220, 1040); ctx.close_path(); fs(ctx, '#ffd54f', lw=4)
    floor_boards(ctx, '#8d6e63', '#6d4c41')
    if mode == 'party':   # everybody back inside, cheering, confetti falling
        _crowd(ctx, [-420, -320, -220, -120, -20, 300, 390, 690, 780, 1100, 1200, 1300, 1400, 1500], 1250, t, 0.9, seed=73, cheer=True)
        for k in range(70):
            ctx.rectangle(-500 + (k * 167) % 2080, -300 + ((k * 211 + t * 170) % 1550), 14, 22); src(ctx, FUN[k % 6]); ctx.fill()


def draw31(ctx, name, t):
    if name in ('sib_flat', 'sib_flat_nobike', 'sib_flat_uni'):   # a cosy blue flat: bookshelves, snowy window, the bike leaning in the gap (uni = a unicycle instead)
        _sib_room(ctx, t, bike=(name == 'sib_flat'), uni=(name == 'sib_flat_uni'))
        return
    if name in ('swap_market', 'swap_market_dance'):   # a community-hall swap meet: trestle tables of odds and ends, bunting, a crowd swaying behind
        vgrad(ctx, Y0, FLOOR_Y, '#ffe0b2', '#fff3e0')
        for x in range(-500, 1600, 300): rrect(ctx, x + 40, 300, 220, 300, 110); src(ctx, '#ffffff', 0.5); ctx.fill()
        for k in range(16):
            bx = -480 + k * 135; ctx.move_to(bx, 280); ctx.line_to(bx + 67, 360); ctx.line_to(bx + 135, 280); ctx.close_path(); src(ctx, FUN[k % 6]); ctx.fill()
        _crowd(ctx, list(range(-440, 1580, 110)), 900, t, 0.85, seed=31, cheer=(name == 'swap_market_dance'))
        if name == 'swap_market_dance':   # everybody out from behind the stalls, dancing in the aisle
            _crowd(ctx, [300, 420, 660, 780], 1180, t, 1.0, seed=33, cheer=True)
        _swap_table(ctx, -470, 900, 560, 1); _swap_table(ctx, 1000, 900, 560, 2)
        # a clothes rail in the gap behind with coats and jackets
        ctx.move_to(360, 640); ctx.line_to(720, 640); src(ctx, '#78909c'); ctx.set_line_width(12); ctx.stroke()
        for lx in (370, 710): ctx.move_to(lx, 640); ctx.line_to(lx, 1060); src(ctx, '#78909c'); ctx.set_line_width(12); ctx.stroke()
        for k in range(6):
            cx = 400 + k * 56; ctx.move_to(cx - 30, 660); ctx.line_to(cx + 30, 660); ctx.line_to(cx + 36, 900); ctx.line_to(cx - 36, 900); ctx.close_path(); fs(ctx, FUN[(k + 3) % 6], lw=4)
        floor_boards(ctx, '#d7ccc8', '#bcaaa4')
        return
    if name == 'stair_hall':   # an apartment hallway on New Year's Eve: two front doors, a window full of fireworks in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#5d4037', '#8d6e63')
        for x in range(-500, 1600, 90): ctx.rectangle(x, 300, 40, 950); src(ctx, '#ffffff', 0.05); ctx.fill()
        ctx.save(); rrect(ctx, 380, 440, 320, 480, 10); ctx.clip(); vgrad(ctx, 440, 920, '#0d1b3d', '#311b92', 380, 700)
        for k in range(3): _bigfirework(ctx, 460 + k * 90, 560 + (k % 2) * 120, t, k * 0.33, FUN[(k * 2 + 1) % 6])
        ctx.restore()
        rrect(ctx, 366, 426, 348, 508, 10); src(ctx, '#d7ccc8'); ctx.set_line_width(16); ctx.stroke()
        ctx.rectangle(533, 440, 14, 480); src(ctx, '#d7ccc8'); ctx.fill()
        for dx, col in ((-300, '#c62828'), (1150, '#1565c0')):   # the two front doors, aside of the cast
            rrect(ctx, dx, 520, 300, 730, 8); fs(ctx, col, lw=8)
            for j in range(2): rrect(ctx, dx + 40, 570 + j * 330, 220, 260, 8); src(ctx, '#000000', 0.15); ctx.fill()
            ctx.arc(dx + 250, 900, 14, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        for k in range(10): ctx.arc(-450 + k * 220, 400, 16, 0, 6.3); src(ctx, '#fff59d', 0.6 + 0.4 * ((int(t * 3) + k) % 2)); ctx.fill()
        floor_boards(ctx, '#a1887f', '#795548')
        ellipse(ctx, 540, 1310, 600, 46); src(ctx, '#b71c1c', 0.6); ctx.fill()
        return
    if name == 'jan_gym':   # the fancy gym on January the first: every treadmill taken, queues behind each one
        vgrad(ctx, Y0, FLOOR_Y, '#eceff1', '#ffffff')
        ctx.rectangle(X0, 420, X1 - X0, 40); src(ctx, '#e8b23a'); ctx.fill()
        rrect(ctx, -480, 470, 2040, 330, 8); src(ctx, '#b3e5fc', 0.6); ctx.fill()   # the mirror wall
        for k in range(12): ctx.move_to(-470 + k * 180, 480); ctx.line_to(-380 + k * 180, 790); src(ctx, '#ffffff', 0.6); ctx.set_line_width(8); ctx.stroke()
        for k in range(7): _treadmill(ctx, -420 + k * 330, 960, 0.75, t, k)
        _crowd(ctx, [-260, -200, 60, 120, 400, 460, 700, 760, 1060, 1120, 1380, 1440], 1020, t, 0.7, seed=61)   # the queues
        for k in range(4): _treadmill(ctx, -300 + k * 560 + (0 if k < 2 else 140), 1200, 0.95, t, k + 20)
        floor_boards(ctx, '#90a4ae', '#78909c')
        return
    if name in ('gym_lot', 'gym_lot_class'):   # the snowy parking lot outside the gym; class = the lot full of people skipping
        _lot(ctx, t, full=(name == 'gym_lot_class'))
        return
    if name in ('nye_den', 'nye_den_fw', 'nye_den_alone', 'nye_den_party'):   # a purple den on New Year's Eve, a TV in the gap showing the ball
        _den(ctx, t, {'nye_den': 'guests', 'nye_den_fw': 'fw', 'nye_den_alone': 'alone', 'nye_den_party': 'party'}[name])
        return
    if name == 'nye_balcony':   # a city balcony at midnight: big fireworks, the guests cheering at the railing
        vgrad(ctx, Y0, FLOOR_Y, '#0d1b3d', '#311b92')
        for k in range(14):
            bh = 260 + (k * 71) % 300; bx = -500 + k * 150
            ctx.rectangle(bx, 1000 - bh, 130, bh); src(ctx, '#1a237e'); ctx.fill()
            for j in range(int(bh // 60)): ctx.rectangle(bx + 20 + (j % 2) * 60, 1000 - bh + 20 + j * 55, 26, 22); src(ctx, '#ffee58', 0.7); ctx.fill()
        for k, (fx, fy) in enumerate(((300, 300), (780, 220), (540, 480), (-100, 380), (1200, 340))):
            _bigfirework(ctx, fx, fy, t, k * 0.21, FUN[k % 6])
        _crowd(ctx, [-420, -320, -220, -120, -20, 420, 530, 640, 750, 860, 970, 1080, 1190, 1300, 1410], 1140, t, 1.15, seed=81, cheer=True)
        ctx.rectangle(X0, 1000, X1 - X0, 16); src(ctx, '#cfd8dc'); ctx.fill()   # the railing
        for k in range(30): ctx.rectangle(-500 + k * 70, 1000, 10, 250); src(ctx, '#cfd8dc'); ctx.fill()
        ctx.rectangle(X0, 1080, X1 - X0, 14); src(ctx, '#b0bec5'); ctx.fill()
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, Y1 - FLOOR_Y); src(ctx, '#455a64'); ctx.fill()
        return


def draw_front31(ctx, name, t):
    pass
