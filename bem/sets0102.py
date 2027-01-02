"""Best Earthly Memes sets added 2 Jan 2027 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering or numbers anywhere. Video casts stand at x 150 / 930 (gap ~360-720);
Shorts at 205 / 875 (set pieces the joke needs sit big at x 450-650). In the 16:9 video only y ~430-1250 shows."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets27 import _crowd, FUN

NEW0102 = ['anniv_flat', 'tasting_room', 'back_kitchen', 'back_kitchen_clean', 'vn_rooms', 'vn_rooms_empty', 'salsa_hall']
FRONT0102 = []


# ---------------------------------------------------------------- the anniversary flat
def _anniv_flat(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#ffe0b2', '#fff3e0')
    for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 6, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.35); ctx.fill()
    window(ctx, 360, 420, 360, 330, '#283593', '#5c6bc0', frame='#fafafa', night=True, t=t)
    for k in range(9):   # city lights in the window
        rrect(ctx, 380 + k * 38, 640 - (k * 37) % 90, 26, 110 + (k * 37) % 90, 3); src(ctx, '#1a237e'); ctx.fill()
        ctx.rectangle(388 + k * 38, 670, 8, 8); src(ctx, '#ffee58', 0.5 + 0.5 * ((int(t * 2) + k) % 2)); ctx.fill()
    ctx.arc(1280, 560, 60, 0, 6.3); fs(ctx, '#ffcc80', lw=5); glow(ctx, 1280, 560, 260, (1, 0.85, 0.5), 0.35)   # lamp
    ctx.rectangle(1272, 620, 16, 420); src(ctx, '#5d4037'); ctx.fill()
    rrect(ctx, -480, 900, 440, 160, 30); fs(ctx, '#26a69a', lw=6); rrect(ctx, -480, 1040, 440, 210, 20); fs(ctx, '#00897b', lw=6)   # sofa
    # low table in the gap with a laundry basket of folded towels
    rrect(ctx, 380, 1130, 320, 30, 8); fs(ctx, '#8d6e63', lw=5)
    for lx in (400, 660): ctx.rectangle(lx, 1160, 20, 90); src(ctx, '#6d4c41'); ctx.fill()
    rrect(ctx, 420, 1010, 240, 120, 18); fs(ctx, '#f5f5f5', lw=5)
    for k in range(5): ctx.rectangle(432 + k * 46, 1020, 30, 100); src(ctx, '#bdbdbd', 0.5); ctx.fill()
    for k, c in enumerate(['#f48fb1', '#81d4fa', '#fff59d']): rrect(ctx, 440 + k * 10, 960 - k * 34, 200 - k * 20, 40, 10); fs(ctx, c, lw=4)
    ctx.save(); ctx.translate(1120, 1250); ctx.rotate(-0.25)   # a broom leaning
    ctx.rectangle(-8, -420, 16, 380); src(ctx, '#a1887f'); ctx.fill(); rrect(ctx, -60, -60, 120, 60, 10); fs(ctx, '#ffca28', lw=5); ctx.restore()
    floor_boards(ctx, '#bcaaa4', '#a1887f')


# ---------------------------------------------------------------- the tasting-menu restaurant
def _candle(ctx, x, y, t, s=1.0):
    rrect(ctx, x - 9 * s, y - 60 * s, 18 * s, 60 * s, 4); fs(ctx, '#fff8e1', lw=3)
    f = 1 + 0.15 * math.sin(t * 9 + x)
    ellipse(ctx, x, y - 74 * s, 8 * s, 15 * s * f); src(ctx, '#ffb300'); ctx.fill()
    glow(ctx, x, y - 74 * s, 70 * s, (1, 0.7, 0.3), 0.35)


def _tasting_room(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#311b2f', '#4a2545')
    for x in range(-500, 1600, 160): ctx.rectangle(x, Y0, 60, FLOOR_Y - Y0); src(ctx, '#000000', 0.12); ctx.fill()   # panels
    # chandelier
    ctx.move_to(540, Y0); ctx.line_to(540, 330); src(ctx, '#ffd54f'); ctx.set_line_width(6); ctx.stroke()
    ellipse(ctx, 540, 360, 190, 40); fs(ctx, '#ffca28', lw=5)
    for k in range(9):
        dx = -160 + k * 40; ctx.move_to(540 + dx, 390); ctx.line_to(540 + dx, 440 + (k % 2) * 30); src(ctx, '#fff9c4'); ctx.set_line_width(4); ctx.stroke()
        ctx.arc(540 + dx, 450 + (k % 2) * 30, 9, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
    glow(ctx, 540, 380, 420, (1, 0.85, 0.5), 0.25)
    # other diners at little candlelit tables at both sides, very small and very quiet
    for tx in (-380, 1290):
        rrect(ctx, tx - 110, 1050, 220, 24, 6); fs(ctx, '#fafafa', lw=4); ctx.rectangle(tx - 10, 1074, 20, 176); src(ctx, '#212121'); ctx.fill()
        _candle(ctx, tx, 1050, t, 0.8)
        _crowd(ctx, [tx - 150, tx + 150], 1250, t * 0.3, 0.9, seed=int(tx) % 7 + 2)
    # the swinging kitchen door at the far right with a round porthole
    rrect(ctx, 1420, 560, 200, 690, 10); fs(ctx, '#8e8e8e', lw=6)
    ctx.arc(1520, 700, 50, 0, 6.3); fs(ctx, '#fff3e0', lw=6)
    # the table in the gap: white cloth, a giant white plate with ONE green pea, two candles
    rrect(ctx, 330, 1060, 420, 40, 8); fs(ctx, '#fafafa', lw=5)
    ctx.move_to(340, 1100); ctx.line_to(740, 1100); ctx.line_to(760, 1250); ctx.line_to(320, 1250); ctx.close_path(); fs(ctx, '#f5f5f5', lw=5)
    ellipse(ctx, 540, 1052, 170, 34); fs(ctx, '#ffffff', lw=5)
    ellipse(ctx, 540, 1052, 110, 20); src(ctx, '#eceff1'); ctx.fill()
    ctx.arc(540, 1036, 24, 0, 6.3); fs(ctx, '#66bb6a', '#1b5e20', lw=4)   # the pea
    ctx.arc(532, 1028, 7, 0, 6.3); src(ctx, '#c8e6c9'); ctx.fill()
    glow(ctx, 540, 1040, 60, (0.6, 1, 0.6), 0.25)
    for cx in (370, 710): _candle(ctx, cx, 1060, t)
    floor_boards(ctx, '#4e342e', '#3e2723')


# ---------------------------------------------------------------- the restaurant's back kitchen
def _plate(ctx, x, y, clean, k=0):
    ellipse(ctx, x, y, 62, 14); fs(ctx, '#ffffff' if clean else '#eeeeee', lw=3)
    if not clean:
        ellipse(ctx, x - 18 + (k * 13) % 30, y - 2, 16, 5); src(ctx, ['#8d6e63', '#e57373', '#ffb74d'][k % 3], 0.9); ctx.fill()


def _kitchen_base(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#eceff1')
    for x in range(-500, 1600, 80):
        for y in range(440, 900, 80): ctx.rectangle(x + 2, y + 2, 76, 76); src(ctx, '#ffffff', 0.55); ctx.fill()
    ctx.rectangle(X0, 330, X1 - X0, 14); src(ctx, '#90a4ae'); ctx.fill()   # pan rail
    for k in range(10):
        px = -430 + k * 210; sw = 10 * math.sin(t * 2 + k)
        ctx.move_to(px, 344); ctx.line_to(px + sw, 420); src(ctx, '#546e7a'); ctx.set_line_width(5); ctx.stroke()
        ctx.arc(px + sw, 470, 48, 0, 6.3); fs(ctx, '#b0bec5', lw=5)
    # steel counters at both sides
    for cx in (-500, 1120):
        ctx.rectangle(cx, 980, 460, 270); fs(ctx, '#b0bec5', lw=6); ctx.rectangle(cx, 960, 460, 30); fs(ctx, '#eceff1', lw=5)
    # a big steel sink in the gap
    rrect(ctx, 360, 1000, 360, 250, 10); fs(ctx, '#90a4ae', lw=6)
    rrect(ctx, 380, 980, 320, 50, 10); fs(ctx, '#cfd8dc', lw=5)
    ctx.move_to(700, 990); ctx.line_to(700, 880); ctx.line_to(640, 880); src(ctx, '#78909c'); ctx.set_line_width(14); ctx.stroke()   # tap


def _back_kitchen(ctx, t):
    _kitchen_base(ctx, t)
    # suds overflowing the sink
    for k in range(14):
        ctx.arc(390 + k * 23, 975 - (k % 3) * 14 + 4 * math.sin(t * 4 + k), 20 + (k % 3) * 5, 0, 6.3); fs(ctx, '#ffffff', '#b3e5fc', lw=3)
    # a mountain of dirty plates: towers on the counters and on the sink, wobbling
    for i, (bx, n) in enumerate([(430, 11), (540, 15), (650, 10), (-380, 14), (-220, 18), (-60, 12), (1180, 16), (1340, 13), (1480, 17)]):
        base = 950 if 300 < bx < 760 else 960
        for j in range(n): _plate(ctx, bx + 3 * math.sin(t * 3 + j * 0.7 + i), base - j * 22, False, j + i)
    for k in range(6):   # steam
        y = 820 - ((t * 60 + k * 70) % 420); ellipse(ctx, 480 + k * 30, y, 40, 26); src(ctx, '#ffffff', 0.25); ctx.fill()
    floor_boards(ctx, '#90a4ae', '#78909c')


def _bucket(ctx, x, y):
    ctx.move_to(x - 50, y - 110); ctx.line_to(x + 50, y - 110); ctx.line_to(x + 40, y); ctx.line_to(x - 40, y); ctx.close_path(); fs(ctx, '#1e88e5', lw=5)


def _back_kitchen_clean(ctx, t):
    _kitchen_base(ctx, t)
    # gleaming white plate towers, sparkling
    for i, (bx, n) in enumerate([(-380, 14), (-220, 18), (-60, 12), (1180, 16), (1340, 13), (1480, 17)]):
        for j in range(n): _plate(ctx, bx, 960 - j * 22, True)
        s = 0.5 + 0.5 * math.sin(t * 5 + i)
        for a in range(4):
            ang = a * math.pi / 2; ctx.move_to(bx + 30, 960 - n * 22 - 30); ctx.line_to(bx + 30 + 26 * s * math.cos(ang), 960 - n * 22 - 30 + 26 * s * math.sin(ang))
            src(ctx, '#fff59d'); ctx.set_line_width(5); ctx.stroke()
    # the sink is covered with a board: on it one giant steaming pot of pasta and two bowls
    rrect(ctx, 350, 960, 380, 40, 8); fs(ctx, '#a1887f', lw=5)
    rrect(ctx, 430, 800, 220, 165, 20); fs(ctx, '#616161', lw=6)
    ellipse(ctx, 540, 805, 112, 24); fs(ctx, '#ffe082', lw=4)
    for k in range(12):
        ctx.move_to(450 + k * 16, 800); ctx.curve_to(460 + k * 16, 770, 480 + k * 16, 830, 490 + k * 16, 790); src(ctx, '#ffca28'); ctx.set_line_width(6); ctx.stroke()
    for k in range(3): ctx.arc(490 + k * 50, 795, 9, 0, 6.3); src(ctx, '#e53935'); ctx.fill()   # meatballs
    for k in range(5):
        y = 760 - ((t * 60 + k * 50) % 300); ellipse(ctx, 480 + k * 30, y, 30, 20); src(ctx, '#ffffff', 0.3); ctx.fill()
    for bx in (380, 700): ellipse(ctx, bx, 950, 42, 14); fs(ctx, '#ffffff', lw=4); ellipse(ctx, bx, 944, 30, 8); src(ctx, '#ffca28'); ctx.fill()
    # upturned buckets to sit on, and the kitchen staff cheering at both sides
    for bx in (300, 780): _bucket(ctx, bx, 1250)
    _crowd(ctx, [-420, -300, -180], 1250, t, 1.0, seed=5, cheer=True)
    _crowd(ctx, [1260, 1380, 1500], 1250, t, 1.0, seed=9, cheer=True)
    floor_boards(ctx, '#90a4ae', '#78909c')


# ---------------------------------------------------------------- two rooms side by side (the voice notes)
def _vn_rooms(ctx, t, dad_home=True):
    # left: Dad's room (green, armchair, lamp, a window onto a very neat hedge)
    vgrad(ctx, Y0, FLOOR_Y, '#c5e1a5', '#f1f8e9', x0=X0, x1=540)
    # right: her room (lavender, desk, laptop, a window with a snowy tree)
    vgrad(ctx, Y0, FLOOR_Y, '#d1c4e9', '#ede7f6', x0=540, x1=X1)
    window(ctx, 40, 380, 300, 280, '#81d4fa', '#e1f5fe', frame='#fafafa', t=t)
    rrect(ctx, 40, 540, 300, 120, 30); src(ctx, '#2e7d32'); ctx.fill()   # the hedge, trimmed perfectly flat
    ctx.rectangle(40, 538, 300, 6); src(ctx, '#66bb6a'); ctx.fill()
    window(ctx, 1200, 420, 300, 300, '#90caf9', '#e3f2fd', frame='#fafafa', t=t)
    # armchair at the left (Dad's)
    rrect(ctx, 90, 880, 300, 200, 40); fs(ctx, '#8d6e63', lw=6); rrect(ctx, 60, 1000, 360, 250, 30); fs(ctx, '#795548', lw=6)
    if not dad_home:   # his reading glasses left on the empty chair
        ellipse(ctx, 210, 1010, 26, 18); ellipse(ctx, 270, 1010, 26, 18); src(ctx, '#1b1418'); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(-60, 860, 50, 0, 6.3); fs(ctx, '#fff59d', lw=5); ctx.rectangle(-68, 910, 16, 340); src(ctx, '#5d4037'); ctx.fill()
    glow(ctx, -60, 860, 200, (1, 0.95, 0.6), 0.3)
    # her desk at the right with a laptop
    ctx.rectangle(1000, 1040, 420, 30); fs(ctx, '#a1887f', lw=5)
    for lx in (1020, 1380): ctx.rectangle(lx, 1070, 20, 180); src(ctx, '#6d4c41'); ctx.fill()
    rrect(ctx, 1110, 930, 200, 110, 8); fs(ctx, '#455a64', lw=5); rrect(ctx, 1122, 942, 176, 86, 4); src(ctx, '#80deea', 0.8); ctx.fill()
    # the wall between the two rooms in the gap: thick, with an open doorway; a sound wave shape hops across on the beat
    ctx.rectangle(440, Y0, 200, FLOOR_Y - Y0); fs(ctx, '#e0d6cc', lw=6)
    ctx.rectangle(470, 640, 140, 610); src(ctx, '#6d4c41'); ctx.fill()
    rrect(ctx, 470, 640, 140, 30, 4); fs(ctx, '#bcaaa4', lw=5)
    ctx.move_to(470, 670); ctx.line_to(470, 1250); ctx.move_to(610, 670); ctx.line_to(610, 1250); src(ctx, '#bcaaa4'); ctx.set_line_width(12); ctx.stroke()
    if dad_home:
        ph = (t * 0.8) % 1.0   # little wave bars travel from his side to hers, over the doorway
        for k in range(7):
            x = 330 + ph * 420 + k * 22 - 66; h = 20 + 40 * abs(math.sin(t * 8 + k))
            rrect(ctx, x, 560 - h / 2, 12, h, 6); src(ctx, '#7e57c2', 0.85); ctx.fill()
    floor_boards(ctx, '#d7ccc8', '#bcaaa4')


# ---------------------------------------------------------------- the community-hall salsa night
def _salsa_hall(ctx, t):
    vgrad(ctx, Y0, FLOOR_Y, '#4a148c', '#880e4f')
    for k in range(18):   # string lights
        ctx.arc(-470 + k * 118, 360 + 40 * math.sin(k * 0.8), 14, 0, 6.3); src(ctx, FUN[k % 6], 0.55 + 0.45 * ((int(t * 4) + k) % 2)); ctx.fill()
    # a small stage with a tiny band behind the gap
    rrect(ctx, 250, 760, 580, 150, 10); fs(ctx, '#6d4c41', lw=6)
    for k, c in enumerate(['#ffb74d', '#4fc3f7', '#aed581']):
        bx = 340 + k * 200; bob = 6 * math.sin(t * 7 + k)
        rrect(ctx, bx - 28, 640 + bob, 56, 120, 18); fs(ctx, c, lw=4); ctx.arc(bx, 615 + bob, 26, 0, 6.3); fs(ctx, '#e0ac69', lw=4)
    ctx.arc(340, 700, 30, 0, 6.3); fs(ctx, '#ffca28', lw=4)   # a drum
    rrect(ctx, 530, 690, 20, 70, 4); fs(ctx, '#ffd54f', lw=3)   # maracas
    ctx.arc(540, 680, 18, 0, 6.3); fs(ctx, '#ef5350', lw=3)
    ctx.move_to(720, 660); ctx.line_to(790, 700); src(ctx, '#ffd54f'); ctx.set_line_width(10); ctx.stroke()   # a trumpet
    glow(ctx, 540, 700, 380, (1, 0.6, 0.9), 0.25)
    # dancing couples at both sides
    _crowd(ctx, [-440, -330, -200, -90], 1250, t * 2.2, 1.0, seed=11, cheer=True)
    _crowd(ctx, [1170, 1290, 1420, 1540], 1250, t * 2.2, 1.0, seed=13, cheer=True)
    floor_boards(ctx, '#ffb74d', '#ff8a65')
    for k in range(8):   # spotlight spots sweeping the floor
        ellipse(ctx, 540 + 500 * math.sin(t * 1.3 + k), 1400 + (k % 3) * 120, 120, 30); src(ctx, '#ffffff', 0.12); ctx.fill()


def draw0102(ctx, name, t):
    if name == 'anniv_flat': return _anniv_flat(ctx, t)
    if name == 'tasting_room': return _tasting_room(ctx, t)
    if name == 'back_kitchen': return _back_kitchen(ctx, t)
    if name == 'back_kitchen_clean': return _back_kitchen_clean(ctx, t)
    if name == 'vn_rooms': return _vn_rooms(ctx, t, True)
    if name == 'vn_rooms_empty': return _vn_rooms(ctx, t, False)
    if name == 'salsa_hall': return _salsa_hall(ctx, t)
    raise ValueError(name)


def draw_front0102(ctx, name, t):
    pass
