"""Extra Best Earthly Memes sets (13 Dec 2026), drawn in the same world as engine/scenes.py
(1080 wide, floor at FLOOR_Y, drawn over x -500..1580). No lettering anywhere: signs are shapes and icons only."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import cairo
from cast import hexc, src, ellipse, fs, rrect, shade, bakery_icon
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW = ['food_truck', 'laundromat', 'rooftop_night', 'gym', 'backyard', 'arcade',
       'snow_driveways', 'diner', 'ice_night', 'dog_park',   # these four added 14 Dec 2026
       'attic', 'post_office', 'dining_room', 'appliance_store', 'bus_stop',   # added 15 Dec 2026
       'break_room', 'quiet_flat', 'bowling', 'trattoria', 'noodle_bar', 'loft', 'loft_empty', 'rented_bed', 'stoop',   # added 16 Dec 2026
       'wash_drive', 'wash_drive_rain', 'wash_drive_clean', 'wash_street', 'branch', 'treehouse', 'flat_kitchen', 'flat_kitchen_full', 'mega_aisle', 'mega_store',
       'boat_lawn', 'boat_evening', 'dance_studio', 'dance_queue',   # added 17 Dec 2026
       'new_year_flat', 'lights_day', 'lights_night', 'lights_dark',   # added 18 Dec 2026
       'boutique', 'thrift_shop', 'xmas_lounge', 'wrap_den', 'fireplace_room', 'ski_lodge', 'ski_slope',   # added 19 Dec 2026
       'sled_hill', 'tree_lot', 'snow_ditch', 'cafe', 'plaza_night', 'xmas_office', 'beach_resort',   # added 21 Dec 2026
       'bakery', 'bakery_boxes', 'hotel_lobby', 'hotel_kitchen', 'hotel_kitchen_boxes', 'xmas_kitchen', 'kitchen_1985', 'car_lot', 'grandma_drive',   # added 22 Dec 2026
       'gift_shop', 'swap_room', 'dad_den', 'dad_den_dark', 'tiny_flat', 'pizza_shop', 'karaoke_room', 'cab_curb', 'notebook_flat',   # added 23 Dec 2026
       'airport_hall', 'airport_gate', 'rain_road', 'farm_night', 'card_den', 'dish_sink', 'fryer_garage', 'fryer_garage_open', 'fryer_garage_empty', 'smoke_kitchen', 'fryer_kitchen']   # added 24 Dec 2026
from sets25 import NEW25, FRONT25, draw25, draw_front25   # added 25 Dec 2026
NEW += NEW25
from sets26 import NEW26, FRONT26, draw26, draw_front26   # added 26 Dec 2026
NEW += NEW26
from sets27 import NEW27, FRONT27, draw27, draw_front27   # added 27 Dec 2026
NEW += NEW27
from sets28 import NEW28, FRONT28, draw28, draw_front28   # added 28 Dec 2026
NEW += NEW28
from sets29 import NEW29, FRONT29, draw29, draw_front29   # added 29 Dec 2026
NEW += NEW29
from sets30 import NEW30, FRONT30, draw30, draw_front30   # added 30 Dec 2026
NEW += NEW30
from sets31 import NEW31, FRONT31, draw31, draw_front31   # added 31 Dec 2026
NEW += NEW31
from sets0101 import NEW0101, FRONT0101, draw0101, draw_front0101   # added 1 Jan 2027
NEW += NEW0101
from sets0102 import NEW0102, FRONT0102, draw0102, draw_front0102   # added 2 Jan 2027
NEW += NEW0102
FRONT = ['wash_drive_rain', 'wash_street', 'boat_evening'] + FRONT25 + FRONT0101   # sets with something in front of the cast (draw_front below)


def _car(ctx, x, y, s, col, t, suds=True, mud=False):
    """a small side-on family car, wheels resting at y, with soap suds (or mud) on it"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-190, -190); ctx.curve_to(-150, -330, -110, -340, -40, -340); ctx.line_to(70, -340); ctx.curve_to(140, -340, 170, -290, 215, -190); ctx.close_path(); fs(ctx, shade(col, 1.1), lw=8)
    for x0, x1, x2, x3 in ((-150, -112, 0, 0), (25, 25, 108, 165)):
        ctx.move_to(x0, -200); ctx.line_to(x1 if x0 < 0 else x0, -305); ctx.line_to(x2, -305); ctx.line_to(x3, -200); ctx.close_path(); fs(ctx, '#b3e5fc', lw=6)
    rrect(ctx, -320, -205, 640, 160, 60); fs(ctx, col, lw=8)
    ctx.move_to(12, -195); ctx.line_to(12, -60); src(ctx, shade(col, 0.7)); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, 34, -165, 46, 14, 7); src(ctx, shade(col, 0.6)); ctx.fill()
    ellipse(ctx, 300, -140, 18, 26); fs(ctx, '#fff59d', lw=5); ellipse(ctx, -304, -140, 14, 24); fs(ctx, '#ef5350', lw=5)
    for wx in (-190, 190): ctx.arc(wx, -50, 62, 0, 6.3); fs(ctx, '#263238', lw=7); ctx.arc(wx, -50, 28, 0, 6.3); fs(ctx, '#cfd8dc', lw=5)
    r = random.Random(int(x) + 7)
    for k in range(26 if suds else 0):
        a = r.random(); bx = -290 + 570 * a; top = -330 if -110 < bx < 110 else -200
        ctx.arc(bx, top + 18 * r.random() + 6 * math.sin(t * 2 + k) + (90 * r.random() if k % 3 == 0 else 0), r.uniform(18, 40), 0, 6.3); src(ctx, '#ffffff', 0.92); ctx.fill_preserve(); src(ctx, '#b3e5fc'); ctx.set_line_width(3); ctx.stroke()
    for k in range(16 if mud else 0):
        ellipse(ctx, -280 + 560 * r.random(), -70 - 110 * r.random(), r.uniform(14, 42), r.uniform(10, 24)); src(ctx, '#6d4c41'); ctx.fill()
    ctx.restore()


def _kid(ctx, x, y, t, k, act='scrub'):
    """a small background kid scrubbing (no lettering)"""
    sk = ['#8d5524', '#f1c27d', '#c68642', '#ffdbac'][k % 4]; hop = 10 * abs(math.sin(t * 5 + k))
    ctx.save(); ctx.translate(x, y - hop); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for s_ in (-1, 1): rrect(ctx, s_ * 22 - 14, -110, 28, 110, 12); fs(ctx, '#37474f', lw=4)
    rrect(ctx, -46, -250, 92, 150, 34); fs(ctx, ['#29b6f6', '#ffca28', '#ef5350', '#66bb6a'][k % 4], lw=5)
    hx = 80 + 26 * math.sin(t * 8 + k); ctx.move_to(34, -215); ctx.line_to(hx, -190); src(ctx, sk); ctx.set_line_width(18); ctx.stroke()
    rrect(ctx, hx - 10, -215, 52, 36, 10); fs(ctx, '#ffee58', lw=4)
    ctx.arc(0, -296, 50, 0, 6.3); fs(ctx, sk, lw=5); ctx.arc(0, -306, 50, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); fs(ctx, ['#3e2723', '#bf360c', '#212121', '#f9a825'][k % 4], lw=4)
    for s_ in (-1, 1): ctx.arc(s_ * 17, -292, 6, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
    ctx.arc(0, -278, 14, 0.1, 3.04); src(ctx, '#1b1418'); ctx.set_line_width(5); ctx.stroke(); ctx.restore()


def _leaves(ctx, pts, t, cols=('#43a047', '#66bb6a', '#2e7d32', '#81c784')):
    for k, (x, y, r) in enumerate(pts): ctx.arc(x + 6 * math.sin(t * 1.2 + k), y, r, 0, 6.3); src(ctx, cols[k % len(cols)]); ctx.fill()


def _kayak(ctx, x, y, rot, col, L=520):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.move_to(-L, 0); ctx.curve_to(-L * 0.5, -95, L * 0.5, -95, L, 0); ctx.curve_to(L * 0.5, 95, -L * 0.5, 95, -L, 0); ctx.close_path(); fs(ctx, col, lw=8)
    ctx.move_to(-L * 0.86, 0); ctx.line_to(L * 0.86, 0); src(ctx, '#ffffff', 0.75); ctx.set_line_width(9); ctx.stroke()
    ellipse(ctx, 0, 0, L * 0.2, 42); fs(ctx, '#37474f', lw=7); ctx.restore()


def _boat(ctx, x, y, bow=True, hull_only=False):
    """a little fishing boat on blocks; y is the bottom of the keel"""
    ctx.save(); ctx.translate(x, y)
    if not hull_only:
        rrect(ctx, 190, -560, 220, 190, 16); fs(ctx, '#fafafa', lw=8); rrect(ctx, 216, -530, 168, 90, 10); fs(ctx, '#81d4fa', lw=6); rrect(ctx, 170, -590, 260, 36, 12); fs(ctx, '#e53935', lw=7)
        ctx.move_to(-250, -380); ctx.line_to(-420, -700); src(ctx, '#6d4c41'); ctx.set_line_width(12); ctx.stroke(); ctx.move_to(-420, -700); ctx.line_to(-440, -470); src(ctx, '#eceff1'); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(-470, -390); ctx.line_to(520, -430); ctx.curve_to(480, -250, 380, -110, 270, -70); ctx.line_to(-380, -70); ctx.curve_to(-440, -170, -460, -280, -470, -390); ctx.close_path(); fs(ctx, '#1e88e5', lw=9)
    ctx.move_to(-458, -300); ctx.line_to(490, -330); src(ctx, '#ffffff'); ctx.set_line_width(26); ctx.stroke()
    for bx in (-260, 160): rrect(ctx, bx - 60, -80, 120, 80, 8); fs(ctx, '#8d6e63', lw=6)
    if bow:
        for s_ in (-1, 1): ctx.save(); ctx.translate(0, -300); ctx.rotate(s_ * 0.35); ellipse(ctx, s_ * 110, -10, 115, 58); fs(ctx, '#ec407a', lw=8); ctx.restore()
        for s_ in (-1, 1): ctx.move_to(0, -290); ctx.line_to(s_ * 70, -130); src(ctx, '#ec407a'); ctx.set_line_width(40); ctx.stroke()
        ellipse(ctx, 0, -300, 44, 40); fs(ctx, '#c2185b', lw=7)
    ctx.restore()


def draw_front(ctx, name, t):
    if name in FRONT25: return draw_front25(ctx, name, t)
    if name in FRONT0101: return draw_front0101(ctx, name, t)
    if name == 'wash_drive_rain':
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(110):
            x = -500 + (k * 197) % 2080; y = -290 + ((k * 331 + t * 1500) % 2640); ctx.move_to(x, y); ctx.line_to(x - 14, y + 64); src(ctx, '#e1f5fe', 0.55); ctx.set_line_width(5); ctx.stroke()
    elif name == 'wash_street':
        for k in range(22):   # soap bubbles drifting up
            u = (t * 0.12 + k * 0.137) % 1; x = -460 + (k * 389) % 2000 + 40 * math.sin(t + k); y = 2000 - 2200 * u; r = 14 + (k * 7) % 26
            ctx.arc(x, y, r, 0, 6.3); src(ctx, '#e1f5fe', 0.35); ctx.fill_preserve(); src(ctx, '#ffffff', 0.9); ctx.set_line_width(4); ctx.stroke(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.2, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
    elif name == 'boat_evening':
        ctx.save(); ctx.translate(530, 1830); ctx.scale(0.88, 0.88); _boat(ctx, 0, 0, bow=False); ctx.restore()


def _string_lights(ctx, t, y0=380, amp=40, cols=('#ff5252', '#ffd740', '#69f0ae', '#40c4ff')):
    pts = [(-480 + i * 90, y0 + amp * math.sin(i * 0.9)) for i in range(24)]
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    src(ctx, '#222222'); ctx.set_line_width(3); ctx.stroke()
    for i, (lx, ly) in enumerate(pts):
        ctx.arc(lx, ly + 10, 11, 0, 6.3); src(ctx, cols[i % len(cols)]); ctx.fill()
        glow(ctx, lx, ly + 10, 50, (1, 0.9, 0.6), 0.22 + 0.12 * math.sin(t * 3 + i))


def _xtree(ctx, x, y, s, t):
    """a decorated Christmas tree standing at (x, y), twinkling baubles, a star on top (no lettering)"""
    for q in range(4):
        w = (260 - q * 50) * s; ty = y - 40 * s - q * 170 * s
        ctx.move_to(x - w, ty); ctx.line_to(x, ty - 260 * s); ctx.line_to(x + w, ty); ctx.close_path(); fs(ctx, '#2e7d32', lw=6)
    rrect(ctx, x - 30 * s, y - 50 * s, 60 * s, 50 * s, 6); fs(ctx, '#6d4c41', lw=5)
    for k in range(14):
        bx = x + ((k * 53) % 300 - 150) * s * (0.4 + (k % 4) * 0.2); by = y - 90 * s - (k * 47) % 560 * s
        ctx.arc(bx, by, 16 * s, 0, 6.3); src(ctx, ['#e53935', '#ffd54f', '#40c4ff', '#ff80ab'][k % 4], 0.6 + 0.4 * abs(math.sin(t * 3 + k))); ctx.fill()
    sy = y - 40 * s - 3 * 170 * s - 260 * s
    ctx.save(); ctx.translate(x, sy); ctx.rotate(0.1 * math.sin(t * 2))
    for k in range(10): r = 50 * s if k % 2 == 0 else 22 * s; a = k * math.pi / 5 - math.pi / 2; (ctx.line_to if k else ctx.move_to)(r * math.cos(a), r * math.sin(a))
    ctx.close_path(); fs(ctx, '#ffd54f', lw=4); ctx.restore()


def _pine(ctx, x, y, s, snow=True, col='#2e7d32'):
    """a snowy pine standing at (x, y)"""
    for q in range(3):
        w = (150 - q * 40) * s; ty = y - q * 120 * s
        ctx.move_to(x - w, ty); ctx.line_to(x, ty - 200 * s); ctx.line_to(x + w, ty); ctx.close_path(); fs(ctx, col, lw=5)
        if snow: ctx.move_to(x - w * 0.5, ty - 100 * s); ctx.line_to(x, ty - 200 * s); ctx.line_to(x + w * 0.5, ty - 100 * s); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()


def _snowfall(ctx, t, n=40, seed=5, a=0.85, v0=60):
    fr = random.Random(seed)
    for k in range(n):
        x0, y0 = fr.uniform(0, 2080), fr.uniform(0, 2650)
        x = (x0 + 30 * math.sin(t + k)) % 2080 - 500; y = (y0 + t * (v0 + k % 5 * 12)) % 2650 - 300
        ctx.arc(x, y, 5 + k % 3 * 3, 0, 6.3); src(ctx, '#ffffff', a); ctx.fill()


def _sledder(ctx, x, y, s, col, skin, t):
    rrect(ctx, x - 50 * s, y - 14 * s, 100 * s, 22 * s, 10 * s); fs(ctx, '#e53935', lw=3)
    rrect(ctx, x - 22 * s, y - 70 * s, 44 * s, 56 * s, 14 * s); fs(ctx, col, lw=3)
    ctx.arc(x, y - 90 * s, 20 * s, 0, 6.3); fs(ctx, skin, lw=3)
    ctx.move_to(x + 14 * s, y - 60 * s); ctx.line_to(x + 40 * s, y - 80 * s - 10 * s * math.sin(t * 6)); src(ctx, col); ctx.set_line_width(10 * s); ctx.stroke()


def _palm(ctx, x, y, s, t, k=0):
    sw = 0.05 * math.sin(t * 1.3 + k)
    ctx.save(); ctx.translate(x, y); ctx.rotate(sw)
    ctx.move_to(-18 * s, 0); ctx.curve_to(-10 * s, -300 * s, 40 * s, -500 * s, 60 * s, -640 * s); ctx.line_to(90 * s, -630 * s); ctx.curve_to(70 * s, -480 * s, 30 * s, -300 * s, 22 * s, 0); ctx.close_path(); fs(ctx, '#8d6e63', lw=5)
    for j in range(6):
        a = -math.pi / 2 + (j - 2.5) * 0.55 + 0.08 * math.sin(t * 2 + j)
        ctx.save(); ctx.translate(75 * s, -640 * s); ctx.rotate(a + math.pi / 2)
        ctx.move_to(0, 0); ctx.curve_to(60 * s, -60 * s, 200 * s, -50 * s, 280 * s, 30 * s); ctx.curve_to(180 * s, -10 * s, 60 * s, 0, 0, 0); ctx.close_path(); fs(ctx, '#43a047' if j % 2 else '#2e7d32', lw=4)
        ctx.restore()
    for dx in (-10, 20, 50): ctx.arc(75 * s + dx * s * 0.6, -620 * s, 18 * s, 0, 6.3); src(ctx, '#6d4c41'); ctx.fill()
    ctx.restore()


def _sports(ctx, x, y, s, col, t):
    """22 Dec 2026: a long, low, shiny generic sports car side-on, wheels resting at y (no badges, no lettering)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-360, -60); ctx.curve_to(-370, -130, -300, -150, -200, -160); ctx.curve_to(-120, -250, 40, -260, 120, -170)
    ctx.curve_to(260, -160, 360, -140, 380, -80); ctx.line_to(380, -50); ctx.line_to(-360, -50); ctx.close_path(); fs(ctx, col, lw=8)
    ctx.move_to(-150, -168); ctx.curve_to(-90, -232, 30, -236, 90, -172); ctx.close_path(); fs(ctx, '#263238', lw=5)
    ctx.move_to(-260, -120); ctx.curve_to(0, -140, 200, -130, 340, -100); src(ctx, '#ffffff', 0.55); ctx.set_line_width(10); ctx.stroke()   # shine
    ph = (t * 0.6) % 1; ctx.arc(-300 + ph * 640, -130, 10, 0, 6.3); src(ctx, '#ffffff', 0.8 * (1 - abs(ph - 0.5) * 2)); ctx.fill()   # glint sliding along
    ellipse(ctx, 360, -90, 16, 10); fs(ctx, '#fff59d', lw=4)
    for wx in (-230, 240): ctx.arc(wx, -45, 58, 0, 6.3); fs(ctx, '#212121', lw=7); ctx.arc(wx, -45, 30, 0, 6.3); fs(ctx, '#e0e0e0', lw=5)
    ctx.restore()


def _hatch(ctx, x, y, s, t):
    """22 Dec 2026: Ama's old green hatchback with one blue door and a dent"""
    _car(ctx, x, y, s, '#7cb342', t, suds=False)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -150, -200, 158, 140, 10); fs(ctx, '#1e88e5', lw=6)
    ctx.move_to(150, -120); ctx.curve_to(180, -100, 200, -130, 230, -110); src(ctx, '#33691e'); ctx.set_line_width(6); ctx.stroke()   # the dent
    ctx.restore()


def _bakery_room(ctx, t, rng, boxes=False):
    vgrad(ctx, Y0, FLOOR_Y, '#ffe3c4', '#f6cf9f')
    for k in range(14):   # little wallpaper wheat dots
        for j in range(8): ctx.arc(-460 + k * 150 + (j % 2) * 75, 60 + j * 150, 8, 0, 6.3); src(ctx, '#e8b98a'); ctx.fill()
    window(ctx, -440, 470, 380, 400, '#bbdefb', '#e3f2fd', frame='#8d4a2f', t=t)
    for k in range(10): ctx.arc(-420 + (k * 41) % 360, 480 + ((k * 97 + t * 60) % 380), 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
    ctx.move_to(-470, 450); ctx.line_to(-30, 450); ctx.line_to(-60, 410); ctx.line_to(-440, 410); ctx.close_path(); src(ctx, '#c62828'); ctx.fill()
    bakery_icon(ctx, 540, 560, 1.5)
    for sy in (560, 760):   # bread shelves at the right
        ctx.rectangle(1060, sy, 500, 18); fs(ctx, '#8d6e63', lw=5)
        for k in range(4): ellipse(ctx, 1120 + k * 115, sy - 34, 50, 30); fs(ctx, '#d79a4e', lw=5); ctx.move_to(1100 + k * 115, sy - 46); ctx.line_to(1130 + k * 115, sy - 22); src(ctx, '#8d5524'); ctx.set_line_width(4); ctx.stroke()
    for lx in (180, 900):   # hanging lamps
        ctx.move_to(lx, Y0); ctx.line_to(lx, 330); src(ctx, '#5d4037'); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(lx - 60, 400); ctx.curve_to(lx - 60, 320, lx + 60, 320, lx + 60, 400); ctx.close_path(); fs(ctx, '#ffb74d', lw=5); glow(ctx, lx, 410, 160, (1, 0.85, 0.5), 0.35)
    # oven with a glowing door, at the far right
    rrect(ctx, 1180, 880, 360, 370, 20); fs(ctx, '#6d4c41', lw=7); rrect(ctx, 1230, 940, 260, 180, 16); fs(ctx, '#ff8f00', lw=6)
    glow(ctx, 1360, 1030, 160, (1, 0.6, 0.2), 0.25 + 0.08 * math.sin(t * 3))
    # glass display counter (back, across the middle)
    rrect(ctx, 60, 1050, 960, 200, 12); fs(ctx, '#a1887f', lw=7)
    rrect(ctx, 80, 930, 920, 130, 12); src(ctx, '#e1f5fe', 0.7); ctx.fill_preserve(); src(ctx, '#1b1418'); ctx.set_line_width(6); ctx.stroke()
    for k in range(5):
        cx = 170 + k * 185
        if k % 2 == 0:
            ellipse(ctx, cx, 1030, 60, 16); fs(ctx, '#ffffff', lw=4); rrect(ctx, cx - 50, 975, 100, 52, 10); fs(ctx, '#f8bbd0', lw=5); ctx.arc(cx, 965, 10, 0, 6.3); src(ctx, '#e53935'); ctx.fill()
        else:
            for j in range(2): ctx.move_to(cx - 50 + j * 50, 1040); ctx.curve_to(cx - 30 + j * 50, 980, cx + 10 + j * 50, 980, cx + 30 + j * 50, 1040); fs(ctx, '#e0a050', lw=4)
    if boxes:   # towers of white cake boxes with the bakery mark, for the big order
        for bx, n in ((-430, 4), (-250, 3), (1110, 3), (1420, 4)):
            for j in range(n):
                y = FLOOR_Y - 120 - j * 118
                rrect(ctx, bx - 80, y, 160, 116, 6); fs(ctx, '#ffffff', lw=5); ctx.move_to(bx, y); ctx.line_to(bx, y + 116); src(ctx, '#e53935'); ctx.set_line_width(5); ctx.stroke()
                bakery_icon(ctx, bx + 44, y + 40, 0.28)
    vgrad(ctx, FLOOR_Y, Y1, '#f3e5d0', '#e0c9a6')
    for k in range(-5, 16):
        for j in range(8):
            if (k + j) % 2: ctx.rectangle(k * 110, FLOOR_Y + j * 110, 110, 110); src(ctx, '#c9ae8a', 0.5); ctx.fill()


def _steel_kitchen(ctx, t, boxes=False):
    vgrad(ctx, Y0, FLOOR_Y, '#eceff1', '#cfd8dc')
    for x in range(-500, 1600, 90):
        for y in range(-300, 1250, 90): ctx.rectangle(x, y, 88, 88); src(ctx, '#b0bec5', 0.35); ctx.set_line_width(2); ctx.stroke()
    for hx in (-200, 540, 1280):   # extractor hoods
        ctx.move_to(hx - 260, 760); ctx.line_to(hx + 260, 760); ctx.line_to(hx + 150, 560); ctx.line_to(hx - 150, 560); ctx.close_path(); fs(ctx, '#b0bec5', lw=6)
        ctx.rectangle(hx - 70, Y0, 140, 860 - 560 + 0 - 0 + 260); src(ctx, '#90a4ae'); ctx.fill()
    ctx.move_to(X0, 470); ctx.line_to(X1, 470); src(ctx, '#78909c'); ctx.set_line_width(10); ctx.stroke()   # pan rail
    for k in range(12):
        px = -440 + k * 175; sw = 0.08 * math.sin(t * 2 + k)
        ctx.save(); ctx.translate(px, 470); ctx.rotate(sw)
        ctx.move_to(0, 0); ctx.line_to(0, 70); src(ctx, '#455a64'); ctx.set_line_width(8); ctx.stroke()
        ctx.arc(0, 70 + 50, 50 if k % 2 else 38, 0, 6.3); fs(ctx, '#b87333' if k % 3 == 0 else '#90a4ae', lw=6); ctx.restore()
    for k in range(7):   # a long row of steel ovens
        ox = -480 + k * 300
        rrect(ctx, ox, 900, 280, 350, 12); fs(ctx, '#b0bec5', lw=6); rrect(ctx, ox + 30, 960, 220, 140, 10); fs(ctx, '#37474f', lw=5)
        glow(ctx, ox + 140, 1030, 90, (1, 0.55, 0.2), 0.18); ctx.rectangle(ox + 40, 1140, 200, 14); src(ctx, '#78909c'); ctx.fill()
    if boxes:   # the open walk-in fridge in the middle, stacked with white boxes that carry Basil's bakery mark
        rrect(ctx, 280, 560, 520, 690, 10); fs(ctx, '#e3f2fd', lw=8)
        glow(ctx, 540, 900, 300, (0.8, 0.95, 1), 0.3)
        for row in range(4):
            for col in range(3):
                bx = 360 + col * 180; y = 1130 - row * 160
                rrect(ctx, bx - 70, y, 140, 112, 6); fs(ctx, '#ffffff', lw=5); ctx.move_to(bx, y); ctx.line_to(bx, y + 112); src(ctx, '#e53935'); ctx.set_line_width(5); ctx.stroke()
                bakery_icon(ctx, bx + 32, y + 50, 0.5)
        ctx.move_to(800, 560); ctx.line_to(900, 600); ctx.line_to(900, 1250); ctx.line_to(800, 1250); ctx.close_path(); fs(ctx, '#cfd8dc', lw=6)   # the open door
    vgrad(ctx, FLOOR_Y, Y1, '#b0bec5', '#90a4ae')
    for k in range(-5, 16): ctx.move_to(k * 140, FLOOR_Y); ctx.line_to(k * 140 - 200, Y1); src(ctx, '#ffffff', 0.15); ctx.set_line_width(4); ctx.stroke()


def _notebooks(ctx, x, y, n, seed):
    """a leaning tower of plain notebooks (no lettering), bottom at y"""
    r = random.Random(seed); cols = ['#e53935', '#1e88e5', '#43a047', '#fdd835', '#8e24aa', '#fb8c00']
    for k in range(n):
        w = r.uniform(130, 170); dx = r.uniform(-14, 14)
        rrect(ctx, x - w / 2 + dx, y - (k + 1) * 34, w, 32, 5); fs(ctx, cols[(k + seed) % 6], lw=4)
        ctx.rectangle(x - w / 2 + dx + 10, y - (k + 1) * 34 + 6, 8, 20); src(ctx, '#ffffff', 0.8); ctx.fill()


def _tv(ctx, x, y, w, h, t, on=True):
    """a wall TV; when on it shows a calm cartoon lake with a bobbing float and a jumping fish (no lettering)"""
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 16); fs(ctx, '#212121', lw=7)
    if on:
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
        vgrad(ctx, y, y + h * 0.5, '#81d4fa', '#e1f5fe', x, x + w); vgrad(ctx, y + h * 0.5, y + h, '#0288d1', '#01579b', x, x + w)
        ctx.arc(x + w * 0.5, y + h * 0.5 + 6 * math.sin(t * 3), 14, 0, 6.3); fs(ctx, '#e53935', lw=4)
        ph = (t * 0.6) % 1; fx = x + w * (0.15 + 0.7 * ph); fy = y + h * 0.55 - h * 0.35 * math.sin(ph * math.pi)
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(-0.8 + 1.6 * ph); ellipse(ctx, 0, 0, 40, 18); fs(ctx, '#ffb300', lw=4)
        ctx.move_to(-36, 0); ctx.line_to(-62, -16); ctx.line_to(-62, 16); ctx.close_path(); fs(ctx, '#ffb300', lw=4); ctx.arc(22, -4, 4, 0, 6.3); src(ctx, '#1b1418'); ctx.fill(); ctx.restore()
        ctx.restore(); glow(ctx, x + w / 2, y + h / 2, w * 0.7, (0.6, 0.85, 1), 0.18)
    else:
        ctx.rectangle(x, y, w, h); src(ctx, '#0a0a0a'); ctx.fill()
        ctx.move_to(x + 30, y + 30); ctx.line_to(x + 140, y + 30); src(ctx, '#ffffff', 0.12); ctx.set_line_width(10); ctx.stroke()


def draw(ctx, name, t):
    if name in NEW25: return draw25(ctx, name, t)
    if name in NEW26: return draw26(ctx, name, t)
    if name in NEW27: return draw27(ctx, name, t)
    if name in NEW28: return draw28(ctx, name, t)
    if name in NEW29: return draw29(ctx, name, t)
    if name in NEW30: return draw30(ctx, name, t)
    if name in NEW31: return draw31(ctx, name, t)
    if name in NEW0101: return draw0101(ctx, name, t)
    if name in NEW0102: return draw0102(ctx, name, t)
    rng = random.Random(name)
    if name == 'food_truck':   # sunny lunch street: a bright food truck with an awning, a fry icon, picnic tables
        vgrad(ctx, Y0, FLOOR_Y, '#7ec8f2', '#d9f1ff')
        for i in range(3):
            cx = -300 + ((i * 600 + t * 15) % 2100)
            for dx, r in ((0, 50), (55, 66), (115, 44)): ctx.arc(cx + dx, 120 + i * 70, r, 0, 6.3)
            src(ctx, '#ffffff', 0.92); ctx.fill()
        x = -500
        while x < 1580:   # low buildings behind
            w = rng.uniform(240, 360); h = rng.uniform(420, 640)
            ctx.rectangle(x, FLOOR_Y - h, w - 10, h); src(ctx, rng.choice(['#f2c6a0', '#c9e4ca', '#f7e3a1', '#d7c4ec'])); ctx.fill()
            for yy in range(int(FLOOR_Y - h + 50), FLOOR_Y - 200, 120):
                for xx in range(int(x + 25), int(x + w - 70), 100):
                    rrect(ctx, xx, yy, 55, 70, 5); src(ctx, '#8fb8d6'); ctx.fill()
            x += w
        # the truck
        rrect(ctx, 120, 560, 840, 560, 40); fs(ctx, '#ff7043', lw=8)
        rrect(ctx, 200, 640, 560, 250, 14); fs(ctx, '#3e2723', lw=6)
        for k in range(8):   # striped awning
            ctx.move_to(190 + k * 72, 610); ctx.line_to(262 + k * 72, 610); ctx.line_to(262 + k * 72 + 6, 690); ctx.line_to(190 + k * 72 + 6, 690); ctx.close_path()
            src(ctx, '#ffffff' if k % 2 else '#e53935'); ctx.fill()
        rrect(ctx, 800, 640, 120, 200, 10); fs(ctx, '#ffe082', lw=5)
        # giant fries icon on the roof (no lettering)
        rrect(ctx, 470, 400, 150, 160, 18); fs(ctx, '#e53935', lw=6)
        for k in range(5): rrect(ctx, 482 + k * 27, 330 + (k % 2) * 25, 20, 110, 6); fs(ctx, '#ffca28', lw=3)
        for wx in (290, 800): ellipse(ctx, wx, 1130, 80, 80); fs(ctx, '#263238', lw=6); ellipse(ctx, wx, 1130, 32, 32); src(ctx, '#b0bec5'); ctx.fill()
        for px in (-360, 1250):   # picnic tables
            rrect(ctx, px - 150, 1000, 300, 30, 8); fs(ctx, '#8d6e63', lw=4)
            for lx in (-120, 100): ctx.rectangle(px + lx, 1030, 20, 220); src(ctx, '#6d4c41'); ctx.fill()
            ellipse(ctx, px, 960, 70, 40); src(ctx, '#ffffff'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#bdbdbd', '#8d8d8d')
        for x in range(-500, 1600, 260): ctx.rectangle(x, FLOOR_Y + 300, 140, 22); src(ctx, '#f5f5f5', 0.7); ctx.fill()
    elif name == 'laundromat':   # mint walls, a row of round-door washers, a folding table, humming lights
        vgrad(ctx, Y0, FLOOR_Y, '#b2dfdb', '#80cbc4')
        for i in range(10):
            ctx.rectangle(-480 + i * 220, 40, 160, 20); src(ctx, '#ffffff', 0.9); ctx.fill(); glow(ctx, -400 + i * 220, 60, 150, (1, 1, 0.95), 0.12)
        ctx.rectangle(X0, 760, X1 - X0, 16); src(ctx, '#00897b'); ctx.fill()
        for k, x in enumerate(range(-480, 1580, 230)):   # washers
            rrect(ctx, x, 800, 210, 450, 18); fs(ctx, '#eceff1', lw=6)
            rrect(ctx, x + 20, 820, 170, 50, 8); src(ctx, '#cfd8dc'); ctx.fill()
            ctx.arc(x + 105, 1030, 78, 0, 6.3); fs(ctx, '#90a4ae', lw=6)
            ctx.arc(x + 105, 1030, 60, 0, 6.3); src(ctx, '#4fc3f7'); ctx.fill()
            spin = t * (5 + k % 3)   # tumbling clothes
            for j in range(3):
                a = spin + j * 2.1
                ellipse(ctx, x + 105 + 30 * math.cos(a), 1030 + 30 * math.sin(a), 22, 14, a); src(ctx, ['#ef5350', '#ffee58', '#ab47bc', '#66bb6a'][(k + j) % 4]); ctx.fill()
            ctx.arc(x + 160, 845, 10, 0, 6.3); src(ctx, '#66bb6a' if (k + int(t * 2)) % 3 else '#ffca28'); ctx.fill()
        for x in (-200, 700, 1300):   # wall clocks / posters as icons
            ctx.arc(x, 380, 70, 0, 6.3); fs(ctx, '#ffffff', '#00695c', 6)
            ctx.move_to(x, 380); ctx.line_to(x + 40 * math.cos(t * 0.5), 380 + 40 * math.sin(t * 0.5)); src(ctx, '#00695c'); ctx.set_line_width(6); ctx.stroke()
        rrect(ctx, 200, 340, 220, 260, 12); fs(ctx, '#fff3e0', '#ff7043', 6)
        ellipse(ctx, 310, 470, 60, 60); src(ctx, '#4fc3f7'); ctx.fill()   # a bubble icon
        ellipse(ctx, 270, 430, 22, 22); src(ctx, '#ffffff', 0.8); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#f5f5f5', '#bdbdbd')
        for y in range(FLOOR_Y, Y1, 110):
            for x in range(-500 + (y // 110 % 2) * 110, 1600, 220): ctx.rectangle(x, y, 110, 110); ctx.set_source_rgba(0, 0.3, 0.3, 0.07); ctx.fill()
    elif name == 'rooftop_night':   # city rooftop at night: skyline, moon, string lights, water tower, chairs
        vgrad(ctx, Y0, FLOOR_Y, '#0b1030', '#3a2c6a')
        for i in range(70):
            sx = rng.uniform(X0, X1); sy = rng.uniform(Y0, 500)
            ctx.arc(sx, sy, rng.uniform(1.5, 3.5), 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.4 * math.sin(t * 2 + i)); ctx.fill()
        ctx.arc(980, 150, 80, 0, 6.3); src(ctx, '#fff6d5'); ctx.fill(); glow(ctx, 980, 150, 260, (1, 0.95, 0.8), 0.2)
        x = -500
        while x < 1580:
            w = rng.uniform(120, 240); h = rng.uniform(300, 700)
            ctx.rectangle(x, 950 - h, w - 8, h + 300); src(ctx, rng.choice(['#1b1f3b', '#232848', '#2a2050'])); ctx.fill()
            for yy in range(int(950 - h + 30), 1100, 60):
                for xx in range(int(x + 15), int(x + w - 30), 40):
                    if rng.random() > 0.55: ctx.rectangle(xx, yy, 18, 26); ctx.set_source_rgba(1, 0.85, 0.5, 0.8); ctx.fill()
            x += w
        ctx.rectangle(X0, 1060, X1 - X0, 40); src(ctx, '#5d4037'); ctx.fill()   # parapet
        for xx in range(-500, 1580, 60): ctx.rectangle(xx, 1000, 10, 60); src(ctx, '#795548'); ctx.fill()
        ctx.rectangle(X0, 1000, X1 - X0, 10); src(ctx, '#795548'); ctx.fill()
        rrect(ctx, -420, 640, 220, 300, 30); fs(ctx, '#6d4c41', lw=6)   # water tower
        ctx.move_to(-440, 650); ctx.line_to(-310, 560); ctx.line_to(-180, 650); ctx.close_path(); fs(ctx, '#4e342e', lw=6)
        for lx in (-400, -230): ctx.rectangle(lx, 940, 14, 120); src(ctx, '#4e342e'); ctx.fill()
        _string_lights(ctx, t, 300, 50, ('#ffe082', '#fff59d', '#ffcc80'))
        vgrad(ctx, FLOOR_Y, Y1, '#4a4458', '#2a2636')
        ctx.rectangle(X0, FLOOR_Y - 190, X1 - X0, 190); src(ctx, '#55506a'); ctx.fill()
        for cx in (1300, -260):   # lounge chairs
            rrect(ctx, cx - 110, 1120, 220, 40, 10); fs(ctx, '#ff8a65', lw=4)
            ctx.move_to(cx + 100, 1130); ctx.line_to(cx + 150, 1020); src(ctx, '#ff8a65'); ctx.set_line_width(26); ctx.stroke()
    elif name == 'gym':   # bright gym: rubber floor, mirrors, dumbbell racks, a punching bag, treadmills
        vgrad(ctx, Y0, FLOOR_Y, '#eceff1', '#cfd8dc')
        ctx.rectangle(X0, 160, X1 - X0, 40); src(ctx, '#ff6f00'); ctx.fill()
        for x in range(-480, 1580, 400):   # mirrors
            rrect(ctx, x, 260, 360, 640, 8); fs(ctx, '#e3f2fd', '#90a4ae', 6)
            ctx.move_to(x + 60, 300); ctx.line_to(x + 160, 300 + 200); src(ctx, '#ffffff', 0.7); ctx.set_line_width(14); ctx.stroke()
        for rx in (-460, 860):   # dumbbell rack
            rrect(ctx, rx, 980, 560, 30, 8); fs(ctx, '#37474f', lw=4); rrect(ctx, rx, 1110, 560, 30, 8); fs(ctx, '#37474f', lw=4)
            for k in range(6):
                for yy in (960, 1090):
                    ellipse(ctx, rx + 40 + k * 90, yy, 18, 26); src(ctx, '#212121'); ctx.fill()
                    ellipse(ctx, rx + 80 + k * 90, yy, 18, 26); src(ctx, '#212121'); ctx.fill()
                    ctx.rectangle(rx + 40 + k * 90, yy - 6, 40, 12); src(ctx, '#9e9e9e'); ctx.fill()
        sw = 0.08 * math.sin(t * 2.2)   # punching bag swinging
        ctx.save(); ctx.translate(540, 210); ctx.rotate(sw)
        ctx.move_to(0, 0); ctx.line_to(0, 160); src(ctx, '#616161'); ctx.set_line_width(8); ctx.stroke()
        rrect(ctx, -70, 160, 140, 360, 60); fs(ctx, '#c62828', lw=6); ctx.restore()
        for bx in (60, 420, 780):   # the nap gym: a row of cosy beds along the mirrors
            rrect(ctx, bx, 1070, 300, 70, 14); fs(ctx, '#90caf9', lw=5)
            rrect(ctx, bx, 1130, 300, 60, 10); fs(ctx, '#5d4037', lw=5)
            ellipse(ctx, bx + 60, 1060, 50, 26); fs(ctx, '#ffffff', lw=4)
            rrect(ctx, bx + 110, 1040, 190, 60, 20); fs(ctx, '#f48fb1', lw=4)
        vgrad(ctx, FLOOR_Y, Y1, '#424242', '#212121')
        for y in range(FLOOR_Y, Y1, 160):
            ctx.rectangle(X0, y, X1 - X0, 6); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, 20); src(ctx, '#ffb300'); ctx.fill()
    elif name == 'backyard':   # suburban backyard at dusk: fence, shed, holiday lights, a hammock, a dog house
        vgrad(ctx, Y0, FLOOR_Y, '#ff9a76', '#ffd6a5')
        ctx.arc(140, 560, 110, 0, 6.3); src(ctx, '#ffe9a8'); ctx.fill(); glow(ctx, 140, 560, 380, (1, 0.85, 0.6), 0.25)
        for i in range(5):
            tx = -420 + i * 480; ctx.rectangle(tx - 20, 520, 40, 400); src(ctx, '#5d4037'); ctx.fill()
            for dx, dy, r in ((0, 460, 150), (-90, 520, 110), (90, 520, 110)): ctx.arc(tx + dx, dy, r, 0, 6.3); src(ctx, '#2e7d32' if i % 2 else '#388e3c'); ctx.fill()
        for x in range(-500, 1580, 70):   # fence
            ctx.move_to(x, 1250); ctx.line_to(x, 860); ctx.line_to(x + 30, 830); ctx.line_to(x + 60, 860); ctx.line_to(x + 60, 1250); ctx.close_path()
            fs(ctx, '#f5f0e6', '#c9bfa8', 3)
        ctx.rectangle(X0, 920, X1 - X0, 24); src(ctx, '#d7ccc8'); ctx.fill(); ctx.rectangle(X0, 1130, X1 - X0, 24); src(ctx, '#d7ccc8'); ctx.fill()
        rrect(ctx, 1080, 700, 420, 520, 8); fs(ctx, '#8d6e63', lw=6)   # shed
        ctx.move_to(1050, 720); ctx.line_to(1290, 540); ctx.line_to(1530, 720); ctx.close_path(); fs(ctx, '#5d4037', lw=6)
        rrect(ctx, 1230, 900, 130, 320, 6); fs(ctx, '#6d4c41', lw=4)
        _string_lights(ctx, t, 640, 30)
        vgrad(ctx, FLOOR_Y, Y1, '#7cb342', '#33691e')
        # a speaker the size of a fridge, cones pulsing
        rrect(ctx, 420, 560, 240, 700, 16); fs(ctx, '#212121', '#000000', 7)
        for cy_, r_ in ((680, 62), (900, 90), (1130, 90)):
            pr = r_ * (1 + 0.06 * abs(math.sin(t * 13)))
            ctx.arc(540, cy_, pr, 0, 6.3); fs(ctx, '#424242', '#757575', 5); ctx.arc(540, cy_, pr * 0.35, 0, 6.3); src(ctx, '#9e9e9e'); ctx.fill()
        ctx.arc(625, 595, 9, 0, 6.3); src(ctx, '#00e676'); ctx.fill()
        for i in range(120):
            gx = rng.uniform(X0, X1); gy = rng.uniform(FLOOR_Y + 10, FLOOR_Y + 600)
            ctx.move_to(gx, gy); ctx.line_to(gx + 6, gy - 22); src(ctx, '#558b2f'); ctx.set_line_width(4); ctx.stroke()
    elif name == 'arcade':   # neon arcade: rows of cabinets with glowing screens, prize counter of plush toys
        vgrad(ctx, Y0, FLOOR_Y, '#140b2e', '#2b1650')
        for i in range(14):
            ctx.rectangle(-480 + i * 150, Y0, 8, FLOOR_Y - Y0); ctx.set_source_rgba(0.6, 0.3, 1, 0.08); ctx.fill()
        for k, x in enumerate(range(-480, 1580, 260)):
            rrect(ctx, x, 520, 220, 730, 16); fs(ctx, ['#7c4dff', '#ff4081', '#00e5ff', '#ffea00'][k % 4], lw=6)
            rrect(ctx, x + 25, 580, 170, 200, 10); src(ctx, '#0d0d1a'); ctx.fill()
            ph = t * 3 + k
            for j in range(4):
                ctx.rectangle(x + 40 + ((j * 40 + ph * 30) % 140), 620 + j * 40, 20, 20); src(ctx, ['#00e676', '#ff1744', '#2979ff', '#ffea00'][(j + k) % 4]); ctx.fill()
            glow(ctx, x + 110, 680, 180, (0.5, 0.3, 1), 0.18)
            ctx.arc(x + 70, 860, 18, 0, 6.3); src(ctx, '#ff1744'); ctx.fill(); ctx.arc(x + 140, 870, 14, 0, 6.3); src(ctx, '#2979ff'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#1a1033', '#0b061a')
        for i in range(60):
            gx = rng.uniform(X0, X1); gy = rng.uniform(FLOOR_Y + 20, Y1)
            ctx.arc(gx, gy, 8, 0, 6.3); src(ctx, rng.choice(['#ff4081', '#00e5ff', '#ffea00', '#7c4dff']), 0.35); ctx.fill()

    elif name in ('snow_driveways', 'ice_night'):   # suburban street of houses and driveways: snowy morning / frozen night
        night = name == 'ice_night'
        vgrad(ctx, Y0, FLOOR_Y, '#0d1b3d' if night else '#9fd3f5', '#27406e' if night else '#e8f6ff')
        if night:
            ctx.arc(1300, 200, 90, 0, 6.3); src(ctx, '#fff8e1'); ctx.fill(); glow(ctx, 1300, 200, 320, (1, 1, 0.85), 0.2)
            for i in range(70): ctx.arc(rng.uniform(X0, X1), rng.uniform(Y0, 600), rng.uniform(2, 5), 0, 6.3); src(ctx, '#ffffff', 0.6 + 0.3 * math.sin(t * 2 + i)); ctx.fill()
        else:
            ctx.arc(-200, 160, 100, 0, 6.3); src(ctx, '#fffde7'); ctx.fill(); glow(ctx, -200, 160, 360, (1, 1, 0.8), 0.25)
        cols = ['#e57373', '#64b5f6', '#ffd54f', '#81c784', '#ba68c8', '#ff8a65']
        for k, hx in enumerate(range(-480, 1580, 420)):
            body = cols[k % len(cols)] if not night else shade(cols[k % len(cols)], 0.55)
            rrect(ctx, hx, 620, 340, 560, 6); fs(ctx, body, lw=6)
            ctx.move_to(hx - 30, 640); ctx.line_to(hx + 170, 430); ctx.line_to(hx + 370, 640); ctx.close_path(); fs(ctx, '#ffffff' if not night else '#cfd8dc', lw=6)
            for wx in (hx + 40, hx + 220):
                rrect(ctx, wx, 720, 80, 90, 6); fs(ctx, '#ffe082' if night else '#b3e5fc', lw=4)
                if night: glow(ctx, wx + 40, 765, 120, (1, 0.85, 0.4), 0.25)
            rrect(ctx, hx + 130, 950, 80, 230, 6); fs(ctx, shade(body, 0.6), lw=4)
            for j in range(8):   # holiday bulbs on the roof edge
                bx = hx + j * 45; by = 640 - 0.0 * j
                ctx.arc(bx, by + 8, 9, 0, 6.3); src(ctx, cols[(j + k) % len(cols)]); ctx.fill()
                if night: glow(ctx, bx, by + 8, 40, (1, 0.9, 0.5), 0.3 + 0.15 * math.sin(t * 4 + j))
        vgrad(ctx, FLOOR_Y, Y1, '#3a4f73' if night else '#cfd8e3', '#1d2b45' if night else '#a9b8c9')
        for k, hx in enumerate(range(-480, 1580, 420)):   # driveways: snow-covered by day, shiny ice at night
            ctx.move_to(hx + 90, FLOOR_Y); ctx.line_to(hx + 250, FLOOR_Y); ctx.line_to(hx + 330, Y1); ctx.line_to(hx + 10, Y1); ctx.close_path()
            if night:
                src(ctx, '#90caf9', 0.85); ctx.fill_preserve(); src(ctx, '#e3f2fd'); ctx.set_line_width(4); ctx.stroke()
                for g in range(3):
                    gx = hx + 90 + g * 60 + 40 * math.sin(t * 1.5 + g + k)
                    ctx.move_to(gx, FLOOR_Y + 200 + g * 220); ctx.line_to(gx + 60, FLOOR_Y + 160 + g * 220); src(ctx, '#ffffff', 0.7); ctx.set_line_width(8); ctx.stroke()
            else:
                src(ctx, '#ffffff'); ctx.fill_preserve(); src(ctx, '#b0c4de'); ctx.set_line_width(4); ctx.stroke()
                for g in range(4): ellipse(ctx, hx + 120 + 30 * (g % 2), FLOOR_Y + 180 + g * 230, 45, 22); src(ctx, '#e3edf7'); ctx.fill()
            for sx in (hx - 40, hx + 330):   # snow banks
                ellipse(ctx, sx, FLOOR_Y + 40, 70, 40); src(ctx, '#f5f9ff' if not night else '#b0bec5'); ctx.fill()
            if not night and k % 2 == 0:   # a snow shovel stuck in the bank
                ctx.save(); ctx.translate(hx + 330, FLOOR_Y + 10); ctx.rotate(0.25)
                ctx.rectangle(-7, -230, 14, 230); src(ctx, '#8d6e63'); ctx.fill()
                rrect(ctx, -45, -10, 90, 70, 8); fs(ctx, '#e53935', lw=4); ctx.restore()
        if night:   # little skaters gliding over the frozen driveways (far behind the cast)
            for j in range(7):
                ph = t * (0.35 + 0.05 * j) + j * 1.7
                kx = -420 + ((j * 330 + 260 * math.sin(ph)) % 2000); ky = FLOOR_Y - 10 + (j % 3) * 18
                c = cols[j % len(cols)]
                ctx.save(); ctx.translate(kx, ky); ctx.rotate(0.25 * math.sin(ph * 2)); ctx.scale(0.55, 0.55)
                rrect(ctx, -30, -150, 60, 90, 20); fs(ctx, c, lw=3)
                ctx.arc(0, -180, 34, 0, 6.3); fs(ctx, '#f1c79b', lw=3)
                ctx.arc(0, -196, 30, math.pi, 0); src(ctx, shade(c, 0.6)); ctx.fill()
                for lx in (-16, 16): ctx.rectangle(lx - 7, -60, 14, 55); src(ctx, '#37474f'); ctx.fill()
                ctx.rectangle(-36, -6, 72, 6); src(ctx, '#eceff1'); ctx.fill()
                for ax in (-1, 1):
                    ctx.move_to(ax * 28, -130); ctx.line_to(ax * (62 + 10 * math.sin(ph * 3)), -100 + 15 * math.sin(ph * 3 + ax)); src(ctx, c); ctx.set_line_width(12); ctx.stroke()
                ctx.restore()
        for i in range(90):   # falling snow
            sx = rng.uniform(X0, X1) + 25 * math.sin(t + i); sy = (rng.uniform(Y0, FLOOR_Y) + t * 80 * rng.uniform(0.6, 1.2)) % (FLOOR_Y - Y0) + Y0
            ctx.arc(sx, sy, rng.uniform(4, 9), 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name == 'diner':   # retro diner: red booths, a long counter with round stools, a pie case, checkered floor
        vgrad(ctx, Y0, FLOOR_Y, '#fff3e0', '#ffe0b2')
        ctx.rectangle(X0, 300, X1 - X0, 40); src(ctx, '#d32f2f'); ctx.fill()
        for i in range(6):   # windows with a snowy view
            wx = -460 + i * 360; rrect(ctx, wx, 380, 280, 300, 20); fs(ctx, '#b3e5fc', '#90a4ae', 8)
            ellipse(ctx, wx + 140, 680, 140, 40); src(ctx, '#ffffff'); ctx.fill()
        for i in range(8):   # pendant lamps
            lx = -420 + i * 280; ctx.move_to(lx, Y0); ctx.line_to(lx, 200); src(ctx, '#424242'); ctx.set_line_width(4); ctx.stroke()
            ctx.arc(lx, 230, 40, math.pi, 0); src(ctx, '#ff7043'); ctx.fill(); glow(ctx, lx, 250, 160, (1, 0.85, 0.5), 0.2 + 0.05 * math.sin(t * 2 + i))
        rrect(ctx, -500, 820, 2080, 90, 10); fs(ctx, '#eceff1', '#90a4ae', 5)   # counter top
        ctx.rectangle(X0, 910, X1 - X0, 340); src(ctx, '#c62828'); ctx.fill()
        for x in range(-480, 1580, 90): ctx.rectangle(x, 910, 12, 340); src(ctx, '#ffffff', 0.5); ctx.fill()
        rrect(ctx, 1000, 640, 300, 180, 14); fs(ctx, '#e0f7fa', '#90a4ae', 5)   # pie case
        for j in range(3):
            ctx.arc(1060 + j * 90, 770, 36, math.pi, 0); src(ctx, ['#ffb74d', '#e57373', '#fff176'][j]); ctx.fill()
        for j in range(4):   # coffee mugs and a milkshake
            mx = -300 + j * 250; rrect(ctx, mx, 760, 50, 60, 8); fs(ctx, '#ffffff', lw=4)
        for j in range(14):   # the tallest pancake stack in the building
            ellipse(ctx, 540 + 6 * math.sin(j * 1.3 + t * 0.8) * (j / 14), 805 - j * 26, 95, 20); fs(ctx, '#e0a040', '#8d5a1e', 3)
        rrect(ctx, 510, 430, 60, 30, 6); src(ctx, '#fff59d'); ctx.fill()
        ellipse(ctx, 540, 805, 130, 18); src(ctx, '#ffffff', 0.9); ctx.fill_preserve(); src(ctx, '#90a4ae'); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, 700, 700, 50, 120, 10); fs(ctx, '#f8bbd0', lw=4); ctx.arc(725, 700, 30, math.pi, 0); src(ctx, '#ffffff'); ctx.fill()
        ctx.arc(725, 662, 10, 0, 6.3); src(ctx, '#d50000'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#fafafa', '#e0e0e0')
        for r in range(12):   # checkered floor
            for c in range(-6, 18):
                if (r + c) % 2: continue
                ctx.rectangle(c * 120, FLOOR_Y + r * 100, 120, 100); src(ctx, '#212121'); ctx.fill()
    elif name == 'dog_park':   # fenced dog park in late autumn: agility ramp, tyres, a water bowl, fire hydrant, leaves
        vgrad(ctx, Y0, FLOOR_Y, '#ffcc80', '#fff3e0')
        for i in range(6):
            tx = -420 + i * 380; ctx.rectangle(tx - 18, 560, 36, 520); src(ctx, '#6d4c41'); ctx.fill()
            for dx, dy, r in ((0, 500, 140), (-90, 560, 100), (90, 560, 100)): ctx.arc(tx + dx, dy, r, 0, 6.3); src(ctx, ['#ef6c00', '#f9a825', '#d84315'][i % 3]); ctx.fill()
        for x in range(-500, 1580, 60):   # chain-link style fence
            ctx.move_to(x, 900); ctx.line_to(x, 1250); src(ctx, '#90a4ae'); ctx.set_line_width(5); ctx.stroke()
        for y in (900, 1060): ctx.rectangle(X0, y, X1 - X0, 10); src(ctx, '#78909c'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#9ccc65', '#558b2f')
        ctx.move_to(-300, 1250); ctx.line_to(-100, 1080); ctx.line_to(100, 1080); ctx.line_to(300, 1250); ctx.close_path(); fs(ctx, '#29b6f6', '#01579b', 6)   # ramp
        for k in range(3): ellipse(ctx, 1150 + k * 140, 1200, 60, 60); src(ctx, '#263238'); ctx.set_line_width(22); ctx.stroke()
        rrect(ctx, 820, 1120, 70, 130, 18); fs(ctx, '#e53935', lw=5); ctx.arc(855, 1115, 38, math.pi, 0); src(ctx, '#e53935'); ctx.fill()   # hydrant
        for i in range(60):   # leaves drifting
            lx = rng.uniform(X0, X1) + 40 * math.sin(t * 0.8 + i); ly = (rng.uniform(Y0, Y1) + t * 50) % (Y1 - Y0) + Y0
            ellipse(ctx, lx, ly, 14, 8); src(ctx, rng.choice(['#ef6c00', '#f9a825', '#d84315', '#8d6e63']), 0.85); ctx.fill()

    elif name == 'attic':   # cosy attic under sloped beams, a round window, towers of unopened gift boxes, a hanging bulb
        vgrad(ctx, Y0, FLOOR_Y, '#a1887f', '#d7ccc8')
        for k in range(-6, 14):   # wall planks
            ctx.rectangle(k * 140, Y0, 6, FLOOR_Y - Y0); src(ctx, '#795548', 0.35); ctx.fill()
        ctx.move_to(X0, 300); ctx.line_to(540, -300); ctx.line_to(X1, 300); ctx.line_to(X1, Y0); ctx.line_to(X0, Y0); ctx.close_path(); src(ctx, '#4e342e'); ctx.fill()
        for k in range(7):   # sloped rafters
            off = k * 120
            ctx.move_to(X0, 300 + off * 0.2); ctx.line_to(540, -300 + off * 0.0); src(ctx, '#3e2723'); ctx.set_line_width(26); ctx.stroke()
        ctx.move_to(X0, 300); ctx.line_to(540, -300); ctx.line_to(X1, 300); src(ctx, '#5d4037'); ctx.set_line_width(40); ctx.stroke()
        ellipse(ctx, 540, 300, 130, 130); fs(ctx, '#bbdefb', '#5d4037', 18)   # round window
        ctx.move_to(410, 300); ctx.line_to(670, 300); ctx.move_to(540, 170); ctx.line_to(540, 430); src(ctx, '#5d4037'); ctx.set_line_width(12); ctx.stroke()
        ctx.move_to(540, -300); ctx.line_to(540, 520); src(ctx, '#212121'); ctx.set_line_width(4); ctx.stroke()
        ellipse(ctx, 540, 545, 26, 34); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, 540, 545, 320, (1, 0.95, 0.6), 0.25 + 0.04 * math.sin(t * 5))
        cols = ['#e53935', '#43a047', '#1e88e5', '#fdd835', '#8e24aa', '#fb8c00', '#00acc1']
        for tower, bx in enumerate((-460, -230, 1060, 1290)):   # towers of gifts he never opened
            y = FLOOR_Y; n = 5 + tower % 2
            for j in range(n):
                w = rng.uniform(150, 210); h = rng.uniform(100, 150); c = rng.choice(cols); x = bx + rng.uniform(-15, 15)
                rrect(ctx, x, y - h, w, h, 8); fs(ctx, c, lw=5)
                ctx.rectangle(x + w / 2 - 10, y - h, 20, h); src(ctx, '#fff8e1'); ctx.fill()
                ctx.rectangle(x, y - h / 2 - 9, w, 18); src(ctx, '#fff8e1'); ctx.fill()
                y -= h
            ellipse(ctx, bx + 70, y - 14, 34, 18); src(ctx, '#fff8e1'); ctx.fill(); ellipse(ctx, bx + 120, y - 14, 34, 18); src(ctx, '#fff8e1'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#8d6e63', '#5d4037')
        for x in range(-500, 1600, 180): ctx.rectangle(x, FLOOR_Y, 5, Y1 - FLOOR_Y); src(ctx, '#3e2723', 0.4); ctx.fill()
        for i in range(30):   # dust motes in the window light
            dx = rng.uniform(300, 800) + 30 * math.sin(t * 0.6 + i); dy = rng.uniform(300, 1100) + 20 * math.cos(t * 0.5 + i)
            ctx.arc(dx, dy, 4, 0, 6.3); src(ctx, '#fffde7', 0.6); ctx.fill()
    elif name == 'post_office':   # busy parcel counter in December: wall of little mail lockers, a scale, parcel piles, queue posts
        vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#eceff1')
        ctx.rectangle(X0, Y0, X1 - X0, 120); src(ctx, '#1565c0'); ctx.fill()
        for r in range(6):   # wall of little lockers with round knobs
            for c in range(-3, 13):
                x = c * 110 - 60; y = 40 + r * 90
                rrect(ctx, x, y, 96, 78, 6); fs(ctx, '#b0bec5', '#78909c', 4)
                ctx.arc(x + 76, y + 40, 7, 0, 6.3); src(ctx, '#ffca28'); ctx.fill()
        rrect(ctx, 380, -230, 320, 200, 20); fs(ctx, '#ffffff', '#1565c0', 8)   # envelope icon sign
        ctx.move_to(400, -210); ctx.line_to(540, -110); ctx.line_to(680, -210); src(ctx, '#1565c0'); ctx.set_line_width(8); ctx.stroke()
        rrect(ctx, X0, 700, X1 - X0, 90, 10); fs(ctx, '#1e88e5', lw=6)   # counter top
        ctx.rectangle(X0, 790, X1 - X0, 460); src(ctx, '#1565c0'); ctx.fill()
        rrect(ctx, 60, 640, 180, 60, 8); fs(ctx, '#e0e0e0', lw=5); ctx.arc(150, 630, 22, 3.14, 0); src(ctx, '#e53935'); ctx.fill()   # scale
        for px, py, w, h, c in ((-420, 500, 200, 200, '#d7a86e'), (-260, 560, 150, 140, '#c49158'), (820, 520, 220, 180, '#d7a86e'),
                                (1010, 580, 140, 120, '#e57373'), (1180, 540, 230, 160, '#c49158')):
            rrect(ctx, px, py, w, h, 8); fs(ctx, c, lw=5); ctx.rectangle(px, py + h / 2 - 8, w, 16); src(ctx, '#8d6e63', 0.6); ctx.fill()
        for qx in (-380, 300, 980, 1460):   # queue posts with a rope
            ctx.rectangle(qx - 10, 1000, 20, 250); src(ctx, '#b0bec5'); ctx.fill(); ellipse(ctx, qx, 995, 22, 22); src(ctx, '#eceff1'); ctx.fill()
        for a, b in ((-380, 300), (980, 1460)):
            ctx.move_to(a, 1010); ctx.curve_to(a + 120, 1090, b - 120, 1090, b, 1010); src(ctx, '#c62828'); ctx.set_line_width(12); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, '#b0bec5', '#90a4ae')
        for r in range(10):
            for c in range(-5, 16):
                if (r + c) % 2: ctx.rectangle(c * 110, FLOOR_Y + r * 110, 110, 110); src(ctx, '#cfd8dc'); ctx.fill()
    elif name == 'dining_room':   # family holiday dinner: striped wallpaper, a snowy window, garland, candles, a long laden table
        vgrad(ctx, Y0, FLOOR_Y, '#7b1f2a', '#a33a3f')
        for k in range(-6, 16): ctx.rectangle(k * 120, Y0, 40, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.06); ctx.fill()
        for wx in (-200, 980):
            rrect(ctx, wx, 120, 300, 420, 14); fs(ctx, '#1a237e', '#f5f5f5', 14)
            ctx.move_to(wx + 150, 120); ctx.line_to(wx + 150, 540); ctx.move_to(wx, 330); ctx.line_to(wx + 300, 330); src(ctx, '#f5f5f5'); ctx.set_line_width(10); ctx.stroke()
            for i in range(14):
                sx = wx + 20 + (i * 53) % 260; sy = 140 + ((i * 97 + t * 60) % 380); ctx.arc(sx, sy, 5, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        for i in range(30):   # garland swags
            gx = -480 + i * 72; gy = 40 + 40 * abs(math.sin(i * 0.5))
            ellipse(ctx, gx, gy, 46, 26); src(ctx, '#2e7d32'); ctx.fill()
            if i % 3 == 0: ctx.arc(gx, gy + 20, 12, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill(); glow(ctx, gx, gy + 20, 50, (1, 0.9, 0.5), 0.25 + 0.1 * math.sin(t * 2 + i))
        ctx.rectangle(X0, 760, X1 - X0, 40); src(ctx, '#fafafa'); ctx.fill()   # tablecloth edge (table behind the cast)
        ctx.rectangle(X0, 800, X1 - X0, 300); src(ctx, '#f5f5f5'); ctx.fill(); ctx.rectangle(X0, 1100, X1 - X0, 150); src(ctx, '#4e342e'); ctx.fill()
        for k, dx in enumerate(range(-420, 1560, 260)):
            ellipse(ctx, dx, 760, 90, 22); fs(ctx, '#ffffff', '#9e9e9e', 3)
            if k % 2: ellipse(ctx, dx, 735, 55, 35); src(ctx, '#e0a040'); ctx.fill()   # roast potatoes / pies
            else: ellipse(ctx, dx, 740, 50, 22); src(ctx, '#66bb6a'); ctx.fill()
        for cx in (-290, 250, 830, 1350):   # candles
            rrect(ctx, cx - 14, 620, 28, 130, 6); src(ctx, '#fff8e1'); ctx.fill()
            ellipse(ctx, cx, 600 + 3 * math.sin(t * 9 + cx), 12, 22); src(ctx, '#ffb300'); ctx.fill(); glow(ctx, cx, 600, 90, (1, 0.8, 0.4), 0.35)
        vgrad(ctx, FLOOR_Y, Y1, '#6d4c41', '#4e342e')
        for x in range(-500, 1600, 200): ctx.rectangle(x, FLOOR_Y, 5, Y1 - FLOOR_Y); src(ctx, '#3e2723', 0.4); ctx.fill()
    elif name == 'appliance_store':   # bright appliance store: fridges and washers in rows, glowing screens, a spot-lit display platform
        vgrad(ctx, Y0, FLOOR_Y, '#e3f2fd', '#ffffff')
        for i in range(10):
            rrect(ctx, -460 + i * 220, -260, 150, 24, 10); src(ctx, '#ffffff'); ctx.fill(); glow(ctx, -385 + i * 220, -240, 180, (1, 1, 1), 0.25)
        for k, x in enumerate(range(-480, 1580, 190)):   # back row: screens on the wall
            rrect(ctx, x, 80, 170, 110, 8); src(ctx, '#212121'); ctx.fill()
            ph = t * 0.7 + k
            ctx.rectangle(x + 10, 90, 150, 90)
            g = cairo.LinearGradient(x, 90, x + 150, 180)
            g.add_color_stop_rgb(0, 0.3 + 0.3 * math.sin(ph), 0.5, 0.9); g.add_color_stop_rgb(1, 0.9, 0.4 + 0.3 * math.cos(ph), 0.6)
            ctx.set_source(g); ctx.fill()
        for k, x in enumerate(range(-480, 1580, 240)):   # fridges and washers
            if k % 2:
                rrect(ctx, x, 380, 200, 600, 22); fs(ctx, '#eceff1', '#90a4ae', 6); ctx.rectangle(x + 10, 600, 180, 6); src(ctx, '#90a4ae'); ctx.fill()
                rrect(ctx, x + 165, 430, 14, 120, 6); src(ctx, '#78909c'); ctx.fill()
            else:
                rrect(ctx, x, 680, 200, 300, 18); fs(ctx, '#fafafa', '#90a4ae', 6)
                ellipse(ctx, x + 100, 840, 70, 70); fs(ctx, '#b3e5fc', '#607d8b', 8)
        ctx.rectangle(X0, 980, X1 - X0, 270); src(ctx, '#cfd8dc'); ctx.fill()   # shelf base
        for k in range(8):   # little price-tag shapes (blank) on the shelf edge
            rrect(ctx, -440 + k * 270, 1010, 80, 46, 6); src(ctx, '#ffeb3b'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#f5f5f5', '#e0e0e0')
        ellipse(ctx, 540, FLOOR_Y + 160, 520, 90); src(ctx, '#ffffff', 0.8); ctx.fill(); glow(ctx, 540, FLOOR_Y + 160, 600, (1, 1, 0.9), 0.15)
    elif name == 'bus_stop':   # winter evening bus stop: glass shelter with a bench, a street lamp, lit windows, light snow
        vgrad(ctx, Y0, FLOOR_Y, '#283593', '#7986cb')
        x = -500
        while x < 1580:   # buildings behind
            w = rng.uniform(220, 340); h = rng.uniform(600, 1100)
            ctx.rectangle(x, FLOOR_Y - h, w - 12, h); src(ctx, rng.choice(['#3949ab', '#303f9f', '#5c6bc0'])); ctx.fill()
            for yy in range(int(FLOOR_Y - h + 40), FLOOR_Y - 260, 110):
                for xx in range(int(x + 20), int(x + w - 70), 90):
                    rrect(ctx, xx, yy, 50, 62, 4); src(ctx, '#ffe082' if rng.random() < 0.55 else '#1a237e'); ctx.fill()
            x += w
        ctx.rectangle(-60, 560, 1200, 30); src(ctx, '#455a64'); ctx.fill()   # shelter roof
        for px in (-40, 1100): ctx.rectangle(px, 590, 24, 660); src(ctx, '#607d8b'); ctx.fill()
        ctx.rectangle(-16, 600, 1116, 400); src(ctx, '#b3e5fc', 0.18); ctx.fill()   # glass
        rrect(ctx, 150, 1000, 760, 40, 10); fs(ctx, '#8d6e63', lw=5)   # bench (behind the cast)
        for lx in (190, 850): ctx.rectangle(lx, 1040, 22, 210); src(ctx, '#5d4037'); ctx.fill()
        ctx.rectangle(1380, 300, 24, 950); src(ctx, '#263238'); ctx.fill()   # street lamp
        rrect(ctx, 1340, 260, 104, 60, 14); src(ctx, '#263238'); ctx.fill(); glow(ctx, 1392, 330, 300, (1, 0.9, 0.6), 0.35)
        rrect(ctx, -380, 420, 60, 60, 30); src(ctx, '#ffffff'); ctx.fill()   # round stop sign, a bus icon shape (no lettering)
        rrect(ctx, -365, 438, 30, 22, 5); src(ctx, '#1e88e5'); ctx.fill(); ctx.rectangle(-353, 480, 8, 770); src(ctx, '#90a4ae'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#90a4ae')
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, 30); src(ctx, '#eceff1'); ctx.fill()
        for i in range(90):
            sx = (rng.uniform(X0, X1) + 30 * math.sin(t + i)); sy = (rng.uniform(Y0, FLOOR_Y) + t * 80 * rng.uniform(0.6, 1.2)) % (FLOOR_Y - Y0) + Y0
            ctx.arc(sx, sy, rng.uniform(3, 7), 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name == 'break_room':   # office break room in December: coffee counter, vending machine, notice board with blank notes, tinsel
        vgrad(ctx, Y0, FLOOR_Y, '#ffe0b2', '#fff3e0')
        for i in range(9): rrect(ctx, -470 + i * 240, -270, 170, 26, 10); src(ctx, '#ffffff'); ctx.fill(); glow(ctx, -385 + i * 240, -245, 190, (1, 1, 0.9), 0.2)
        ctx.save(); ctx.translate(320, 430)
        rrect(ctx, 330, 40, 420, 270, 14); fs(ctx, '#c49a6c', '#6d4c41', 12)   # cork board, blank coloured notes
        for k in range(8):
            ctx.save(); ctx.translate(390 + (k % 4) * 100, 110 + (k // 4) * 120); ctx.rotate(0.1 * math.sin(k * 2.3))
            ctx.rectangle(-34, -34, 68, 68); src(ctx, ['#ffeb3b', '#80deea', '#f48fb1', '#a5d6a7'][(k * 3) % 4]); ctx.fill()
            ctx.arc(0, -28, 7, 0, 6.3); src(ctx, '#d32f2f'); ctx.fill(); ctx.restore()
        ctx.restore()
        rrect(ctx, 1130, 300, 320, 950, 20); fs(ctx, '#1565c0', lw=7)   # vending machine
        rrect(ctx, 1160, 340, 200, 640, 10); src(ctx, '#e3f2fd'); ctx.fill()
        for r_ in range(5):
            for c_ in range(3): rrect(ctx, 1176 + c_ * 62, 370 + r_ * 122, 46, 74, 8); src(ctx, ['#ef5350', '#ffca28', '#66bb6a', '#ab47bc', '#ff7043'][(r_ * 2 + c_) % 5]); ctx.fill()
            ctx.rectangle(1160, 452 + r_ * 122, 200, 8); src(ctx, '#90caf9'); ctx.fill()
        rrect(ctx, 1380, 420, 44, 120, 8); src(ctx, '#0d47a1'); ctx.fill(); rrect(ctx, 1190, 1050, 200, 90, 10); src(ctx, '#0a2d5e'); ctx.fill()
        rrect(ctx, X0, 860, 1400, 40, 6); fs(ctx, '#8d6e63', lw=5); ctx.rectangle(X0, 900, 1390, 350); src(ctx, '#4db6ac'); ctx.fill()   # counter
        for i in range(7): rrect(ctx, -480 + i * 195, 930, 175, 290, 10); fs(ctx, '#80cbc4', '#00695c', 5); ctx.arc(-330 + i * 195, 1060, 10, 0, 6.3); src(ctx, '#00695c'); ctx.fill()
        rrect(ctx, -330, 620, 190, 240, 18); fs(ctx, '#37474f', lw=6); rrect(ctx, -300, 740, 130, 100, 14); src(ctx, '#6d4c41'); ctx.fill()   # coffee machine
        for k in range(3):
            yy = 600 - ((t * 60 + k * 40) % 120); ellipse(ctx, -235 + 14 * math.sin(t * 2 + k), yy, 16, 22); src(ctx, '#ffffff', 0.35 * (1 - (600 - yy) / 130)); ctx.fill()
        for k, cx in enumerate((-80, -20, 40)): rrect(ctx, cx, 800, 46, 60, 8); fs(ctx, ['#e53935', '#fdd835', '#43a047'][k], lw=4)
        for i in range(24):   # tinsel
            gx = -480 + i * 90; ellipse(ctx, gx, -60 + 40 * abs(math.sin(i * 0.6)), 52, 18, 0.2 * math.sin(i)); src(ctx, ['#c62828', '#2e7d32', '#fbc02d'][i % 3]); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#b0bec5', '#78909c')
        for x in range(-500, 1600, 160):
            for j, y in enumerate(range(FLOOR_Y, int(Y1), 110)):
                if (x // 160 + j) % 2: ctx.rectangle(x, y, 160, 110); src(ctx, '#cfd8dc', 0.6); ctx.fill()
    elif name == 'quiet_flat':   # a very quiet evening apartment: big night window, one armchair, one lamp, a ticking wall clock, a sleeping cat
        vgrad(ctx, Y0, FLOOR_Y, '#3b3a66', '#5c5a8f')
        ctx.save(); ctx.translate(554, 422); ctx.scale(0.8, 0.8)
        rrect(ctx, 270, 60, 540, 470, 12); src(ctx, '#cfd8dc'); ctx.fill(); ctx.rectangle(290, 80, 500, 430); src(ctx, '#0d1440'); ctx.fill()
        for k in range(9):
            h = rng.uniform(120, 330); bx = 290 + k * 56; ctx.rectangle(bx, 510 - h, 50, h); src(ctx, '#1a237e'); ctx.fill()
            for q in range(int(h // 45)):
                if rng.random() < 0.6: ctx.rectangle(bx + 10 + 18 * (q % 2), 520 - h + q * 45, 12, 18); src(ctx, '#ffe082'); ctx.fill()
        ctx.arc(700, 160, 36, 0, 6.3); src(ctx, '#fff8e1'); ctx.fill(); ctx.rectangle(534, 80, 12, 430); src(ctx, '#cfd8dc'); ctx.fill()
        ctx.restore(); ctx.save(); ctx.translate(130, 350)
        ctx.arc(60, 220, 90, 0, 6.3); fs(ctx, '#fafafa', '#6d4c41', 14)   # clock: hands only, no numerals
        for k in range(12): a = k * math.pi / 6; ctx.arc(60 + 70 * math.cos(a), 220 + 70 * math.sin(a), 5, 0, 6.3); src(ctx, '#37474f'); ctx.fill()
        for a, L, w in ((math.floor(t * 2) / 2 * 0.1047, 66, 4), (0.0, 62, 8), (4.19, 42, 11)): ctx.move_to(60, 220); ctx.line_to(60 + L * math.sin(a), 220 - L * math.cos(a)); src(ctx, '#37474f'); ctx.set_line_width(w); ctx.stroke()
        ctx.restore()
        rrect(ctx, -420, 600, 430, 420, 80); fs(ctx, '#00897b', lw=8); rrect(ctx, -400, 830, 390, 260, 50); fs(ctx, '#26a69a', lw=8)   # armchair
        for ax in (-450, -50): rrect(ctx, ax, 780, 100, 340, 46); fs(ctx, '#00796b', lw=8)
        for lx in (-400, -40): ctx.rectangle(lx, 1110, 26, 140); src(ctx, '#4e342e'); ctx.fill()
        ellipse(ctx, -205, 815 + 3 * math.sin(t * 1.6), 110, 46 + 3 * math.sin(t * 1.6)); fs(ctx, '#ffb74d', lw=6)   # the cat, asleep
        ctx.arc(-300, 800, 42, 0, 6.3); fs(ctx, '#ffb74d', lw=6)
        for s_ in (-1, 1):
            ctx.move_to(-300 + s_ * 34, 780); ctx.line_to(-300 + s_ * 34, 735); ctx.line_to(-300 + s_ * 8, 764); ctx.close_path(); fs(ctx, '#ffb74d', lw=5)
            ctx.arc(-300 + s_ * 15, 800, 9, 0.2, 2.9); src(ctx, '#4e342e'); ctx.set_line_width(4); ctx.stroke()
        ctx.save(); ctx.translate(72, 120); ctx.scale(1, 0.9)
        ctx.rectangle(1190, 470, 16, 770); src(ctx, '#bcaaa4'); ctx.fill(); ellipse(ctx, 1198, 1240, 80, 18); fs(ctx, '#8d6e63', lw=5)   # floor lamp
        ctx.move_to(1110, 480); ctx.line_to(1286, 480); ctx.line_to(1250, 330); ctx.line_to(1146, 330); ctx.close_path(); fs(ctx, '#ffe082', lw=6); glow(ctx, 1198, 480, 480, (1, 0.8, 0.45), 0.4)
        ctx.restore()
        rrect(ctx, 1330, 640, 220, 610, 12); fs(ctx, '#6d4c41', lw=6)   # a bookcase with three books
        for k in range(4): ctx.rectangle(1344, 780 + k * 120, 192, 12); src(ctx, '#4e342e'); ctx.fill()
        for k in range(3): ctx.rectangle(1356 + k * 34, 690, 28, 90); src(ctx, ['#ef5350', '#42a5f5', '#ffca28'][k]); ctx.fill()
        floor_boards(ctx, '#6d5078', '#4a3656')
        ellipse(ctx, 540, FLOOR_Y + 330, 720, 150); src(ctx, '#8e6bb0', 0.8); ctx.fill()
    elif name == 'bowling':   # bowling alley party: lanes with pins, rolling balls, disco lights, and the rest of the office cheering at the back
        vgrad(ctx, Y0, FLOOR_Y, '#2a0f4f', '#6a1b9a')
        for k in range(6):   # sweeping lights
            a = 0.5 * math.sin(t * 1.4 + k * 1.1); lx = -400 + k * 380
            ctx.move_to(lx, -300); ctx.line_to(lx + 900 * math.sin(a) - 150, 1000); ctx.line_to(lx + 900 * math.sin(a) + 150, 1000); ctx.close_path()
            src(ctx, ['#ff4081', '#40c4ff', '#ffd740', '#69f0ae', '#e040fb', '#ffab40'][k], 0.13); ctx.fill()
        rrect(ctx, X0, 330, X1 - X0, 130, 0); src(ctx, '#ff7043'); ctx.fill()   # masking board with pin shapes and stars
        for k in range(13):
            cx = -440 + k * 165; ellipse(ctx, cx, 410, 20, 34); src(ctx, '#ffffff'); ctx.fill(); ellipse(ctx, cx, 368, 11, 17); src(ctx, '#ffffff'); ctx.fill(); ctx.rectangle(cx - 12, 380, 24, 7); src(ctx, '#d32f2f'); ctx.fill()
        ctx.rectangle(X0, 460, X1 - X0, 160); src(ctx, '#120826'); ctx.fill()
        for k in range(7):   # lanes narrowing towards the pins, a ball rolling down every other lane
            x0 = -460 + k * 290; cx = x0 + 130
            ctx.move_to(cx - 70, 620); ctx.line_to(cx + 70, 620); ctx.line_to(cx + 135, FLOOR_Y); ctx.line_to(cx - 135, FLOOR_Y); ctx.close_path(); fs(ctx, '#e0a96d', '#5d4037', 6)
            ph = (t * 0.35 + k * 0.37) % 1.0; hit = ph > 0.8
            for q, (dx, dy) in enumerate(((-45, 0), (-15, 0), (15, 0), (45, 0), (-30, 14), (0, 14), (30, 14), (-15, 28), (15, 28), (0, 42))):
                ctx.save(); ctx.translate(cx + dx, 590 + dy); ctx.rotate((ph - 0.8) * 8 * (1 if q % 2 else -1) if hit else 0)
                ellipse(ctx, 0, -20, 11, 22); src(ctx, '#ffffff'); ctx.fill(); ellipse(ctx, 0, -48, 7, 11); src(ctx, '#ffffff'); ctx.fill(); ctx.restore()
            if ph < 0.8:
                u = ph / 0.8; ctx.arc(cx, 1180 - 560 * u, 40 - 20 * u, 0, 6.3); fs(ctx, ['#e53935', '#1e88e5', '#43a047', '#fdd835'][k % 4], lw=4)
        ctx.save(); ctx.translate(0, 510)
        ctx.move_to(540, -300); ctx.line_to(540, -60); src(ctx, '#b0bec5'); ctx.set_line_width(6); ctx.stroke()
        ctx.arc(540, 20, 90, 0, 6.3); fs(ctx, '#cfd8dc', '#78909c', 5)   # mirror ball
        for i in range(6):
            for j in range(6):
                px = 540 - 62 + i * 25; py = 20 - 62 + j * 25
                if (px - 540) ** 2 + (py - 20) ** 2 < 74 ** 2: ctx.rectangle(px - 10, py - 10, 20, 20); src(ctx, ['#ffffff', '#90caf9', '#f48fb1', '#fff59d'][(i * 3 + j + int(t * 6)) % 4]); ctx.fill()
        glow(ctx, 540, 20, 320, (1, 0.9, 1), 0.3)
        ctx.restore()
        for k in range(8):   # the rest of the office, dancing and cheering along the back (small background people)
            px = (-440, -250, -60, 140, 400, 680, 1180, 1420)[k]; hop = 26 * abs(math.sin(t * 6 + k * 0.9)); sk = ['#8d5524', '#f1c27d', '#c68642', '#ffdbac', '#e0ac69', '#6b4226'][k % 6]
            ctx.save(); ctx.translate(px, 900 - hop)
            for s_ in (-1, 1): ctx.move_to(s_ * 34, 20); ctx.line_to(s_ * 78, -60 - 20 * math.sin(t * 6 + k + s_)); src(ctx, sk); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            rrect(ctx, -46, 0, 92, 150, 34); fs(ctx, ['#29b6f6', '#ffee58', '#ef5350', '#66bb6a', '#ffa726', '#ab47bc', '#26c6da', '#ec407a'][k], lw=5)
            for s_ in (-1, 1): rrect(ctx, s_ * 22 - 14, 140, 28, 110, 12); fs(ctx, '#37474f', lw=4)
            ctx.arc(0, -46, 50, 0, 6.3); fs(ctx, sk, lw=5)
            ctx.arc(0, -56, 50, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); fs(ctx, ['#3e2723', '#212121', '#bf360c', '#f9a825'][k % 4], lw=4)
            for s_ in (-1, 1): ctx.arc(s_ * 17, -42, 6, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
            ctx.arc(0, -26, 17, 0.1, 3.04); ctx.close_path(); src(ctx, '#7b1fa2' if k % 2 else '#b71c1c'); ctx.fill(); ctx.restore()
        vgrad(ctx, FLOOR_Y, Y1, '#512da8', '#311b92')
        for k in range(10): ellipse(ctx, (k * 271 + t * 70) % 2080 - 500, FLOOR_Y + 90 + (k * 137) % 620, 80, 26); src(ctx, ['#ff80ab', '#80d8ff', '#ffe57f'][k % 3], 0.22); ctx.fill()
    elif name == 'trattoria':   # candle-lit restaurant: brick wall, round tables with checked cloths, hanging bulbs, shelf of bottles
        vgrad(ctx, Y0, FLOOR_Y, '#a1442f', '#c8664a')
        for r_ in range(24):
            for c_ in range(16):
                if rng.random() < 0.35: rrect(ctx, -500 + c_ * 135 + (r_ % 2) * 66, -290 + r_ * 64, 120, 50, 6); src(ctx, rng.choice(['#8f3a27', '#d97b5c', '#b5523a'])); ctx.fill()
        for yy in (250, 480):   # shelf with bottles and jars
            ctx.rectangle(-460, yy, 420, 18); src(ctx, '#4e342e'); ctx.fill()
            for k in range(7): rrect(ctx, -440 + k * 58, yy - 120, 34, 120, 12); fs(ctx, ['#2e7d32', '#6a1b9a', '#f9a825', '#1b5e20'][(k + yy) % 4], lw=4); rrect(ctx, -431 + k * 58, yy - 155, 16, 40, 5); src(ctx, '#3e2723'); ctx.fill()
        rrect(ctx, 330, 130, 420, 520, 200); fs(ctx, '#ffe0b2', '#5d4037', 16)   # kitchen arch with a warm oven
        rrect(ctx, 400, 360, 280, 250, 120); src(ctx, '#3e2723'); ctx.fill()
        for k in range(5): ellipse(ctx, 450 + k * 46, 580 - 10 * abs(math.sin(t * 7 + k)), 26, 46 + 12 * math.sin(t * 8 + k * 2)); src(ctx, ['#ff7043', '#ffca28', '#ff5722'][k % 3]); ctx.fill()
        glow(ctx, 540, 520, 360, (1, 0.6, 0.25), 0.35)
        rrect(ctx, 1080, 170, 400, 300, 14); fs(ctx, '#795548', lw=10); rrect(ctx, 1104, 194, 352, 252, 6); src(ctx, '#81d4fa'); ctx.fill()   # painting: hills and sun
        ctx.arc(1380, 260, 34, 0, 6.3); src(ctx, '#ffee58'); ctx.fill()
        ctx.save(); ctx.rectangle(1104, 194, 352, 252); ctx.clip(); ellipse(ctx, 1190, 460, 190, 120); src(ctx, '#66bb6a'); ctx.fill(); ellipse(ctx, 1390, 480, 170, 130); src(ctx, '#43a047'); ctx.fill(); ctx.restore()
        for k, lx in enumerate(range(-380, 1560, 310)):
            ctx.move_to(lx, -300); ctx.line_to(lx, -40 + 30 * (k % 2)); src(ctx, '#212121'); ctx.set_line_width(5); ctx.stroke()
            ctx.arc(lx, -10 + 30 * (k % 2), 30, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, lx, -10 + 30 * (k % 2), 220, (1, 0.85, 0.5), 0.35)
        for tx in (-260, 540, 1340):   # tables
            ctx.rectangle(tx - 16, 960, 32, 290); src(ctx, '#3e2723'); ctx.fill()
            ctx.save(); rrect(ctx, tx - 190, 860, 380, 150, 30); ctx.clip()
            for i in range(10):
                for j in range(4): ctx.rectangle(tx - 190 + i * 38, 860 + j * 38, 38, 38); src(ctx, '#e53935' if (i + j) % 2 else '#ffffff'); ctx.fill()
            ctx.restore(); ellipse(ctx, tx, 862, 192, 30); fs(ctx, '#ffffff', '#b71c1c', 5)
            rrect(ctx, tx - 12, 770, 24, 84, 6); src(ctx, '#fff8e1'); ctx.fill(); ellipse(ctx, tx, 752 + 3 * math.sin(t * 9 + tx), 10, 19); src(ctx, '#ffb300'); ctx.fill(); glow(ctx, tx, 752, 130, (1, 0.8, 0.4), 0.4)
        floor_boards(ctx, '#8d5a3b', '#5d3a26')
    elif name == 'noodle_bar':   # bright noodle bar: teal tiles, steaming pots, stools, paper lamps and flags (plain)
        vgrad(ctx, Y0, FLOOR_Y, '#00acc1', '#80deea')
        for r_ in range(11):
            for c_ in range(20): rrect(ctx, -496 + c_ * 104, -290 + r_ * 104, 96, 96, 8); src(ctx, '#ffffff', 0.10 + 0.08 * ((r_ * 7 + c_ * 3) % 4)); ctx.fill()
        for k, lx in enumerate(range(-400, 1580, 235)):   # round paper lamps
            sw = 10 * math.sin(t * 1.3 + k); ctx.move_to(lx, -300); ctx.line_to(lx + sw, -70); src(ctx, '#37474f'); ctx.set_line_width(4); ctx.stroke()
            ellipse(ctx, lx + sw, 0, 70, 62); fs(ctx, ['#ffca28', '#ff7043', '#ec407a'][k % 3], lw=5); glow(ctx, lx + sw, 0, 200, (1, 0.85, 0.6), 0.3)
        rrect(ctx, -460, 230, 2000, 26, 6); src(ctx, '#5d4037'); ctx.fill()   # shelf of bowls
        for k in range(19):
            bx = -430 + k * 106; ctx.move_to(bx - 40, 176); ctx.line_to(bx + 40, 176); ctx.curve_to(bx + 34, 226, bx + 20, 230, bx, 230); ctx.curve_to(bx - 20, 230, bx - 34, 226, bx - 40, 176); fs(ctx, ['#ef5350', '#ffffff', '#5c6bc0', '#ffee58'][k % 4], lw=4)
        for k, px in enumerate((-330, 540, 1390)):   # steaming pots
            rrect(ctx, px - 130, 620, 260, 190, 26); fs(ctx, '#b0bec5', lw=7); ellipse(ctx, px, 622, 134, 26); fs(ctx, '#eceff1', lw=6)
            for q in range(5):
                u = (t * 0.4 + q * 0.2 + k * 0.1) % 1; ellipse(ctx, px - 60 + q * 30 + 20 * math.sin(t * 2 + q), 590 - 260 * u, 26 + 34 * u, 30 + 26 * u); src(ctx, '#ffffff', 0.45 * (1 - u)); ctx.fill()
        rrect(ctx, X0, 800, X1 - X0, 60, 6); fs(ctx, '#ffb74d', '#6d4c41', 7); ctx.rectangle(X0, 860, X1 - X0, 390); src(ctx, '#d84315'); ctx.fill()
        for k in range(22): ctx.rectangle(-490 + k * 96, 880, 10, 360); src(ctx, '#bf360c'); ctx.fill()
        for k, sx in enumerate((-180, 540, 1240)):
            ellipse(ctx, sx, 1010, 84, 24); fs(ctx, '#fdd835', lw=6); ctx.rectangle(sx - 10, 1030, 20, 220); src(ctx, '#455a64'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#b0bec5')
        for x in range(-500, 1600, 130):
            for j, y in enumerate(range(FLOOR_Y, int(Y1), 100)):
                if (x // 130 + j) % 2: ctx.rectangle(x, y, 130, 100); src(ctx, '#37474f', 0.55); ctx.fill()
    elif name in ('loft', 'loft_empty'):   # colourful loft: couch, lamp, rug, TV, plant; 'loft_empty' is the same room after everything was rented out
        full = name == 'loft'; rng = random.Random('loft')
        vgrad(ctx, Y0, FLOOR_Y, *(('#f06292', '#f8bbd0') if full else ('#5d4a78', '#8a7aa6')))
        for k in range(2):   # tall windows
            wx = -420 + k * 1460; rrect(ctx, wx, -120, 340, 640, 10); src(ctx, '#ffffff'); ctx.fill(); ctx.rectangle(wx + 18, -102, 304, 604); src(ctx, '#81d4fa' if full else '#101a4a'); ctx.fill()
            for q in range(1, 4): ctx.rectangle(wx, -120 + q * 160, 340, 10); src(ctx, '#ffffff'); ctx.fill()
            ctx.rectangle(wx + 165, -120, 10, 640); src(ctx, '#ffffff'); ctx.fill()
            if not full: ctx.arc(wx + 250, 10, 34, 0, 6.3); src(ctx, '#fff8e1'); ctx.fill()
        pics = [(150, 60, 190, 150, '#ffca28'), (390, 20, 240, 200, '#26c6da'), (690, 70, 170, 190, '#9ccc65')]
        for px, py, pw, ph, col in pics:
            if full:
                rrect(ctx, px, py, pw, ph, 8); fs(ctx, col, '#ffffff', 12); ellipse(ctx, px + pw / 2, py + ph / 2, pw * 0.25, ph * 0.28); src(ctx, '#ffffff', 0.7); ctx.fill()
            else:   # only a paler patch and a nail where the picture was
                ctx.rectangle(px, py, pw, ph); src(ctx, '#a596c0'); ctx.fill(); ctx.arc(px + pw / 2, py + 12, 7, 0, 6.3); src(ctx, '#263238'); ctx.fill()
        if full:
            ctx.rectangle(-230, 430, 16, 820); src(ctx, '#455a64'); ctx.fill(); ctx.move_to(-320, 470); ctx.line_to(-124, 470); ctx.line_to(-165, 320); ctx.line_to(-280, 320); ctx.close_path(); fs(ctx, '#fff176', lw=6); glow(ctx, -222, 470, 340, (1, 0.9, 0.5), 0.35)
            plant(ctx, 1420, 1190, 1.7)
            for sx, n_ in ((-470, 3),):
                for q in range(n_): rrect(ctx, sx, 900 + q * 110, 170, 14, 4); src(ctx, '#6d4c41'); ctx.fill()
        # the couch (always there, because it is Faye's)
        rrect(ctx, 60, 690, 960, 330, 70); fs(ctx, '#00acc1', lw=9)
        for k in range(3): rrect(ctx, 130 + k * 278, 880, 268, 190, 40); fs(ctx, '#26c6da', lw=7)
        for ax in (10, 950): rrect(ctx, ax, 800, 120, 360, 54); fs(ctx, '#0097a7', lw=9)
        rrect(ctx, 100, 1060, 880, 120, 30); fs(ctx, '#0097a7', lw=8)
        for lx in (110, 940): ctx.rectangle(lx, 1170, 26, 80); src(ctx, '#4e342e'); ctx.fill()
        if full: rrect(ctx, 400, 830, 130, 110, 30); fs(ctx, '#ffee58', lw=6); rrect(ctx, 570, 830, 130, 110, 30); fs(ctx, '#ff7043', lw=6)
        if not full:   # the closed door to Reggie's bedroom
            rrect(ctx, 1130, 560, 300, 690, 10); fs(ctx, '#3e3158', lw=6); rrect(ctx, 1155, 590, 250, 655, 8); fs(ctx, '#7e57c2', lw=5); ctx.arc(1180, 920, 13, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        floor_boards(ctx, *(('#c98f5a', '#8d5a34') if full else ('#6a5560', '#453640')))
        if full: ellipse(ctx, 540, FLOOR_Y + 320, 760, 170); src(ctx, '#ffd54f'); ctx.fill(); ellipse(ctx, 540, FLOOR_Y + 320, 640, 135); src(ctx, '#ab47bc'); ctx.fill(); ellipse(ctx, 540, FLOOR_Y + 320, 480, 95); src(ctx, '#ffd54f'); ctx.fill()
        else: ellipse(ctx, 540, FLOOR_Y + 320, 760, 170); src(ctx, '#7d6672'); ctx.fill()   # a clean patch where the rug was
    elif name == 'rented_bed':   # a bare bedroom at night; the only thing left is the bed, and a moustached man in a nightcap is asleep in it
        vgrad(ctx, Y0, FLOOR_Y, '#283593', '#5c6bc0')
        rrect(ctx, 560, -60, 420, 430, 12); src(ctx, '#eceff1'); ctx.fill(); ctx.rectangle(580, -40, 380, 390); src(ctx, '#0d1440'); ctx.fill()
        ctx.arc(860, 60, 44, 0, 6.3); src(ctx, '#fff8e1'); ctx.fill(); glow(ctx, 860, 60, 260, (0.8, 0.85, 1), 0.3)
        for k in range(9): ctx.arc(600 + (k * 97) % 350, -20 + (k * 61) % 330, 4, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.5 * math.sin(t * 2 + k)); ctx.fill()
        ctx.rectangle(762, -40, 14, 390); ctx.rectangle(580, 150, 380, 12); src(ctx, '#eceff1'); ctx.fill()
        for px, pw in ((-330, 200), (60, 170), (1180, 220)): ctx.rectangle(px, 180, pw, 210); src(ctx, '#7986cb', 0.7); ctx.fill()   # pale patches where pictures were
        vgrad(ctx, FLOOR_Y, Y1, '#5d4a5e', '#3b2f3f'); br = 14 * math.sin(t * 1.8)
        rrect(ctx, 480, 640, 80, 640, 30); fs(ctx, '#6d4c41', lw=9); rrect(ctx, 1400, 900, 60, 380, 24); fs(ctx, '#6d4c41', lw=9)
        rrect(ctx, 540, 1080, 880, 130, 30); fs(ctx, '#fafafa', lw=8)
        ellipse(ctx, 1110, 1010, 310, 140 + br); fs(ctx, '#ef6c00', lw=9); rrect(ctx, 790, 1030, 630, 150, 50); fs(ctx, '#fb8c00', lw=9)
        for k in range(4): ctx.arc(880 + k * 150, 1105, 24, 0, 6.3); src(ctx, '#ffe0b2'); ctx.fill()
        rrect(ctx, 560, 960, 270, 140, 56); fs(ctx, '#ffffff', lw=8)
        hy = 900 + br * 0.3; ctx.arc(710, hy, 120, 0, 6.3); fs(ctx, '#e0ac69', lw=9)   # Gary
        for s_ in (-1, 1):
            ctx.arc(710 + s_ * 46, hy - 10, 24, 0.2, 2.9); src(ctx, '#1b1418'); ctx.set_line_width(8); ctx.stroke()
            ellipse(ctx, 710 + s_ * 34, hy + 50, 46, 17, s_ * 0.2); fs(ctx, '#bf360c', lw=6)
        ellipse(ctx, 710, hy + 82, 15 + br * 0.4, 13 + br * 0.5); src(ctx, '#5a1414'); ctx.fill()
        ctx.move_to(592, hy - 50); ctx.curve_to(620, hy - 190, 760, hy - 200, 900, hy - 120); ctx.curve_to(860, hy - 90, 840, hy - 70, 828, hy - 50); ctx.close_path(); fs(ctx, '#26c6da', lw=8)
        rrect(ctx, 580, hy - 76, 260, 44, 22); fs(ctx, '#00838f', lw=7); ctx.arc(908, hy - 112, 28, 0, 6.3); fs(ctx, '#ffee58', lw=6)
    elif name == 'stoop':   # sunny front steps of a brownstone turned into a shop: household things on tables with blank tags
        vgrad(ctx, Y0, FLOOR_Y, '#4fc3f7', '#e1f5fe')
        x = -500
        for k, col in enumerate(('#c0654a', '#8d6e63', '#d98c5f', '#a1584a', '#b07a5a')):
            ctx.rectangle(x, -220 - 30 * (k % 2), 410, 1500); src(ctx, col); ctx.fill(); ctx.rectangle(x, -230 - 30 * (k % 2), 410, 34); src(ctx, shade(col, 0.75)); ctx.fill()
            for yy in (-110, 190, 490):
                for xx in (50, 240):
                    if k == 2 and yy == 490: continue
                    rrect(ctx, x + xx, yy, 120, 190, 8); fs(ctx, '#b3e5fc', '#fff3e0', 9); ctx.rectangle(x + xx + 56, yy, 8, 190); src(ctx, '#fff3e0'); ctx.fill()
            x += 415
        rrect(ctx, 440, 480, 210, 420, 14); fs(ctx, '#00695c', '#fff3e0', 14); ctx.arc(615, 700, 12, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()   # door
        for k in range(5): ctx.rectangle(330 - k * 34, 900 + k * 70, 430 + k * 68, 72); fs(ctx, shade('#d7ccc8', 1.0 - 0.05 * k), '#6d4c41', 5)
        for tx in (-330, 1200):   # tables of rented things
            ctx.rectangle(tx - 190, 960, 420, 30); fs(ctx, '#8d6e63', lw=6)
            for lx in (tx - 170, tx + 185): ctx.rectangle(lx, 990, 24, 260); src(ctx, '#5d4037'); ctx.fill()
        ctx.move_to(-470, 960); ctx.line_to(-380, 960); ctx.line_to(-395, 840); ctx.line_to(-455, 840); ctx.close_path(); fs(ctx, '#e53935', lw=5); rrect(ctx, -468, 690, 86, 150, 14); fs(ctx, '#e1f5fe', lw=5)   # blender
        rrect(ctx, -300, 860, 150, 100, 20); fs(ctx, '#b0bec5', lw=6); rrect(ctx, -270, 830, 40, 40, 6); fs(ctx, '#d7a45c', lw=4); rrect(ctx, -210, 830, 40, 40, 6); fs(ctx, '#d7a45c', lw=4)   # toaster
        ctx.rectangle(1070, 700, 12, 260); src(ctx, '#455a64'); ctx.fill(); ctx.move_to(1010, 740); ctx.line_to(1142, 740); ctx.line_to(1112, 630); ctx.line_to(1040, 630); ctx.close_path(); fs(ctx, '#fff176', lw=5)   # lamp
        rrect(ctx, 1200, 760, 190, 200, 12); fs(ctx, '#212121', lw=6); pul = 8 * abs(math.sin(t * 6))   # speaker
        for yy, r_ in ((815, 26), (895, 44)): ctx.arc(1295, yy, r_ + pul * 0.5, 0, 6.3); fs(ctx, '#607d8b', '#eceff1', 5)
        for px in (-400, -230, 1076, 1330): ctx.save(); ctx.translate(px, 1005); ctx.rotate(0.12 * math.sin(t * 2 + px)); rrect(ctx, -26, 0, 52, 66, 8); fs(ctx, '#ffee58', lw=4); ctx.restore()   # blank tags
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#90a4ae')
        for xb in range(-480, 1600, 260): ctx.rectangle(xb, FLOOR_Y, 6, Y1 - FLOOR_Y); src(ctx, '#607d8b', 0.5); ctx.fill()
    elif name in ('wash_drive', 'wash_drive_rain', 'wash_drive_clean'):   # a suburban driveway with the family car: sunny and soapy, or pouring and muddy, or just after the rain with a rainbow and a gleaming car
        rain = name.endswith('rain'); clean = name.endswith('clean')
        vgrad(ctx, Y0, FLOOR_Y, *(('#607d8b', '#b0bec5') if rain else ('#4fc3f7', '#e1f5fe')))
        for k in range(5):
            cx = -450 + k * 480 + 20 * math.sin(t * 0.3 + k)
            for dx, r in ((0, 60), (70, 80), (145, 55)): ctx.arc(cx + dx, 60 + (k % 2) * 90, r, 0, 6.3); src(ctx, '#78909c' if rain else '#ffffff', 0.95); ctx.fill()
        if clean:
            for k, col in enumerate(('#ef5350', '#ffa726', '#ffee58', '#66bb6a', '#42a5f5', '#ab47bc')): ctx.arc(1180, 1150, 760 - k * 34, math.pi, 2 * math.pi); src(ctx, col, 0.75); ctx.set_line_width(34); ctx.stroke()
        for k in range(12): ctx.arc(-480 + k * 190, 1130, 120, 0, 6.3); src(ctx, ['#558b2f', '#689f38'][k % 2]); ctx.fill()
        rrect(ctx, -300, 480, 620, 780, 8); fs(ctx, '#ffcc80', lw=8)   # house, roof, garage
        ctx.move_to(-380, 490); ctx.line_to(10, 210); ctx.line_to(400, 490); ctx.close_path(); fs(ctx, '#8e3b46', lw=8)
        for wx in (-230, 60): rrect(ctx, wx, 570, 170, 170, 8); fs(ctx, '#81d4fa', '#ffffff', 14); ctx.rectangle(wx + 80, 570, 10, 170); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, -70, 860, 160, 400, 10); fs(ctx, '#00796b', '#ffffff', 12); ctx.arc(64, 1070, 10, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        rrect(ctx, 320, 640, 560, 620, 8); fs(ctx, '#ffe0b2', lw=8); ctx.rectangle(290, 600, 620, 50); fs(ctx, '#8e3b46', lw=8)
        rrect(ctx, 380, 760, 440, 500, 8); fs(ctx, '#eceff1', lw=6)
        for q in range(1, 5): ctx.rectangle(380, 760 + q * 98, 440, 7); src(ctx, '#b0bec5'); ctx.fill()
        ctx.rectangle(1330, 700, 60, 560); src(ctx, '#5d4037'); ctx.fill(); _leaves(ctx, [(1360, 560, 150), (1250, 640, 110), (1470, 640, 120), (1360, 440, 110)], t)
        vgrad(ctx, FLOOR_Y, Y1, *(('#78909c', '#546e7a') if rain else ('#cfd8dc', '#9fb0b8')))
        for xx, w in ((X0, 380), (1290, 300)): ctx.rectangle(xx, FLOOR_Y, w, Y1 - FLOOR_Y); src(ctx, '#7cb342' if not rain else '#558b2f'); ctx.fill()
        _car(ctx, 640, 1330, 1.25, '#e53935', t, suds=not (rain or clean), mud=rain)
        if clean:   # sparkles
            for k in range(9): px = 290 + (k * 173) % 720; py = 950 + (k * 97) % 290; s_ = 34 * abs(math.sin(t * 2.2 + k * 1.3)); ctx.move_to(px - s_, py); ctx.line_to(px + s_, py); ctx.move_to(px, py - s_); ctx.line_to(px, py + s_); src(ctx, '#ffffff'); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        for px, col in ((-60, '#42a5f5'), (1180, '#fdd835')):   # buckets of suds
            ctx.move_to(px - 60, 1260); ctx.line_to(px + 60, 1260); ctx.line_to(px + 46, 1390); ctx.line_to(px - 46, 1390); ctx.close_path(); fs(ctx, col, lw=6)
            for q in range(6): ctx.arc(px - 50 + q * 20, 1252 + 5 * math.sin(t * 3 + q), 20, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        if rain:
            for k in range(14):
                u = (t * 0.9 + k * 0.31) % 1; ellipse(ctx, -420 + (k * 317) % 1900, 1400 + (k * 83) % 700, 20 + 60 * u, 6 + 16 * u); src(ctx, '#e1f5fe', 0.7 * (1 - u)); ctx.set_line_width(5); ctx.stroke()
    elif name == 'wash_street':   # the whole street washing cars: a row of soapy cars, bunting, kids scrubbing, a hose arc
        vgrad(ctx, Y0, FLOOR_Y, '#29b6f6', '#fff9c4')
        ctx.arc(1200, 60, 100, 0, 6.3); src(ctx, '#ffeb3b'); ctx.fill(); glow(ctx, 1200, 60, 420, (1, 0.95, 0.5), 0.4)
        for k, col in enumerate(('#ef9a9a', '#ce93d8', '#80cbc4', '#ffe082', '#9fa8da')):
            x = -500 + k * 420; rrect(ctx, x + 20, 470, 370, 700, 6); fs(ctx, col, lw=7); ctx.move_to(x, 480); ctx.line_to(x + 205, 270); ctx.line_to(x + 410, 480); ctx.close_path(); fs(ctx, shade(col, 0.6), lw=7)
            for wx in (70, 240): rrect(ctx, x + wx, 560, 100, 130, 6); fs(ctx, '#e1f5fe', '#ffffff', 10)
        for i in range(24):
            gx = -490 + i * 90; gy = 400 + 46 * math.sin(i * 0.55); ctx.move_to(gx, gy); ctx.line_to(gx + 70, gy); ctx.line_to(gx + 35, gy + 74 + 6 * math.sin(t * 4 + i)); ctx.close_path(); fs(ctx, ['#ff5252', '#ffd740', '#69f0ae', '#40c4ff'][i % 4], lw=3)
        vgrad(ctx, FLOOR_Y, Y1, '#90a4ae', '#607d8b'); ctx.rectangle(X0, 1130, X1 - X0, 130); src(ctx, '#aed581'); ctx.fill()
        for k in range(9): ctx.rectangle(-480 + k * 240, 1800, 130, 26); src(ctx, '#ffffff', 0.7); ctx.fill()
        for k, (cx, col) in enumerate(((-270, '#ab47bc'), (540, '#ffa726'), (1330, '#26a69a'))): _car(ctx, cx, 1300, 1.0, col, t)
        for k, kx in enumerate((-410, -200, 1400)): _kid(ctx, kx, 1300, t, k)
        for q in range(26):   # hose water
            u = (q / 26 + t * 0.9) % 1; ctx.arc(960 - 620 * u, 900 - 900 * u * (1 - u) + 120 * u, 12, 0, 6.3); src(ctx, '#e1f5fe', 0.9); ctx.fill()
    elif name == 'branch':   # up in the big oak: a fat branch to stand on, the treehouse above, a rope ladder
        vgrad(ctx, Y0, Y1, '#81d4fa', '#dcedc8')
        for k in range(46): ctx.arc(-500 + (k * 233) % 2100, -260 + (k * 157) % 1500, 90 + (k * 37) % 80, 0, 6.3); src(ctx, ['#9ccc65', '#aed581', '#8bc34a'][k % 3], 0.75); ctx.fill()
        ctx.move_to(1080, Y1); ctx.curve_to(1130, 1500, 1100, 800, 1060, Y0); ctx.line_to(1400, Y0); ctx.curve_to(1380, 800, 1400, 1500, 1500, Y1); ctx.close_path(); fs(ctx, '#795548', lw=9)
        for k in range(9): ctx.move_to(1150 + (k * 47) % 200, -200 + k * 270); ctx.curve_to(1140 + (k * 47) % 200, -100 + k * 270, 1170 + (k * 47) % 200, -60 + k * 270, 1150 + (k * 47) % 200, 20 + k * 270); src(ctx, '#5d4037'); ctx.set_line_width(8); ctx.stroke()
        rrect(ctx, 300, 440, 660, 360, 10); fs(ctx, '#d7a45c', lw=8)   # treehouse
        for q in range(1, 6): ctx.rectangle(300, 440 + q * 60, 660, 5); src(ctx, '#8d5a34'); ctx.fill()
        ctx.move_to(250, 450); ctx.line_to(630, 300); ctx.line_to(1010, 450); ctx.close_path(); fs(ctx, '#c62828', lw=8)
        rrect(ctx, 400, 540, 170, 260, 10); fs(ctx, '#5d4037', lw=7); rrect(ctx, 680, 560, 190, 140, 8); fs(ctx, '#fff59d', '#ffffff', 10)
        ctx.rectangle(250, 800, 900, 40); fs(ctx, '#8d5a34', lw=7)
        sw = 8 * math.sin(t * 1.5)
        for lx in (430, 540): ctx.move_to(lx, 840); ctx.line_to(lx + sw, 1300); src(ctx, '#ffcc80'); ctx.set_line_width(10); ctx.stroke()
        for q in range(6): ctx.move_to(430 + sw * q / 6, 890 + q * 75); ctx.line_to(540 + sw * q / 6, 890 + q * 75); src(ctx, '#8d5a34'); ctx.set_line_width(16); ctx.stroke()
        ctx.move_to(1300, 1320); ctx.curve_to(800, 1240, 100, 1300, X0, 1400); ctx.line_to(X0, 1800); ctx.curve_to(100, 1860, 900, 1840, 1400, 1980); ctx.close_path(); fs(ctx, '#8d6e63', lw=9)
        for k in range(7): ctx.move_to(-420 + k * 240, 1440 + 20 * math.sin(k)); ctx.curve_to(-340 + k * 240, 1425, -300 + k * 240, 1470, -230 + k * 240, 1450); src(ctx, '#6d4c41'); ctx.set_line_width(8); ctx.stroke()
        by = 1010 + 6 * math.sin(t * 5); ellipse(ctx, -230, by, 62, 46); fs(ctx, '#ef5350', lw=6); ctx.arc(-180, by - 44, 32, 0, 6.3); fs(ctx, '#ef5350', lw=6); ctx.arc(-170, by - 50, 7, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()   # an unimpressed bird
        ctx.move_to(-150, by - 50); ctx.line_to(-118, by - 40); ctx.line_to(-150, by - 30); ctx.close_path(); fs(ctx, '#ffca28', lw=4); ctx.move_to(X0, 1070); ctx.line_to(-60, 1062); src(ctx, '#795548'); ctx.set_line_width(26); ctx.stroke()
        _leaves(ctx, [(-440, 440, 120), (-330, 380, 130), (-200, 430, 90), (1500, 560, 140), (1420, 440, 120), (-460, 2000, 170), (-250, 2080, 190), (0, 2120, 190), (300, 2150, 200), (620, 2160, 200), (930, 2170, 190), (1500, 2130, 200)], t)
    elif name == 'treehouse':   # the boss's office inside the treehouse: plank walls, crate desk with a bell, piggy banks, a chart of stars
        vgrad(ctx, Y0, FLOOR_Y, '#c98f5a', '#e0b07a')
        for k in range(17): ctx.rectangle(X0, -290 + k * 92, X1 - X0, 6); src(ctx, '#8d5a34'); ctx.fill()
        for k in range(26): ctx.arc(-480 + (k * 331) % 2050, -240 + (k * 92) % 1460, 6, 0, 6.3); src(ctx, '#6d4c41'); ctx.fill()
        rrect(ctx, 330, 440, 420, 360, 12); src(ctx, '#ffffff'); ctx.fill(); ctx.rectangle(354, 464, 372, 312); src(ctx, '#81d4fa'); ctx.fill()   # window full of leaves
        ctx.save(); ctx.rectangle(354, 464, 372, 312); ctx.clip(); _leaves(ctx, [(380, 760, 90), (500, 800, 90), (640, 770, 100), (730, 640, 70), (350, 560, 60)], t); ctx.restore(); ctx.rectangle(532, 440, 14, 360); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, 850, 470, 330, 320, 8); fs(ctx, '#fffde7', '#5d4037', 10)   # a chore chart: blank rows with stars
        for r_ in range(4):
            ctx.arc(895, 520 + r_ * 72, 20, 0, 6.3); src(ctx, ['#ef5350', '#42a5f5', '#66bb6a', '#ab47bc'][r_]); ctx.fill()
            for c_ in range(r_ + 1 if r_ < 3 else 4):
                cx, cy = 950 + c_ * 56, 520 + r_ * 72
                for q in range(10): a = -math.pi / 2 + q * math.pi / 5; rr = 22 if q % 2 == 0 else 10; (ctx.move_to if q == 0 else ctx.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
                ctx.close_path(); src(ctx, '#ffb300'); ctx.fill()
        for yy in (640, 860):
            ctx.rectangle(-330, yy, 560, 22); fs(ctx, '#8d5a34', lw=5)
        for k, col in enumerate(('#f48fb1', '#ce93d8', '#f48fb1')):   # piggy banks
            px = -240 + k * 190; ellipse(ctx, px, 580, 72, 54); fs(ctx, col, lw=6); ellipse(ctx, px + 70, 580, 20, 24); fs(ctx, shade(col, 0.85), lw=5); ctx.arc(px + 40, 562, 7, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
            rrect(ctx, px - 22, 524, 44, 9, 4); src(ctx, '#1b1418'); ctx.fill()
            for s_ in (-34, 34): rrect(ctx, px + s_ - 12, 618, 24, 26, 6); fs(ctx, col, lw=4)
        for k in range(5): rrect(ctx, -300 + k * 100, 800 - 20 * (k % 2), 70, 60 + 20 * (k % 2), 8); fs(ctx, ['#ffee58', '#4fc3f7', '#ff8a65', '#aed581', '#ba68c8'][k], lw=5)   # sponges
        rrect(ctx, 250, 960, 580, 46, 10); fs(ctx, '#a1683a', lw=8)   # crate desk, bell, lemonade
        for dx in (270, 590): rrect(ctx, dx, 1006, 220, 250, 8); fs(ctx, '#d7a45c', lw=7); [(ctx.rectangle(dx, 1060 + q * 64, 220, 7), src(ctx, '#8d5a34'), ctx.fill()) for q in range(3)]
        ctx.arc(700, 950, 48, math.pi, 2 * math.pi); ctx.close_path(); fs(ctx, '#ffd54f', lw=6); ctx.arc(700, 898, 10, 0, 6.3); fs(ctx, '#ffd54f', lw=4)
        rrect(ctx, 340, 870, 66, 90, 10); fs(ctx, '#fff59d', lw=6); ctx.move_to(380, 870); ctx.line_to(410, 810); src(ctx, '#e53935'); ctx.set_line_width(9); ctx.stroke()
        rrect(ctx, 1290, 520, 250, 740, 20); fs(ctx, '#795548', lw=8); _leaves(ctx, [(1300, 500, 80), (1420, 460, 100), (1530, 520, 80)], t)   # the trunk comes through the wall
        _string_lights(ctx, t, 430, 16)
        floor_boards(ctx, '#b9794a', '#7d4f2c')
    elif name in ('flat_kitchen', 'flat_kitchen_full'):   # a small city kitchen high up; '_full' is the same kitchen after the deliveries: boxes, gnome, rope, two kayaks
        full = name.endswith('full'); rng = random.Random('flat')
        vgrad(ctx, Y0, FLOOR_Y, '#ffd54f', '#fff3c4')
        for r_ in range(6):
            for c_ in range(21): rrect(ctx, -498 + c_ * 100, 560 + r_ * 70, 92, 62, 6); src(ctx, ['#ffffff', '#b2ebf2'][(r_ + c_) % 2], 0.9); ctx.fill()
        rrect(ctx, 330, -60, 470, 520, 10); src(ctx, '#ffffff'); ctx.fill(); ctx.rectangle(354, -36, 422, 472); src(ctx, '#90caf9'); ctx.fill()   # window: rooftops far below
        for k in range(6): h = rng.uniform(60, 200); ctx.rectangle(354 + k * 71, 436 - h, 66, h); src(ctx, ['#5c6bc0', '#7986cb', '#3f51b5'][k % 3]); ctx.fill()
        ctx.rectangle(558, -60, 14, 520); src(ctx, '#ffffff'); ctx.fill()
        for k in range(3): rrect(ctx, -470 + k * 250, 60, 230, 380, 12); fs(ctx, '#26a69a', lw=7); ctx.arc(-290 + k * 250, 380, 11, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        for k in range(2): rrect(ctx, 860 + k * 250, 60, 230, 380, 12); fs(ctx, '#26a69a', lw=7); ctx.arc(900 + k * 250, 380, 11, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        ctx.rectangle(X0, 900, X1 - X0, 40); fs(ctx, '#8d6e63', lw=6); ctx.rectangle(X0, 940, X1 - X0, 310); src(ctx, '#00897b'); ctx.fill()
        for k in range(9): rrect(ctx, -480 + k * 230, 965, 205, 270, 10); fs(ctx, '#26a69a', '#00695c', 6); rrect(ctx, -420 + k * 230, 990, 84, 14, 7); src(ctx, '#ffd54f'); ctx.fill()
        rrect(ctx, 380, 890, 320, 350, 10); fs(ctx, '#eceff1', lw=7); rrect(ctx, 415, 1000, 250, 190, 12); fs(ctx, '#37474f', lw=6); glow(ctx, 540, 1095, 120, (1, 0.6, 0.2), 0.4)   # stove, pan, two eggs
        ellipse(ctx, 540, 880, 130, 26); fs(ctx, '#37474f', lw=7); ctx.move_to(660, 876); ctx.line_to(800, 850); src(ctx, '#37474f'); ctx.set_line_width(22); ctx.stroke()
        for ex in (500, 580): ellipse(ctx, ex, 874, 42, 13); src(ctx, '#ffffff'); ctx.fill(); ellipse(ctx, ex, 868, 16, 8); src(ctx, '#ffb300'); ctx.fill()
        for k in range(3): u = (t * 0.35 + k / 3) % 1; ellipse(ctx, 520 + k * 22 + 18 * math.sin(t * 2 + k), 840 - 220 * u, 18 + 20 * u, 24 + 20 * u); src(ctx, '#ffffff', 0.5 * (1 - u)); ctx.fill()
        for x in range(-500, 1600, 130):
            for j, y in enumerate(range(FLOOR_Y, int(Y1), 110)): ctx.rectangle(x, y, 130, 110); src(ctx, '#ffab91' if (x // 130 + j) % 2 else '#fff3e0'); ctx.fill()
        if full:
            _kayak(ctx, 520, 575, -0.05, '#ff5722', 640); _kayak(ctx, 540, 728, 0.03, '#00bcd4', 680)
            for bx, by, bw, bh in ((-330, 980, 300, 270), (-290, 760, 230, 220), (1130, 1000, 320, 250), (1180, 800, 240, 200), (1290, 1250, 250, 200), (-480, 1240, 300, 230), (430, 1060, 260, 210)):   # plain parcels
                rrect(ctx, bx, by, bw, bh, 8); fs(ctx, '#d7a45c', lw=7); ctx.rectangle(bx + bw / 2 - 20, by + 4, 40, bh - 8); src(ctx, '#f3d9a8'); ctx.fill()
            ctx.save(); ctx.translate(560, 1060); ctx.move_to(-62, -80); ctx.line_to(0, -270); ctx.line_to(62, -80); ctx.close_path(); fs(ctx, '#e53935', lw=6)   # the gnome
            ctx.arc(0, -70, 52, 0, 6.3); fs(ctx, '#f1c27d', lw=6); ctx.move_to(-56, -60); ctx.curve_to(-50, 60, 50, 60, 56, -60); ctx.close_path(); fs(ctx, '#ffffff', lw=6); ellipse(ctx, 0, -62, 16, 12); fs(ctx, '#ef9a9a', lw=4)
            for s_ in (-1, 1): ctx.arc(s_ * 22, -86, 6, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
            ctx.restore()
            for q in range(5): ellipse(ctx, 800, 1330 - q * 26, 130, 40); src(ctx, '#e0c48c'); ctx.fill_preserve(); src(ctx, '#8d6e63'); ctx.set_line_width(6); ctx.stroke()   # forty feet of rope
    elif name in ('mega_store', 'mega_aisle'):   # an enormous store: tall racks of everything, hanging lamps, two kayaks on a podium with a spotlight
        vgrad(ctx, Y0, FLOOR_Y, '#e3f2fd', '#bbdefb')
        for k in range(8): ctx.move_to(-450 + k * 290, Y0); ctx.line_to(-450 + k * 290, 120); src(ctx, '#78909c'); ctx.set_line_width(5); ctx.stroke(); ctx.arc(-450 + k * 290, 150, 50, math.pi, 0); ctx.close_path(); fs(ctx, '#546e7a', lw=5); glow(ctx, -450 + k * 290, 165, 170, (1, 1, 0.8), 0.4)
        rr = random.Random('rack')
        for rx in (-490, 1010):
            for q in range(5):
                yy = 330 + q * 185; x = rx + 14
                while x < rx + 500: w = rr.uniform(44, 96); h = rr.uniform(70, 150); rrect(ctx, x, yy + 170 - h, w, h, 8); fs(ctx, rr.choice(['#ef5350', '#42a5f5', '#66bb6a', '#ffa726', '#ab47bc', '#ffee58']), lw=4); x += w + 8
                ctx.rectangle(rx, yy + 170, 530, 18); fs(ctx, '#f57c00', lw=4)
            for px in (rx, rx + 512): ctx.rectangle(px, 300, 20, 950); fs(ctx, '#1565c0', lw=4)
        if name == 'mega_aisle':   # an ordinary aisle, before he sees the kayaks: more racks, no spotlight
            for q in range(5):
                yy = 330 + q * 185; x = 110
                while x < 930: w = rr.uniform(44, 96); h = rr.uniform(70, 150); rrect(ctx, x, yy + 170 - h, w, h, 8); fs(ctx, rr.choice(['#ef5350', '#42a5f5', '#66bb6a', '#ffa726', '#ab47bc', '#ffee58']), lw=4); x += w + 8
                ctx.rectangle(96, yy + 170, 900, 18); fs(ctx, '#f57c00', lw=4)
            vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#cfd8dc'); return
        ctx.save(); ctx.translate(130, 0)
        ctx.move_to(500, 150); ctx.line_to(580, 150); ctx.line_to(980, 1120); ctx.line_to(80, 1120); ctx.close_path(); src(ctx, '#fff59d', 0.55); ctx.fill()   # the spotlight
        _kayak(ctx, 400, 660, -1.35, '#ff5722', 470); _kayak(ctx, 680, 660, 1.35, '#00bcd4', 470)
        rrect(ctx, 130, 1090, 820, 160, 20); fs(ctx, '#e53935', lw=8); ctx.rectangle(140, 1110, 800, 22); src(ctx, '#ffffff', 0.8); ctx.fill()
        for k in range(14): a = t * 2 + k * 0.9; px = 130 + (k * 211) % 820; py = 380 + (k * 137) % 650; s_ = 14 * abs(math.sin(a)); ctx.move_to(px - s_, py); ctx.line_to(px + s_, py); ctx.move_to(px, py - s_); ctx.line_to(px, py + s_); src(ctx, '#ffffff'); ctx.set_line_width(6); ctx.stroke()
        ctx.restore()
        vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#cfd8dc')
        for x in range(-500, 1600, 260): ctx.rectangle(x, FLOOR_Y, 6, Y1 - FLOOR_Y); src(ctx, '#b0bec5'); ctx.fill()
    elif name in ('boat_lawn', 'boat_evening'):   # a front lawn with a fishing boat parked on it (a giant bow on day one); '_evening' has the boat's hull in front of the cast
        ev = name.endswith('evening')
        vgrad(ctx, Y0, FLOOR_Y, *(('#4a148c', '#ff8a65') if ev else ('#4dd0e1', '#e0f7fa')))
        if ev:
            for k in range(24): ctx.arc(-480 + (k * 173) % 2050, -260 + (k * 97) % 560, 5, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.5 * math.sin(t * 2 + k)); ctx.fill()
            ctx.arc(360, 510, 60, 0, 6.3); src(ctx, '#fff8e1'); ctx.fill(); glow(ctx, 360, 510, 240, (1, 0.95, 0.8), 0.35)
        else:
            for k in range(3): cx = -380 + k * 720 + 14 * math.sin(t * 0.4 + k); [(ctx.arc(cx + dx, 110 + 60 * (k % 2), r, 0, 6.3), src(ctx, '#ffffff'), ctx.fill()) for dx, r in ((0, 56), (66, 74), (135, 50))]
        wall = '#7e57c2' if ev else '#b39ddb'
        rrect(ctx, 820, 420, 700, 840, 8); fs(ctx, wall, lw=8); ctx.move_to(740, 430); ctx.line_to(1170, 130); ctx.line_to(1600, 430); ctx.close_path(); fs(ctx, '#4e342e', lw=8)
        for wx in (890, 1260): rrect(ctx, wx, 520, 200, 200, 8); fs(ctx, '#ffe082' if ev else '#b3e5fc', '#ffffff', 14); ctx.rectangle(wx + 95, 520, 10, 200); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, 1110, 830, 170, 430, 10); fs(ctx, '#d84315', '#ffffff', 12)
        for k in range(22): rrect(ctx, -496 + k * 62, 960, 44, 290, 10); fs(ctx, '#fafafa' if not ev else '#d1c4e9', '#90a4ae', 4)   # picket fence
        ctx.rectangle(X0, 1030, 1330, 24); src(ctx, '#eceff1' if not ev else '#b39ddb'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, *(('#33691e', '#1b3d12') if ev else ('#8bc34a', '#558b2f')))
        for k in range(40): gx = -490 + (k * 211) % 2060; gy = FLOOR_Y + 40 + (k * 149) % 900; ctx.move_to(gx, gy); ctx.line_to(gx + 8, gy - 30); ctx.line_to(gx + 16, gy); src(ctx, '#aed581', 0.6); ctx.set_line_width(5); ctx.stroke()
        if not ev: _boat(ctx, 520, 1290)
        else:
            for k in range(14): a = t * 0.8 + k; px = -300 + (k * 277) % 1700 + 40 * math.sin(a); py = 700 + (k * 91) % 480 + 30 * math.cos(a * 1.3); glow(ctx, px, py, 46, (1, 1, 0.4), 0.5 + 0.4 * math.sin(t * 3 + k)); ctx.arc(px, py, 6, 0, 6.3); src(ctx, '#fff59d'); ctx.fill()   # fireflies
            rrect(ctx, 800, 820, 26, 440, 6); fs(ctx, '#6d4c41', lw=5)
    elif name in ('dance_studio', 'dance_queue'):   # a ballroom class: tall mirrors, a rail, warm lamps, three glamorous grandmothers waltzing at the back
        vgrad(ctx, Y0, FLOOR_Y, '#ad1457', '#f48fb1')
        for k in range(5):
            x = -470 + k * 415; rrect(ctx, x, 60, 370, 1030, 180); fs(ctx, '#e1f5fe', '#ffd54f', 16); ctx.move_to(x + 70, 800); ctx.line_to(x + 270, 330); src(ctx, '#ffffff', 0.8); ctx.set_line_width(26); ctx.stroke(); ctx.move_to(x + 130, 850); ctx.line_to(x + 310, 420); ctx.set_line_width(12); ctx.stroke()
        ctx.rectangle(X0, 1010, X1 - X0, 22); fs(ctx, '#8d5a34', lw=5)
        for k in range(6):
            lx = -420 + k * 380; ctx.move_to(lx, Y0); ctx.line_to(lx, -40); src(ctx, '#5d4037'); ctx.set_line_width(5); ctx.stroke()
            for q in range(5): ctx.arc(lx - 60 + q * 30, -20 + 14 * math.sin(q * 1.57), 14, 0, 6.3); src(ctx, '#fff59d'); ctx.fill()
            glow(ctx, lx, -10, 220, (1, 0.9, 0.6), 0.4)
        for k, gx in enumerate((620, 850, 1080) if name == 'dance_queue' else (-330, 540, 1190)):
            gx += (14 if name == 'dance_queue' else 60) * math.sin(t * 1.4 + k * 2); sw = 0.1 * math.sin(t * 2.8 + k); sk = ['#ffdbac', '#8d5524', '#e0ac69'][k]
            ctx.save(); ctx.translate(gx, 1300); ctx.rotate(sw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(-50, -330); ctx.line_to(50, -330); ctx.curve_to(70, -200, 130 + 14 * math.sin(t * 3 + k), -90, 150, -10); ctx.line_to(-150, -10); ctx.curve_to(-130, -90, -70, -200, -50, -330); ctx.close_path(); fs(ctx, ['#7e57c2', '#26c6da', '#ffa726'][k], lw=6)
            for s_ in (-1, 1): ctx.move_to(s_ * 44, -310); ctx.line_to(s_ * 110, -390 - 24 * math.sin(t * 3 + k + s_)); src(ctx, sk); ctx.set_line_width(20); ctx.stroke()
            ctx.arc(0, -390, 60, 0, 6.3); fs(ctx, sk, lw=5); ctx.arc(0, -402, 62, math.pi, 2 * math.pi); ctx.close_path(); fs(ctx, '#eceff1', lw=5); ctx.arc(0, -478, 30, 0, 6.3); fs(ctx, '#eceff1', lw=5)
            for s_ in (-1, 1): ctx.arc(s_ * 22, -384, 16, 0, 6.3); src(ctx, '#1b1418'); ctx.set_line_width(4); ctx.stroke(); ctx.arc(s_ * 22, -384, 6, 0, 6.3); ctx.fill()
            ctx.arc(0, -364, 18, 0.2, 2.94); src(ctx, '#b71c1c'); ctx.set_line_width(6); ctx.stroke(); ctx.restore()
        floor_boards(ctx, '#d9944f', '#a5652e')
        for k in range(8): ellipse(ctx, (k * 271 + t * 60) % 2080 - 500, FLOOR_Y + 120 + (k * 137) % 620, 90, 26); src(ctx, '#fff59d', 0.2); ctx.fill()
    elif name == 'new_year_flat':   # a roommates' flat on New Year's Day: a wall of blank sticky notes, a saggy couch, balloons, snowy night window
        vgrad(ctx, Y0, FLOOR_Y, '#26a69a', '#b2dfdb')
        rrect(ctx, 820, 420, 560, 520, 14); fs(ctx, '#0d1b3e', '#ffffff', 18)
        for k in range(30): ctx.arc(840 + (k * 137) % 520, 440 + ((k * 89) + t * 60 * (1 + k % 3)) % 480, 7, 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
        ctx.rectangle(1095, 420, 14, 520); src(ctx, '#ffffff'); ctx.fill()
        rng = random.Random(47); cols = ['#fff176', '#ff8a80', '#80d8ff', '#ccff90', '#ffd180', '#ea80fc']
        for k in range(47):   # forty-seven resolutions, one blank note each
            x = -440 + (k % 12) * 92 + rng.uniform(-10, 10); y = 440 + (k // 12) * 112 + rng.uniform(-8, 8)
            ctx.save(); ctx.translate(x + 38, y + 38); ctx.rotate(rng.uniform(-0.2, 0.2) + 0.03 * math.sin(t * 2 + k)); rrect(ctx, -38, -38, 76, 76, 6); fs(ctx, cols[k % 6], '#5d4037', 3)
            for q in range(3): ctx.move_to(-24, -18 + q * 18); ctx.line_to(14 - (q % 2) * 16, -18 + q * 18); src(ctx, '#5d4037', 0.5); ctx.set_line_width(5); ctx.stroke()
            ctx.restore()
        for k, (bx, bc) in enumerate(((-380, '#ff5252'), (-250, '#ffd740'), (1450, '#7c4dff'), (1530, '#40c4ff'))):
            by = 160 + 30 * math.sin(t * 1.3 + k); ctx.move_to(bx, by + 90); ctx.curve_to(bx + 20, by + 200, bx - 20, by + 300, bx, by + 400); src(ctx, '#eceff1'); ctx.set_line_width(4); ctx.stroke()
            ellipse(ctx, bx, by, 64, 82); fs(ctx, bc, lw=6); ellipse(ctx, bx - 20, by - 30, 12, 20); src(ctx, '#ffffff', 0.6); ctx.fill()
        rrect(ctx, 760, 1010, 760, 200, 60); fs(ctx, '#ff7043', lw=8); rrect(ctx, 720, 900, 840, 150, 60); fs(ctx, '#f4511e', lw=8)
        for cx in (900, 1140, 1380): ellipse(ctx, cx, 1010, 110, 40); src(ctx, shade('#ff7043', 1.1)); ctx.fill()
        floor_boards(ctx, '#bc8a5f', '#8d6e47')
        for k in range(12): ctx.save(); ctx.translate(-400 + (k * 163) % 1900, FLOOR_Y + 120 + (k * 97) % 600); ctx.rotate(k); ctx.rectangle(-12, -6, 24, 12); src(ctx, cols[k % 6]); ctx.fill(); ctx.restore()   # confetti
    elif name in ('lights_day', 'lights_night', 'lights_dark'):   # two snowy front yards: Rex's house (left) and Mae's (right, one bulb over the door)
        day, night, dark = name == 'lights_day', name == 'lights_night', name == 'lights_dark'
        vgrad(ctx, Y0, FLOOR_Y, *(('#81d4fa', '#e1f5fe') if day else ('#0d1033', '#283593') if night else ('#02030d', '#0b0f2a')))
        if not day:
            for k in range(60 if dark else 26): ctx.arc(-480 + (k * 173) % 2060, -280 + (k * 97) % 640, 4 + k % 3, 0, 6.3); src(ctx, '#ffffff', 0.4 + 0.5 * abs(math.sin(t * 1.5 + k))); ctx.fill()
        rng = random.Random(10000); bulbs = ['#ff1744', '#ffea00', '#00e676', '#2979ff', '#ff9100', '#f50057']
        for hx, w_, wall, roof in ((-40, 560, '#90a4ae', '#37474f'), (600, 460, '#ffccbc', '#6d4c41')):
            wc = wall if day else shade(wall, 0.45 if night else 0.22); rc = roof if day else shade(roof, 0.5 if night else 0.3)
            rrect(ctx, hx, 430, w_, 830, 8); fs(ctx, wc, lw=8); ctx.move_to(hx - 40, 440); ctx.line_to(hx + w_ / 2, 150); ctx.line_to(hx + w_ + 40, 440); ctx.close_path(); fs(ctx, rc, lw=8)
            ctx.move_to(hx - 20, 420); ctx.line_to(hx + w_ / 2, 175); ctx.line_to(hx + w_ + 20, 420); src(ctx, '#ffffff', 0.9 if day else 0.4); ctx.set_line_width(22); ctx.stroke()   # snow on the roof
            for wx in (hx + 50, hx + w_ - 230):
                lit = (night and hx < 0) or (not dark and not day and hx > 0)
                rrect(ctx, wx, 540, 180, 180, 8); fs(ctx, '#ffe082' if lit else ('#b3e5fc' if day else '#1a237e'), '#ffffff' if day else '#9fa8da', 10)
            rrect(ctx, hx + w_ / 2 - 85, 860, 170, 400, 10); fs(ctx, '#c62828' if hx > 0 else '#455a64', lw=8)
        # Mae's single bulb over her door: lit at night and in the blackout
        bx, by = 830, 800; ctx.move_to(bx, 760); ctx.line_to(bx, by - 20); src(ctx, '#212121'); ctx.set_line_width(5); ctx.stroke()
        if not day: glow(ctx, bx, by, 300 if dark else 160, (1, 0.85, 0.5), 0.7 if dark else 0.4)
        ellipse(ctx, bx, by, 24, 30); fs(ctx, '#fff59d' if not day else '#fffde7', lw=5)
        # Rex's lights: strings all over the house, the roof and the trees; lit and blinking at night, dark in the blackout
        def bulb(x, y, k):
            on = night and (math.sin(t * 6 + k * 0.7) > -0.3)
            c = bulbs[k % 6]
            if on: glow(ctx, x, y, 46, tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)), 0.55)
            ellipse(ctx, x, y, 13, 17); src(ctx, c if (on or day) else '#37474f'); ctx.fill()
        k = 0
        for row in range(8 if not day else 3):
            y0 = 460 + row * 100
            for q in range(14): x = -20 + q * 40; bulb(x, y0 + 18 * math.sin(q * 0.8), k); k += 1
        for q in range(20): f = q / 19; bulb(-60 + f * 300, 440 - f * 290, k); bulb(240 + f * 300, 150 + f * 290, k + 1); k += 2
        for tx in (-300, 70):   # two little pines wrapped in lights
            ctx.move_to(tx, 1250); ctx.line_to(tx - 110, 1250); ctx.line_to(tx, 900); ctx.line_to(tx + 110, 1250); ctx.close_path(); fs(ctx, '#2e7d32' if day else '#1b3d20', lw=6)
            for q in range(14): f = q / 13; bulb(tx + (f * 180 - 90) * (0.3 + f) * 0.9, 930 + f * 300, k); k += 1
        if day:   # a ladder and boxes of lights waiting to go up
            ctx.move_to(180, 1260); ctx.line_to(260, 560); ctx.move_to(280, 1260); ctx.line_to(360, 560); src(ctx, '#8d6e63'); ctx.set_line_width(14); ctx.stroke()
            for q in range(8): yy = 1200 - q * 85; ctx.move_to(187 + q * 9.5, yy); ctx.line_to(287 + q * 9.5, yy); ctx.set_line_width(10); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, *(('#ffffff', '#cfd8dc') if day else ('#9fa8da', '#3949ab') if night else ('#303552', '#141726')))
        for k2 in range(36): ellipse(ctx, -490 + (k2 * 211) % 2060, FLOOR_Y + 60 + (k2 * 149) % 880, 60, 14); src(ctx, '#ffffff', 0.35 if day else 0.15); ctx.fill()
        if not day:   # Rex's lawn too: a carpet of lights
            for q in range(36): bulb(-420 + (q * 97) % 900, FLOOR_Y + 30 + (q * 53) % 150, k); k += 1
        if not day:
            for k2 in range(30): ctx.arc(-480 + (k2 * 131) % 2060, ((k2 * 211) + t * 70 * (1 + k2 % 3)) % 2200 - 300, 6, 0, 6.3); src(ctx, '#ffffff', 0.6); ctx.fill()
    elif name == 'boutique':   # a very fancy, very white shop: spotlit plinths with tiny objects, a chandelier, glossy floor
        vgrad(ctx, Y0, FLOOR_Y, '#f5f5f5', '#e0e0e0')
        for x in range(-480, 1580, 260): ctx.rectangle(x, Y0, 18, FLOOR_Y - Y0); src(ctx, '#eeeeee'); ctx.fill()
        cx = 540; ctx.move_to(cx, Y0); ctx.line_to(cx, 230); src(ctx, '#bdbdbd'); ctx.set_line_width(6); ctx.stroke()
        for k in range(9):
            a = k * 0.7 + 0.15 * math.sin(t); ctx.move_to(cx, 250); ctx.line_to(cx + 160 * math.cos(k * 0.785), 300 + 30 * math.sin(k * 0.785)); src(ctx, '#ffd54f'); ctx.set_line_width(5); ctx.stroke()
            ctx.arc(cx + 160 * math.cos(k * 0.785), 320 + 30 * math.sin(k * 0.785), 16, 0, 6.3); src(ctx, '#fffde7'); ctx.fill()
        glow(ctx, cx, 300, 300, (1, 0.95, 0.7), 0.25)
        for k, (px, obj) in enumerate(((-300, 'candle'), (60, 'vase'), (1020, 'shoe'), (1380, 'candle'))):
            glow(ctx, px, 900, 260, (1, 1, 0.9), 0.35)
            ctx.move_to(px - 120, 420); ctx.line_to(px + 120, 420); ctx.line_to(px + 220, 1250); ctx.line_to(px - 220, 1250); ctx.close_path(); src(ctx, '#fffde7', 0.25); ctx.fill()
            rrect(ctx, px - 110, 960, 220, 290, 10); fs(ctx, '#fafafa', '#9e9e9e', 5)
            if obj == 'candle': rrect(ctx, px - 22, 905, 44, 55, 8); fs(ctx, '#ffe0b2', '#8d6e63', 4); ellipse(ctx, px, 885 + 4 * math.sin(t * 6 + k), 8, 16); src(ctx, '#ff9800'); ctx.fill()
            elif obj == 'vase': ellipse(ctx, px, 900, 40, 60); fs(ctx, '#90caf9', '#37474f', 4)
            else: ctx.move_to(px - 60, 960); ctx.line_to(px - 60, 910); ctx.curve_to(px - 10, 900, px + 20, 930, px + 60, 940); ctx.line_to(px + 60, 960); ctx.close_path(); fs(ctx, '#e53935', '#37474f', 4)
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#cfd8dc')
        for k in range(8): ellipse(ctx, -400 + k * 280, FLOOR_Y + 300, 70, 10); src(ctx, '#ffffff', 0.7); ctx.fill()
    elif name == 'thrift_shop':   # a cluttered second-hand shop: racks of colourful coats, a lamp forest, a record player on a crate, a trumpet on the wall
        vgrad(ctx, Y0, FLOOR_Y, '#795548', '#a1887f')
        for x in range(-500, 1580, 120): ctx.rectangle(x, Y0, 60, FLOOR_Y - Y0); src(ctx, '#8d6e63', 0.5); ctx.fill()
        for k in range(7):   # framed pictures, no writing
            fx = -420 + k * 300; fy = 380 + (k % 2) * 60; rrect(ctx, fx, fy, 150, 120, 6); fs(ctx, ['#ffcc80', '#a5d6a7', '#90caf9', '#f48fb1'][k % 4], '#4e342e', 8)
            ellipse(ctx, fx + 75, fy + 70, 30, 24); src(ctx, '#6d4c41', 0.6); ctx.fill()
        ctx.save(); ctx.translate(1300, 300); ctx.rotate(-0.3); rrect(ctx, -110, -14, 200, 28, 12); fs(ctx, '#ffca28', '#5d4037', 4); ctx.move_to(90, 0); ctx.line_to(150, -40); ctx.line_to(150, 40); ctx.close_path(); fs(ctx, '#ffca28', '#5d4037', 4); ctx.restore()
        for rx in (-380, 1180):   # coat racks
            ctx.move_to(rx - 200, 640); ctx.line_to(rx + 200, 640); src(ctx, '#616161'); ctx.set_line_width(14); ctx.stroke()
            for q in range(7):
                cx = rx - 180 + q * 60 + 6 * math.sin(t * 2 + q); col = ['#e53935', '#1e88e5', '#fdd835', '#8e24aa', '#43a047', '#fb8c00', '#00acc1'][q]
                ctx.move_to(cx, 640); ctx.line_to(cx - 40, 700); ctx.line_to(cx - 34, 1000); ctx.line_to(cx + 34, 1000); ctx.line_to(cx + 40, 700); ctx.close_path(); fs(ctx, col, lw=5)
            ctx.move_to(rx - 180, 640); ctx.line_to(rx - 180, 1250); ctx.move_to(rx + 180, 640); ctx.line_to(rx + 180, 1250); src(ctx, '#616161'); ctx.set_line_width(12); ctx.stroke()
        for k, lx in enumerate((150, 300, 820, 940)):   # lamps
            ctx.move_to(lx, 1250); ctx.line_to(lx, 760 + k * 30); src(ctx, '#3e2723'); ctx.set_line_width(8); ctx.stroke()
            ctx.move_to(lx - 70, 760 + k * 30); ctx.line_to(lx + 70, 760 + k * 30); ctx.line_to(lx + 40, 680 + k * 30); ctx.line_to(lx - 40, 680 + k * 30); ctx.close_path(); fs(ctx, ['#ffab91', '#fff59d', '#b39ddb', '#80cbc4'][k], lw=5)
            glow(ctx, lx, 780 + k * 30, 110, (1, 0.9, 0.5), 0.25)
        rrect(ctx, 470, 1080, 160, 170, 8); fs(ctx, '#a1887f', '#4e342e', 6)   # crate with a record player
        rrect(ctx, 450, 1020, 200, 60, 8); fs(ctx, '#5d4037', lw=5); ellipse(ctx, 530, 1030, 70, 18); src(ctx, '#212121'); ctx.fill()
        ctx.save(); ctx.translate(530, 1030); ctx.scale(1, 0.26); ctx.rotate(t * 4); ctx.move_to(0, 0); ctx.line_to(60, 0); src(ctx, '#e53935'); ctx.set_line_width(14); ctx.stroke(); ctx.restore()
        ctx.move_to(600, 920); ctx.curve_to(640, 900, 700, 860, 700, 800); ctx.line_to(760, 820); src(ctx, '#ffd54f'); ctx.set_line_width(10); ctx.stroke()
        floor_boards(ctx, '#8d6e63', '#5d4037')
        ellipse(ctx, 540, 1560, 650, 130); src(ctx, '#ffb74d', 0.45); ctx.fill()
    elif name == 'xmas_lounge':   # Mom's living room on Christmas morning: a big tree with gifts, sunny window, armchair, paper ribbons
        vgrad(ctx, Y0, FLOOR_Y, '#fff3e0', '#ffe0b2')
        for x in range(-500, 1580, 90): ctx.rectangle(x, Y0, 30, FLOOR_Y - Y0); src(ctx, '#ffcc80', 0.35); ctx.fill()
        window(ctx, 760, 430, 420, 440, '#81d4fa', '#e1f5fe', frame='#ffffff', t=t)
        for k in range(16): ctx.arc(780 + (k * 97) % 380, 450 + ((k * 61) + t * 40) % 400, 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        _xtree(ctx, -230, 1250, 1.0, t)
        for k, (gx, gc) in enumerate(((-380, '#e53935'), (-250, '#1e88e5'), (-90, '#43a047'))):
            rrect(ctx, gx - 60, 1130, 120, 120, 8); fs(ctx, gc, lw=5); ctx.rectangle(gx - 10, 1130, 20, 120); src(ctx, '#ffd54f'); ctx.fill()
        rrect(ctx, 1290, 900, 300, 350, 60); fs(ctx, '#7e57c2', lw=7); rrect(ctx, 1260, 1050, 360, 200, 50); fs(ctx, '#673ab7', lw=7)
        floor_boards(ctx, '#d7a86e', '#a1754a')
        ellipse(ctx, 540, 1540, 640, 130); src(ctx, '#2e7d32', 0.5); ctx.fill()
        for k in range(10): ctx.save(); ctx.translate(-300 + (k * 211) % 1700, FLOOR_Y + 90 + (k * 71) % 500); ctx.rotate(k * 0.9); ctx.move_to(-40, 0); ctx.curve_to(-10, -30, 10, 30, 40, 0); src(ctx, ['#e53935', '#ffd54f', '#1e88e5'][k % 3]); ctx.set_line_width(8); ctx.stroke(); ctx.restore()
    elif name == 'wrap_den':   # a small bedroom at night turned into a wrapping station: rolls of paper, tape, a desk lamp, a lone wrapped box
        vgrad(ctx, Y0, FLOOR_Y, '#3949ab', '#5c6bc0')
        for k in range(14): ctx.arc(-440 + (k * 157) % 2000, -200 + (k * 233) % 1300, 10, 0, 6.3); src(ctx, '#c5cae9', 0.5); ctx.fill()   # star wallpaper
        window(ctx, 820, 380, 360, 400, '#0d1b3e', '#283593', frame='#e8eaf6', night=True, t=t)
        rrect(ctx, -460, 960, 760, 40, 8); fs(ctx, '#8d6e63', lw=6)   # desk with paper rolls
        for q in range(3): ctx.move_to(-440 + q * 220, 1000); ctx.line_to(-440 + q * 220, 1250); src(ctx, '#5d4037'); ctx.set_line_width(14); ctx.stroke()
        for k, c in enumerate(('#e53935', '#43a047', '#fdd835', '#1e88e5')):
            ctx.save(); ctx.translate(-380 + k * 150, 920); ctx.rotate(0.1 * k); rrect(ctx, -60, -32, 120, 64, 30); fs(ctx, c, lw=5); ctx.restore()
        ctx.move_to(200, 960); ctx.line_to(240, 760); ctx.line_to(320, 720); src(ctx, '#263238'); ctx.set_line_width(10); ctx.stroke()
        ctx.move_to(280, 690); ctx.line_to(380, 690); ctx.line_to(350, 760); ctx.line_to(310, 760); ctx.close_path(); fs(ctx, '#ffca28', lw=5); glow(ctx, 330, 860, 200, (1, 0.9, 0.5), 0.35)
        rrect(ctx, 1260, 980, 300, 270, 30); fs(ctx, '#5c6bc0', lw=6); rrect(ctx, 1240, 940, 340, 80, 30); fs(ctx, '#e8eaf6', lw=6)   # bed corner
        floor_boards(ctx, '#a1887f', '#6d4c41')
        for k in range(14): ctx.save(); ctx.translate(-400 + (k * 173) % 1900, FLOOR_Y + 120 + (k * 97) % 600); ctx.rotate(k); ctx.rectangle(-30, -20, 60, 40); src(ctx, ['#e53935', '#43a047', '#fdd835'][k % 3], 0.8); ctx.fill(); ctx.restore()   # paper scraps
    elif name == 'fireplace_room':   # the family den on Christmas morning: brick fireplace with stockings (plain, no names), a small tree, garland
        vgrad(ctx, Y0, FLOOR_Y, '#2e7d32', '#43a047')
        for y in range(-300, FLOOR_Y, 120): ctx.rectangle(X0, y, X1 - X0, 4); src(ctx, '#1b5e20', 0.5); ctx.fill()
        rrect(ctx, 300, 600, 480, 650, 10); fs(ctx, '#bf360c', lw=6)
        for yy in range(620, 1240, 50):
            for xx in range(310 + (yy // 50 % 2) * 30, 770, 60): rrect(ctx, xx, yy, 54, 42, 4); src(ctx, '#d84315'); ctx.fill()
        rrect(ctx, 400, 900, 280, 350, 20); src(ctx, '#2b1a10'); ctx.fill()
        for k in range(4):
            fx = 450 + k * 60; fl = 110 + 40 * math.sin(t * 7 + k * 1.7)
            ctx.move_to(fx - 28, 1240); ctx.curve_to(fx - 28, 1180, fx, 1240 - fl, fx, 1240 - fl); ctx.curve_to(fx, 1240 - fl, fx + 28, 1180, fx + 28, 1240); ctx.close_path(); src(ctx, ['#ff7043', '#ffca28'][k % 2]); ctx.fill()
        glow(ctx, 540, 1150, 480, (1, 0.6, 0.2), 0.35)
        rrect(ctx, 270, 570, 540, 46, 8); fs(ctx, '#5d4037', lw=5)
        for k, c in enumerate(('#e53935', '#fdd835', '#1e88e5')):
            sx = 380 + k * 160; sw = 0.06 * math.sin(t * 2 + k); ctx.save(); ctx.translate(sx, 610); ctx.rotate(sw)
            ctx.move_to(-30, 0); ctx.line_to(30, 0); ctx.line_to(30, 120); ctx.line_to(70, 150); ctx.line_to(50, 190); ctx.line_to(-30, 160); ctx.close_path(); fs(ctx, c, lw=5); rrect(ctx, -36, -6, 72, 30, 10); fs(ctx, '#ffffff', lw=4); ctx.restore()
        _xtree(ctx, 1300, 1250, 0.85, t)
        for k in range(20): f = k / 19; ctx.arc(-480 + f * 2040, 380 + 40 * math.sin(f * 12), 22, 0, 6.3); src(ctx, '#1b5e20'); ctx.fill(); ctx.arc(-480 + f * 2040, 380 + 40 * math.sin(f * 12), 8, 0, 6.3); src(ctx, ['#e53935', '#ffd54f'][k % 2]); ctx.fill()
        floor_boards(ctx, '#bc8a5f', '#8d6e47')
        ellipse(ctx, 540, 1540, 620, 130); src(ctx, '#b71c1c', 0.5); ctx.fill()
    elif name == 'ski_lodge':   # a cosy mountain lodge: big window onto snowy peaks, a round stone fireplace, skis on a rack, a mug on a table
        vgrad(ctx, Y0, FLOOR_Y, '#a1887f', '#8d6e63')
        for x in range(-500, 1580, 140): ctx.rectangle(x, Y0, 130, FLOOR_Y - Y0); src(ctx, '#bcaaa4' if (x // 140) % 2 else '#a1887f'); ctx.fill()
        rrect(ctx, -120, 380, 760, 560, 12); fs(ctx, '#bbdefb', '#4e342e', 18)
        for px, ph, pw in ((60, 330, 260), (300, 420, 300), (520, 300, 240)):
            ctx.move_to(px - pw, 930); ctx.line_to(px, 930 - ph); ctx.line_to(px + pw, 930); ctx.close_path(); src(ctx, '#78909c'); ctx.fill()
            ctx.move_to(px - pw * 0.32, 930 - ph * 0.68); ctx.line_to(px, 930 - ph); ctx.line_to(px + pw * 0.32, 930 - ph * 0.68); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()
        ctx.rectangle(-120, 380, 760, 560); src(ctx, '#ffffff', 0.0); ctx.fill()
        for k in range(20): ctx.arc(-100 + (k * 113) % 720, 400 + ((k * 71) + t * 50) % 520, 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        ctx.rectangle(250, 380, 16, 560); src(ctx, '#4e342e'); ctx.fill()
        rrect(ctx, 900, 640, 420, 610, 200); fs(ctx, '#90a4ae', lw=7)   # round stone fireplace
        for k in range(18): ellipse(ctx, 940 + (k * 67) % 340, 680 + (k * 113) % 520, 30, 20); src(ctx, '#78909c'); ctx.fill()
        rrect(ctx, 990, 960, 240, 290, 110); src(ctx, '#2b1a10'); ctx.fill()
        for k in range(4):
            fx = 1040 + k * 45; fl = 100 + 40 * math.sin(t * 7 + k)
            ctx.move_to(fx - 24, 1240); ctx.curve_to(fx - 24, 1190, fx, 1240 - fl, fx, 1240 - fl); ctx.curve_to(fx, 1240 - fl, fx + 24, 1190, fx + 24, 1240); ctx.close_path(); src(ctx, ['#ff7043', '#ffca28'][k % 2]); ctx.fill()
        glow(ctx, 1110, 1150, 380, (1, 0.6, 0.2), 0.35)
        for k, c in enumerate(('#e53935', '#1e88e5', '#fdd835')):   # skis leaning on the wall
            sx = -420 + k * 70; ctx.save(); ctx.translate(sx, 1250); ctx.rotate(0.08); rrect(ctx, -14, -620, 28, 620, 14); fs(ctx, c, lw=5); ctx.restore()
        floor_boards(ctx, '#6d4c41', '#4e342e')
        ellipse(ctx, 540, 1540, 620, 130); src(ctx, '#1565c0', 0.4); ctx.fill()
    elif name == 'ski_slope':   # the mountain in a blizzard: white peaks, an empty chairlift swinging, pines, snow blowing sideways
        vgrad(ctx, Y0, FLOOR_Y, '#90a4ae', '#eceff1')
        for px, ph, pw in ((-200, 900, 700), (600, 1100, 800), (1400, 800, 600)):
            ctx.move_to(px - pw, FLOOR_Y); ctx.line_to(px, FLOOR_Y - ph); ctx.line_to(px + pw, FLOOR_Y); ctx.close_path(); src(ctx, '#cfd8dc'); ctx.fill()
            ctx.move_to(px - pw * 0.3, FLOOR_Y - ph * 0.7); ctx.line_to(px, FLOOR_Y - ph); ctx.line_to(px + pw * 0.3, FLOOR_Y - ph * 0.7); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()
        ctx.move_to(-500, 200); ctx.line_to(1580, 560); src(ctx, '#37474f'); ctx.set_line_width(6); ctx.stroke()   # chairlift cable
        for k in range(3):
            cx = -200 + k * 700; cy = 200 + (cx + 500) * 360 / 2080; sw = 0.25 * math.sin(t * 2.5 + k)
            ctx.save(); ctx.translate(cx, cy); ctx.rotate(sw); ctx.move_to(0, 0); ctx.line_to(0, 160); src(ctx, '#37474f'); ctx.set_line_width(8); ctx.stroke(); rrect(ctx, -70, 150, 140, 30, 8); fs(ctx, '#e53935', lw=5); rrect(ctx, -70, 90, 20, 80, 6); fs(ctx, '#e53935', lw=4); ctx.restore()
        for k, (tx, s) in enumerate(((-380, 1.0), (-180, 0.8), (1250, 0.9), (1450, 1.1))):
            for q in range(3): w = (150 - q * 40) * s; ty = FLOOR_Y - q * 120 * s; ctx.move_to(tx - w, ty); ctx.line_to(tx, ty - 200 * s); ctx.line_to(tx + w, ty); ctx.close_path(); fs(ctx, '#2e7d32', lw=5); ctx.move_to(tx - w * 0.5, ty - 100 * s); ctx.line_to(tx, ty - 200 * s); ctx.line_to(tx + w * 0.5, ty - 100 * s); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#e3f2fd')
        fr = random.Random(11)
        for k in range(70):
            x0, y0, v = fr.uniform(0, 2080), fr.uniform(-300, 2300), fr.uniform(300, 600)
            x = (x0 + t * v) % 2080 - 500; y = (y0 + t * v * 0.35) % 2600 - 300
            ellipse(ctx, x, y, 10 + (k % 3) * 4, 6); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name == 'sled_hill':   # top of the sledding hill on a bright winter day: a wooden hot-cocoa stand with a steaming pot, kids sledding down behind, pines
        vgrad(ctx, Y0, FLOOR_Y, '#64b5f6', '#e3f2fd')
        ctx.arc(1350, 80, 90, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, 1350, 80, 300, (1, 1, 0.8), 0.3)
        for i in range(3):
            cx = -300 + ((i * 700 + t * 12) % 2100)
            for dx, r in ((0, 46), (50, 60), (105, 40)): ctx.arc(cx + dx, 140 + i * 60, r, 0, 6.3)
            src(ctx, '#ffffff', 0.9); ctx.fill()
        ctx.move_to(X0, 620); ctx.curve_to(200, 560, 900, 900, X1, 1050); ctx.line_to(X1, FLOOR_Y); ctx.line_to(X0, FLOOR_Y); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()   # the long slope behind
        ctx.move_to(X0, 620); ctx.curve_to(200, 560, 900, 900, X1, 1050); src(ctx, '#b3e5fc'); ctx.set_line_width(6); ctx.stroke()
        for k in range(3):   # kids sliding down the slope, looping
            f = ((t * 0.12 + k * 0.33) % 1.0); x = X0 + f * (X1 - X0)
            u = f; y = (1 - u) ** 3 * 620 + 3 * (1 - u) ** 2 * u * 560 + 3 * (1 - u) * u * u * 900 + u ** 3 * 1050
            _sledder(ctx, x, y, 0.8, ['#ab47bc', '#ff7043', '#26a69a'][k], ['#ffdbac', '#8d5524', '#e0ac69'][k], t)
        for tx, ts in ((-150, 0.9), (1000, 0.8), (1250, 1.0)): _pine(ctx, tx, 880 + (tx + 500) * 0.12, ts)
        # the cocoa stand (left): striped awning, counter, steaming pot, a row of mugs
        rrect(ctx, -470, 820, 460, 430, 10); fs(ctx, '#a1887f', lw=6)
        for k in range(6): ctx.rectangle(-460, 840 + k * 70, 440, 6); src(ctx, '#8d6e63'); ctx.fill()
        for k in range(7):
            ctx.move_to(-490 + k * 72, 650); ctx.line_to(-418 + k * 72, 650); ctx.line_to(-418 + k * 72 + 4, 740); ctx.line_to(-490 + k * 72 + 4, 740); ctx.close_path(); src(ctx, '#ffffff' if k % 2 else '#c62828'); ctx.fill()
        for lx in (-470, -30): ctx.rectangle(lx, 650, 16, 180); src(ctx, '#6d4c41'); ctx.fill()
        rrect(ctx, -490, 800, 500, 34, 8); fs(ctx, '#795548', lw=5)
        rrect(ctx, -400, 700, 140, 100, 20); fs(ctx, '#546e7a', lw=6)   # pot
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            ctx.arc(-370 + k * 40 + 12 * math.sin(t * 3 + k), 690 - ph * 140, 16 + ph * 14, 0, 6.3); src(ctx, '#ffffff', 0.55 * (1 - ph)); ctx.fill()
        for k in range(4): rrect(ctx, -220 + k * 52, 750, 40, 50, 8); fs(ctx, ['#ef5350', '#42a5f5', '#ffca28', '#66bb6a'][k], lw=4)
        for k, c in enumerate(('#e53935', '#1e88e5')):   # sleds stuck upright in the snow
            ctx.save(); ctx.translate(1380 + k * 110, 1250); ctx.rotate(-0.12 + k * 0.2); rrect(ctx, -40, -260, 80, 260, 30); fs(ctx, c, lw=5); ctx.restore()
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#e1f5fe')
        for k in range(12): ellipse(ctx, -400 + (k * 197) % 1900, FLOOR_Y + 120 + (k * 89) % 700, 60, 14); src(ctx, '#b3e5fc', 0.6); ctx.fill()
    elif name == 'tree_lot':   # a Christmas tree lot at dusk: rows of trees in stands, string lights, a little wooden hut with a lit window
        vgrad(ctx, Y0, FLOOR_Y, '#3f2f6b', '#f48fb1')
        for i in range(40):
            ctx.arc(rng.uniform(X0, X1), rng.uniform(Y0, 300), rng.uniform(1.5, 3), 0, 6.3); src(ctx, '#ffffff', 0.4 + 0.3 * math.sin(t * 2 + i)); ctx.fill()
        for k in range(14):   # back row of trees
            _pine(ctx, -460 + k * 150, 980, 0.75 + 0.1 * (k % 3), snow=False, col='#1b5e20')
        _string_lights(ctx, t, 480, 40)
        rrect(ctx, 1150, 640, 420, 610, 10); fs(ctx, '#8d6e63', lw=6)   # hut
        ctx.move_to(1120, 660); ctx.line_to(1360, 500); ctx.line_to(1600, 660); ctx.close_path(); fs(ctx, '#5d4037', lw=6)
        ctx.move_to(1120, 660); ctx.line_to(1360, 500); ctx.line_to(1600, 660); src(ctx, '#ffffff'); ctx.set_line_width(18); ctx.stroke()
        rrect(ctx, 1220, 760, 160, 140, 8); fs(ctx, '#ffe082', lw=6); glow(ctx, 1300, 830, 200, (1, 0.85, 0.4), 0.35)
        for k in range(5):   # front row of trees in stands
            x = -380 + k * 300; s = 0.95 + 0.12 * (k % 2)
            _pine(ctx, x, 1180, s, snow=False, col='#2e7d32')
            rrect(ctx, x - 40, 1180, 80, 70, 6); fs(ctx, '#d84315', lw=5)
        vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#cfd8dc')
        for k in range(16): ellipse(ctx, -420 + (k * 151) % 1950, FLOOR_Y + 80 + (k * 113) % 800, 50, 12); src(ctx, '#d7ccc8', 0.8); ctx.fill()   # sawdust
        _snowfall(ctx, t, 25, 7, 0.7, 40)
    elif name == 'snow_ditch':   # the road at the bottom of the sledding hill: a little orange car nose-down in a big snowbank, a red sled with a coiled rope
        vgrad(ctx, Y0, FLOOR_Y, '#90caf9', '#e3f2fd')
        ctx.move_to(X0, 760); ctx.curve_to(300, 700, 900, 520, X1, 420); ctx.line_to(X1, FLOOR_Y); ctx.line_to(X0, FLOOR_Y); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()   # the hill rising behind
        for tx, ts in ((-300, 0.8), (1350, 1.0), (1500, 0.8)): _pine(ctx, tx, 820 - (tx + 500) * 0.1, ts)
        ctx.rectangle(X0, 1060, X1 - X0, 190); src(ctx, '#78909c'); ctx.fill()   # road
        for x in range(-500, 1600, 200): ctx.rectangle(x, 1150, 110, 14); src(ctx, '#ffffff', 0.8); ctx.fill()
        # the car, tipped nose-first into the bank (center back)
        ctx.save(); ctx.translate(1120, 960); ctx.rotate(0.38)
        rrect(ctx, -260, -120, 520, 170, 50); fs(ctx, '#ff8f00', lw=7)
        rrect(ctx, -150, -230, 300, 130, 40); fs(ctx, '#ff8f00', lw=7)
        rrect(ctx, -120, -205, 110, 90, 16); src(ctx, '#b3e5fc'); ctx.fill(); rrect(ctx, 10, -205, 110, 90, 16); src(ctx, '#b3e5fc'); ctx.fill()
        for wx in (-170, 170):
            ctx.save(); ctx.translate(wx, 50); ctx.rotate(t * (6 if wx < 0 else 0))
            ellipse(ctx, 0, 0, 62, 62); fs(ctx, '#263238', lw=6); ctx.move_to(-40, 0); ctx.line_to(40, 0); src(ctx, '#90a4ae'); ctx.set_line_width(10); ctx.stroke(); ctx.restore()
        ctx.restore()
        for k in range(3):   # snow spray from the spinning back wheel
            ph = (t * 1.5 + k / 3) % 1
            ctx.arc(890 - ph * 160, 960 - ph * 120, 14 + ph * 20, 0, 6.3); src(ctx, '#ffffff', 0.8 * (1 - ph)); ctx.fill()
        for dx, r in ((1220, 170), (1380, 210), (1540, 160), (1320, 120)):   # the snowbank swallowing the nose
            ellipse(ctx, dx, 1060, r, r * 0.75); src(ctx, '#ffffff'); ctx.fill_preserve(); src(ctx, '#b3e5fc'); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, -440, 1150, 300, 60, 26); fs(ctx, '#e53935', lw=6)   # the red sled with a coiled rope
        for k in range(3): ellipse(ctx, -120 + k * 6, 1180, 60 - k * 14, 26 - k * 5); src(ctx, '#ffca28'); ctx.set_line_width(8); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#e1f5fe')
        _snowfall(ctx, t, 20, 9, 0.6, 30)
    elif name == 'cafe':   # a cosy coffee shop in winter: brick wall, big window on a snowy street, espresso machine steaming, hanging lamps
        vgrad(ctx, Y0, FLOOR_Y, '#a1665e', '#8d4f45')
        for yy in range(-300, FLOOR_Y, 60):
            for xx in range(-500 + (yy // 60 % 2) * 60, 1580, 120): rrect(ctx, xx + 4, yy + 4, 112, 52, 4); src(ctx, '#b5735f'); ctx.fill()
        rrect(ctx, 650, 380, 600, 560, 10); fs(ctx, '#cfe8f7', '#3e2723', 18)
        for k in range(6):   # little buildings across the street, through the window
            rrect(ctx, 670 + k * 100, 700 - (k % 3) * 60, 90, 240 + (k % 3) * 60, 4); src(ctx, ['#ffcc80', '#c5e1a5', '#b39ddb'][k % 3]); ctx.fill()
        for k in range(18): ctx.arc(670 + (k * 83) % 560, 400 + ((k * 61) + t * 50) % 520, 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        ctx.rectangle(940, 380, 16, 560); src(ctx, '#3e2723'); ctx.fill()
        for lx in (-250, 250, 1400):   # hanging lamps
            ctx.move_to(lx, Y0); ctx.line_to(lx, 300); src(ctx, '#3e2723'); ctx.set_line_width(5); ctx.stroke()
            ctx.move_to(lx - 70, 380); ctx.line_to(lx - 30, 300); ctx.line_to(lx + 30, 300); ctx.line_to(lx + 70, 380); ctx.close_path(); fs(ctx, '#ffb300', lw=5); glow(ctx, lx, 420, 220, (1, 0.85, 0.5), 0.3)
        rrect(ctx, -480, 860, 900, 390, 10); fs(ctx, '#5d4037', lw=6)   # counter
        rrect(ctx, -500, 840, 940, 40, 8); fs(ctx, '#d7ccc8', lw=5)
        rrect(ctx, -350, 620, 300, 220, 20); fs(ctx, '#b0bec5', lw=6)   # espresso machine
        for k in range(2): rrect(ctx, -300 + k * 140, 760, 60, 30, 6); src(ctx, '#37474f'); ctx.fill()
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            ctx.arc(-200 + 15 * math.sin(t * 2 + k), 600 - ph * 160, 18 + ph * 16, 0, 6.3); src(ctx, '#ffffff', 0.5 * (1 - ph)); ctx.fill()
        for k in range(5): rrect(ctx, 30 + k * 70, 600, 50, 60, 10); fs(ctx, ['#ffffff', '#ef9a9a', '#80cbc4'][k % 3], lw=4)   # cups on a shelf
        rrect(ctx, 0, 670, 400, 20, 4); src(ctx, '#3e2723'); ctx.fill()
        for tx in (1350,):   # round table with a latte
            ellipse(ctx, tx, 1020, 170, 34); fs(ctx, '#795548', lw=5); ctx.rectangle(tx - 12, 1030, 24, 220); src(ctx, '#4e342e'); ctx.fill()
            rrect(ctx, tx - 40, 950, 80, 70, 14); fs(ctx, '#ffffff', lw=4); ellipse(ctx, tx, 955, 32, 8); src(ctx, '#d7a86e'); ctx.fill()
        floor_boards(ctx, '#8d6e63', '#6d4c41')
    elif name == 'plaza_night':   # the town square at night: a giant lit tree, lamp posts, lit windows all round, a bandstand with tiny musicians, snow
        vgrad(ctx, Y0, FLOOR_Y, '#0d1b3e', '#283593')
        x = -500
        while x < 1580:
            w = rng.uniform(200, 320); h = rng.uniform(500, 800)
            ctx.rectangle(x, FLOOR_Y - h, w - 10, h); src(ctx, rng.choice(['#3949ab', '#4527a0', '#1a237e'])); ctx.fill()
            for yy in range(int(FLOOR_Y - h + 40), FLOOR_Y - 120, 90):
                for xx in range(int(x + 20), int(x + w - 50), 70):
                    if rng.random() > 0.35: rrect(ctx, xx, yy, 36, 50, 4); ctx.set_source_rgba(1, 0.85, 0.5, 0.85); ctx.fill()
            x += w
        _xtree(ctx, 540, 1180, 1.25, t)
        glow(ctx, 540, 700, 600, (1, 0.9, 0.6), 0.18)
        rrect(ctx, 1160, 1000, 400, 40, 8); fs(ctx, '#eceff1', lw=5)   # bandstand
        ctx.move_to(1130, 760); ctx.line_to(1360, 640); ctx.line_to(1590, 760); ctx.close_path(); fs(ctx, '#c62828', lw=6)
        for lx in (1180, 1530): ctx.rectangle(lx, 760, 16, 240); src(ctx, '#eceff1'); ctx.fill()
        for k in range(3):
            mx = 1260 + k * 100; bob = 8 * math.sin(t * 8 + k)
            rrect(ctx, mx - 22, 900 + bob, 44, 100, 12); fs(ctx, ['#ffca28', '#26c6da', '#ec407a'][k], lw=4); ctx.arc(mx, 880 + bob, 20, 0, 6.3); fs(ctx, ['#ffdbac', '#8d5524', '#e0ac69'][k], lw=4)
            ctx.move_to(mx + 20, 920 + bob); ctx.line_to(mx + 50, 890 + bob); src(ctx, '#ffd54f'); ctx.set_line_width(10); ctx.stroke()
        for lx in (-380, 140, 950):   # lamp posts
            ctx.rectangle(lx - 8, 780, 16, 470); src(ctx, '#212121'); ctx.fill(); ctx.arc(lx, 770, 30, 0, 6.3); src(ctx, '#fff9c4'); ctx.fill(); glow(ctx, lx, 770, 160, (1, 0.95, 0.7), 0.35)
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#90a4ae')
        for y in range(FLOOR_Y, Y1, 120):
            for xx in range(-500 + (y // 120 % 2) * 120, 1600, 240): rrect(ctx, xx, y, 230, 110, 6); src(ctx, '#ffffff', 0.12); ctx.fill()
        _snowfall(ctx, t, 35, 3, 0.8, 50)
    elif name == 'xmas_office':   # the open-plan office on the last afternoon before the holidays: snowy dusk windows, desks with glowing blank screens, tinsel, a small sad tree
        vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#b0bec5')
        for k in range(3): window(ctx, -420 + k * 680, 400, 520, 420, '#5c6bc0', '#ff8a65', frame='#eceff1', t=t)
        for k in range(24): ctx.arc(-400 + (k * 137) % 2000, 410 + ((k * 53) + t * 45) % 400, 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
        for k in range(22): f = k / 21; ctx.arc(-480 + f * 2040, 360 + 30 * math.sin(f * 14), 18, 0, 6.3); src(ctx, ['#e53935', '#ffd54f', '#43a047'][k % 3]); ctx.fill()   # tinsel
        for k, dx in enumerate((-380, 300, 980)):   # desks with monitors (blank)
            rrect(ctx, dx - 230, 980, 460, 34, 6); fs(ctx, '#eceff1', lw=5)
            for lx in (-210, 190): ctx.rectangle(dx + lx, 1014, 20, 236); src(ctx, '#90a4ae'); ctx.fill()
            rrect(ctx, dx - 110, 830, 220, 140, 10); fs(ctx, '#37474f', lw=5); rrect(ctx, dx - 96, 844, 192, 112, 6); src(ctx, '#4fc3f7', 0.7 + 0.2 * math.sin(t * 2 + k)); ctx.fill()
            ctx.rectangle(dx - 10, 970, 20, 12); src(ctx, '#37474f'); ctx.fill()
        _pine(ctx, 1450, 1250, 0.55, snow=False)   # a small sad office tree with one bauble
        ctx.arc(1470, 1180, 14, 0, 6.3); src(ctx, '#e53935'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#78909c', '#546e7a')
        for y in range(FLOOR_Y, Y1, 140):
            for xx in range(-500, 1600, 140): ctx.rectangle(xx, y, 136, 136); src(ctx, '#ffffff', 0.05 if (xx // 140 + y // 140) % 2 else 0.0); ctx.fill()
    elif name == 'beach_resort':   # a sunny beach resort: turquoise sea with rolling waves, palms, a striped umbrella and loungers, a pool with a bobbing pink flamingo float
        vgrad(ctx, Y0, 700, '#4fc3f7', '#e1f5fe')
        ctx.arc(1200, 120, 100, 0, 6.3); src(ctx, '#fff176'); ctx.fill(); glow(ctx, 1200, 120, 320, (1, 1, 0.7), 0.35)
        vgrad(ctx, 700, 960, '#00acc1', '#4dd0e1')
        for k in range(5):
            yy = 740 + k * 45
            ctx.move_to(X0, yy)
            for xx in range(X0, X1 + 40, 40): ctx.line_to(xx, yy + 8 * math.sin(xx / 60 + t * 2 + k))
            src(ctx, '#ffffff', 0.5); ctx.set_line_width(5); ctx.stroke()
        ctx.rectangle(X0, 960, X1 - X0, FLOOR_Y - 960); src(ctx, '#ffe0a3'); ctx.fill()
        for i, px in enumerate((-430, 1450)): _palm(ctx, px, 1250, 1.05, t, i)
        rrect(ctx, 370, 1030, 340, 170, 40); fs(ctx, '#4dd0e1', '#ffffff', 10)   # pool with a flamingo float
        bob = 8 * math.sin(t * 2)
        ellipse(ctx, 500, 1110 + bob, 100, 36); fs(ctx, '#f48fb1', lw=5)
        ctx.move_to(540, 1100 + bob); ctx.curve_to(600, 1050 + bob, 540, 990 + bob, 590, 960 + bob); src(ctx, '#f48fb1'); ctx.set_line_width(26); ctx.stroke()
        ctx.arc(595, 955 + bob, 26, 0, 6.3); fs(ctx, '#f48fb1', lw=4); ctx.move_to(615, 955 + bob); ctx.line_to(645, 968 + bob); src(ctx, '#212121'); ctx.set_line_width(10); ctx.stroke()
        ctx.move_to(-120, 1250); ctx.line_to(-80, 760); src(ctx, '#eeeeee'); ctx.set_line_width(14); ctx.stroke()   # umbrella
        for k in range(6):
            a0 = math.pi + k * math.pi / 6; a1 = a0 + math.pi / 6
            ctx.move_to(-80, 760); ctx.arc(-80, 800, 300, a0, a1); ctx.close_path(); src(ctx, '#ff7043' if k % 2 else '#ffffff'); ctx.fill()
        for cx in (-300, 1250):   # loungers
            ctx.move_to(cx - 130, 1190); ctx.line_to(cx + 80, 1190); ctx.line_to(cx + 150, 1100); src(ctx, '#ffffff'); ctx.set_line_width(30); ctx.stroke()
            for lx in (-110, 60): ctx.rectangle(cx + lx, 1195, 12, 55); src(ctx, '#90a4ae'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#ffe0a3', '#ffcc80')
        for k in range(14): ctx.save(); ctx.translate(-400 + (k * 181) % 1900, FLOOR_Y + 120 + (k * 97) % 700); ctx.arc(0, 0, 10, 0, 3.14); src(ctx, '#ffb74d'); ctx.fill(); ctx.restore()   # shells
    elif name in ('bakery', 'bakery_boxes'):   # 22 Dec 2026: Basil's tiny corner bakery: cream walls, red-striped window, the loaf-and-star mark, bread shelves, glowing oven, a glass counter of cakes ('bakery_boxes' adds towers of white boxes)
        _bakery_room(ctx, t, rng, boxes=name == 'bakery_boxes')
    elif name in ('hotel_kitchen', 'hotel_kitchen_boxes'):   # 22 Dec 2026: the grand hotel's giant steel kitchen: hoods, a rail of swinging pans, a row of ovens ('..._boxes': an open walk-in fridge stacked with Basil's boxes)
        _steel_kitchen(ctx, t, boxes=name == 'hotel_kitchen_boxes')
    elif name == 'hotel_lobby':   # 22 Dec 2026: a grand hotel lobby: marble columns, a twinkling gold chandelier, tall arched windows, a gold desk with a bell, a giant tree, red carpet
        vgrad(ctx, Y0, FLOOR_Y, '#f3ead8', '#e2d2b4')
        for ax in (-300, 1380):   # arched windows
            ctx.move_to(ax - 130, 1100); ctx.line_to(ax - 130, 560); ctx.arc(ax, 560, 130, math.pi, 0); ctx.line_to(ax + 130, 1100); ctx.close_path(); fs(ctx, '#1a237e', '#c9a227', 12)
            for k in range(6): ctx.arc(ax - 100 + (k * 47) % 200, 500 + ((k * 131 + t * 50) % 580), 5, 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
        for cx in (-60, 280, 800, 1140):   # marble columns
            ctx.rectangle(cx - 55, 360, 110, 890); fs(ctx, '#fafafa', lw=6)
            for k in range(3): ctx.move_to(cx - 30 + k * 30, 380); ctx.line_to(cx - 30 + k * 30, 1230); src(ctx, '#d7ccc8'); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, cx - 75, 330, 150, 40, 6); fs(ctx, '#c9a227', lw=5); rrect(ctx, cx - 75, 1210, 150, 40, 6); fs(ctx, '#c9a227', lw=5)
        ctx.move_to(540, Y0); ctx.line_to(540, 430); src(ctx, '#c9a227'); ctx.set_line_width(8); ctx.stroke()   # chandelier
        for ring, (rr, yy) in enumerate(((210, 520), (150, 580), (90, 630))):
            ellipse(ctx, 540, yy, rr, 26); src(ctx, '#c9a227'); ctx.set_line_width(8); ctx.stroke()
            for k in range(10 - ring * 2):
                a = k / (10 - ring * 2) * 6.283; xx = 540 + rr * math.cos(a); y2 = yy + 26 * math.sin(a) + 30
                ctx.move_to(xx, y2 - 30); ctx.line_to(xx - 10, y2); ctx.line_to(xx, y2 + 22); ctx.line_to(xx + 10, y2); ctx.close_path(); src(ctx, '#e1f5fe'); ctx.fill()
                tw = 0.5 + 0.5 * math.sin(t * 5 + k * 1.7 + ring); glow(ctx, xx, y2, 30, (1, 1, 0.85), 0.5 * tw)
        glow(ctx, 540, 580, 380, (1, 0.9, 0.6), 0.25)
        rrect(ctx, 330, 1040, 420, 210, 16); fs(ctx, '#c9a227', lw=7); rrect(ctx, 350, 1060, 380, 40, 10); src(ctx, '#fff3c4'); ctx.fill()
        ctx.arc(640, 1040, 24, math.pi, 0); fs(ctx, '#ffd54f', lw=5)   # desk bell
        _xtree(ctx, 1480, 1250, 1.15, t)
        vgrad(ctx, FLOOR_Y, Y1, '#e9dcc3', '#d8c4a0')
        ctx.move_to(260, FLOOR_Y); ctx.line_to(820, FLOOR_Y); ctx.line_to(1100, Y1); ctx.line_to(-20, Y1); ctx.close_path(); src(ctx, '#b71c1c'); ctx.fill()
    elif name == 'xmas_kitchen':   # 22 Dec 2026: a family kitchen on Christmas Eve: teal walls, white cabinets with garland, a snowy night window, oven, a big stand mixer, fridge
        vgrad(ctx, Y0, FLOOR_Y, '#4db6ac', '#80cbc4')
        for k in range(5): rrect(ctx, -460 + k * 220, 380, 200, 260, 10); fs(ctx, '#ffffff', lw=6)   # upper cabinets
        ctx.move_to(-480, 370)
        for k in range(22): ctx.curve_to(-480 + k * 50 + 15, 410, -480 + k * 50 + 35, 410, -480 + (k + 1) * 50, 370)
        src(ctx, '#2e7d32'); ctx.set_line_width(22); ctx.stroke()
        for k in range(11): ctx.arc(-455 + k * 100, 400, 12, 0, 6.3); src(ctx, ['#e53935', '#fdd835'][k % 2]); ctx.fill()
        window(ctx, 640, 420, 340, 300, '#0d1b3a', '#283593', frame='#ffffff', night=True, t=t)
        for k in range(8): ctx.arc(660 + (k * 43) % 300, 430 + ((k * 89 + t * 50) % 290), 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
        rrect(ctx, -480, 900, 1540, 350, 10); fs(ctx, '#eceff1', lw=7); ctx.rectangle(-480, 900, 1540, 40); fs(ctx, '#8d6e63', lw=5)   # counter
        for k in range(6): rrect(ctx, -450 + k * 250, 970, 220, 250, 8); src(ctx, '#cfd8dc'); ctx.set_line_width(5); ctx.stroke()
        rrect(ctx, 380, 950, 300, 300, 12); fs(ctx, '#455a64', lw=6); rrect(ctx, 410, 1010, 240, 150, 10); fs(ctx, '#ff8f00', lw=5); glow(ctx, 530, 1080, 120, (1, 0.6, 0.2), 0.2)
        rrect(ctx, 100, 760, 110, 140, 30); fs(ctx, '#e53935', lw=6); ellipse(ctx, 120, 760, 90, 24); fs(ctx, '#e53935', lw=6); ellipse(ctx, 150, 860, 60, 30); fs(ctx, '#cfd8dc', lw=5)   # stand mixer
        rrect(ctx, 700, 770, 230, 130, 18); fs(ctx, '#ef6c00', lw=6); ctx.arc(760, 835, 40, 0, 6.3); fs(ctx, '#4e342e', lw=4); ctx.arc(870, 835, 22, 0, 6.3); fs(ctx, '#ffe082', lw=4)   # the radio
        ctx.move_to(890, 770); ctx.line_to(950, 660); src(ctx, '#9e9e9e'); ctx.set_line_width(6); ctx.stroke()
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1; nx = 820 + 40 * math.sin(ph * 6 + k); ny = 760 - ph * 260
            ellipse(ctx, nx, ny, 16, 12, -0.4); src(ctx, '#1b1418', 1 - ph); ctx.fill(); ctx.rectangle(nx + 12, ny - 55, 6, 55); ctx.fill()
        rrect(ctx, 1180, 480, 360, 770, 26); fs(ctx, '#fafafa', lw=7); ctx.move_to(1180, 820); ctx.line_to(1540, 820); src(ctx, '#1b1418'); ctx.set_line_width(5); ctx.stroke()   # fridge
        for yy in (600, 900): rrect(ctx, 1210, yy, 18, 120, 8); src(ctx, '#90a4ae'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#e0e0e0')
        for k in range(-5, 16):
            for j in range(8):
                if (k + j) % 2: ctx.rectangle(k * 120, FLOOR_Y + j * 120, 120, 120); src(ctx, '#b0bec5', 0.6); ctx.fill()
    elif name == 'kitchen_1985':   # 22 Dec 2026: the same family kitchen in 1985: brown wood panelling, orange flower wallpaper, an avocado fridge, a boxy TV with rabbit ears, a wall phone with a curly cord
        vgrad(ctx, Y0, 900, '#ffcc80', '#ffb74d')
        for k in range(12):
            for j in range(7):
                cx = -440 + k * 180 + (j % 2) * 90; cy = -240 + j * 170
                for a in range(5): ctx.arc(cx + 26 * math.cos(a * 1.257), cy + 26 * math.sin(a * 1.257), 18, 0, 6.3); src(ctx, '#e65100', 0.55); ctx.fill()
                ctx.arc(cx, cy, 12, 0, 6.3); src(ctx, '#795548'); ctx.fill()
        ctx.rectangle(X0, 900, X1 - X0, 350); src(ctx, '#795548'); ctx.fill()
        for x in range(-500, 1600, 70): ctx.move_to(x, 900); ctx.line_to(x, 1250); src(ctx, '#4e342e'); ctx.set_line_width(4); ctx.stroke()
        rrect(ctx, -480, 860, 700, 60, 8); fs(ctx, '#a1887f', lw=6)   # counter top
        rrect(ctx, -380, 640, 280, 220, 30); fs(ctx, '#6d4c41', lw=7); rrect(ctx, -350, 670, 170, 150, 40); fs(ctx, '#90a4ae', lw=5)   # boxy TV
        for k in (-1, 1): ctx.move_to(-240, 640); ctx.line_to(-240 + k * 110, 480); src(ctx, '#9e9e9e'); ctx.set_line_width(6); ctx.stroke()
        ctx.arc(-150, 720, 12, 0, 6.3); ctx.arc(-150, 780, 12, 0, 6.3); src(ctx, '#ffca28'); ctx.fill()
        rrect(ctx, 690, 560, 110, 180, 16); fs(ctx, '#fff59d', lw=6)   # wall phone with a curly cord
        ctx.move_to(745, 740)
        for k in range(14): ctx.curve_to(745 + 30, 750 + k * 16, 745 - 30, 758 + k * 16, 745, 766 + k * 16)
        src(ctx, '#fff59d'); ctx.set_line_width(7); ctx.stroke()
        rrect(ctx, 1180, 420, 360, 830, 30); fs(ctx, '#9e9d24', lw=7); ctx.move_to(1180, 760); ctx.line_to(1540, 760); src(ctx, '#1b1418'); ctx.set_line_width(5); ctx.stroke()   # avocado fridge
        for yy in (560, 880): rrect(ctx, 1210, yy, 18, 120, 8); src(ctx, '#e0e0e0'); ctx.fill()
        ctx.move_to(540, Y0); ctx.line_to(540, 380); src(ctx, '#4e342e'); ctx.set_line_width(5); ctx.stroke()   # orange pendant lamp
        ctx.move_to(440, 470); ctx.curve_to(440, 360, 640, 360, 640, 470); ctx.close_path(); fs(ctx, '#ff6d00', lw=6); glow(ctx, 540, 480, 200, (1, 0.7, 0.3), 0.35)
        vgrad(ctx, FLOOR_Y, Y1, '#a1887f', '#8d6e63')
        for k in range(-5, 16):
            for j in range(8):
                if (k + j) % 2: ctx.rectangle(k * 120, FLOOR_Y + j * 120, 120, 120); src(ctx, '#e65100', 0.35); ctx.fill()
    elif name == 'car_lot':   # 22 Dec 2026: a car rental lot on a crisp winter day: a little glass office with a key icon, bunting, a row of plain cars, one shiny red sports car in the middle
        vgrad(ctx, Y0, FLOOR_Y, '#81d4fa', '#e1f5fe')
        for i in range(3):
            cx = -300 + ((i * 640 + t * 14) % 2200)
            for dx, r in ((0, 46), (50, 60), (110, 40)): ctx.arc(cx + dx, 150 + i * 80, r, 0, 6.3)
            src(ctx, '#ffffff', 0.9); ctx.fill()
        ctx.move_to(X0, 900); ctx.curve_to(200, 820, 800, 860, X1, 800); ctx.line_to(X1, 1000); ctx.line_to(X0, 1000); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()   # snowy hills
        rrect(ctx, -470, 620, 420, 420, 10); fs(ctx, '#eceff1', lw=7); rrect(ctx, -440, 680, 360, 230, 8); fs(ctx, '#b3e5fc', lw=5)   # the office
        ctx.arc(-260, 560, 60, 0, 6.3); fs(ctx, '#ffca28', lw=6); ctx.arc(-260, 560, 20, 0, 6.3); src(ctx, '#eceff1'); ctx.fill(); rrect(ctx, -220, 548, 120, 24, 6); fs(ctx, '#ffca28', lw=5)   # key icon
        ctx.move_to(X0, 520)
        for k in range(10): ctx.curve_to(X0 + k * 210 + 70, 580, X0 + k * 210 + 140, 580, X0 + (k + 1) * 210, 520)
        src(ctx, '#616161'); ctx.set_line_width(4); ctx.stroke()
        for k in range(30):
            fx = X0 + k * 70 + 35; fy = 545 + 22 * math.sin((k % 3) * 1.0) ; sw = 6 * math.sin(t * 3 + k)
            ctx.move_to(fx - 20, fy); ctx.line_to(fx + 20, fy); ctx.line_to(fx + sw, fy + 50); ctx.close_path(); src(ctx, ['#e53935', '#fdd835', '#1e88e5', '#43a047'][k % 4]); ctx.fill()
        ctx.rectangle(X0, 1000, X1 - X0, 250); src(ctx, '#78909c'); ctx.fill()
        for x in range(-400, 1600, 260): ctx.rectangle(x, 1080, 14, 170); src(ctx, '#ffffff', 0.8); ctx.fill()
        for k, (cx, col) in enumerate(((-180, '#90a4ae'), (150, '#bcaaa4'), (1420, '#a5d6a7'))): _car(ctx, cx, 1170, 0.55, col, t, suds=False)
        _sports(ctx, 880, 1235, 0.7, '#e53935', t)
        vgrad(ctx, FLOOR_Y, Y1, '#90a4ae', '#78909c')
    elif name == 'grandma_drive':   # 22 Dec 2026: outside Grandma's house on a snowy evening: warm windows, a wreath, string lights; the red sports car and Ama's green hatchback with one blue door on the drive
        vgrad(ctx, Y0, FLOOR_Y, '#1a237e', '#5c6bc0')
        for k in range(30): r2 = random.Random(k); ctx.arc(r2.uniform(X0, X1), r2.uniform(Y0, 300), 3, 0, 6.3); src(ctx, '#ffffff', 0.6 + 0.4 * math.sin(t * 2 + k)); ctx.fill()
        ctx.move_to(-120, 380); ctx.line_to(540, 60); ctx.line_to(1200, 380); ctx.close_path(); fs(ctx, '#6d4c41', lw=8)   # the house
        ctx.move_to(-120, 380); ctx.line_to(540, 60); ctx.line_to(1200, 380); src(ctx, '#ffffff'); ctx.set_line_width(26); ctx.stroke()
        ctx.rectangle(-60, 380, 1200, 700); fs(ctx, '#ffcc80', lw=8)
        for wx in (40, 830):
            rrect(ctx, wx, 470, 230, 230, 8); fs(ctx, '#ffe082', '#5d4037', 10); glow(ctx, wx + 115, 585, 190, (1, 0.85, 0.5), 0.35)
            ctx.rectangle(wx + 109, 470, 12, 230); ctx.rectangle(wx, 579, 230, 12); src(ctx, '#5d4037'); ctx.fill()
        rrect(ctx, 450, 640, 180, 440, 10); fs(ctx, '#c62828', lw=7); ctx.arc(540, 560, 60, 0, 6.3); src(ctx, '#2e7d32'); ctx.set_line_width(26); ctx.stroke(); ctx.arc(540, 520, 14, 0, 6.3); src(ctx, '#e53935'); ctx.fill()
        _string_lights(ctx, t, y0=390, amp=30)
        ctx.move_to(X0, 1080); ctx.line_to(X1, 1080); ctx.line_to(X1, 1250); ctx.line_to(X0, 1250); ctx.close_path(); src(ctx, '#eceff1'); ctx.fill()   # snowy drive
        for k, sx in enumerate((-460, 1380, 1520)): _pine(ctx, sx, 1080, 0.9 + 0.1 * k)
        _hatch(ctx, 540, 1085, 0.5, t)   # up the drive, between the cousins
        _sports(ctx, 540, 1245, 0.6, '#e53935', t)
        vgrad(ctx, FLOOR_Y, Y1, '#ffffff', '#e3f2fd')
        _snowfall(ctx, t, 22, 13, 0.6, 30)
    elif name == 'gift_shop':   # 23 Dec 2026: a glossy gift shop: cream walls, glass shelves of wrapped boxes, a spotlit gold plinth, a modest mug shelf
        vgrad(ctx, Y0, FLOOR_Y, '#fff8e1', '#ffecb3')
        for k in range(3):
            sx = -470 + k * 360; ctx.rectangle(sx, 420, 300, 12); ctx.rectangle(sx, 640, 300, 12); src(ctx, '#90a4ae'); ctx.fill()
            for j, yy in enumerate((420, 640)):
                for b in range(3):
                    c = ['#e53935', '#1e88e5', '#43a047', '#8e24aa', '#fb8c00'][(k + j + b) % 5]; bw = 70 + 10 * ((b + k) % 2)
                    rrect(ctx, sx + 20 + b * 95, yy - 90, bw, 90, 6); fs(ctx, c, lw=5); ctx.rectangle(sx + 20 + b * 95 + bw / 2 - 6, yy - 90, 12, 90); src(ctx, '#fff59d'); ctx.fill()
        for k in range(4): ctx.arc(1180 + k * 100, 580, 34, 0, 6.3); fs(ctx, ['#ffffff', '#b3e5fc', '#f8bbd0', '#c8e6c9'][k], lw=5); rrect(ctx, 1150 + k * 100, 580, 60, 70, 10); fs(ctx, ['#ffffff', '#b3e5fc', '#f8bbd0', '#c8e6c9'][k], lw=5)   # mugs
        ctx.rectangle(1140, 650, 420, 14); src(ctx, '#90a4ae'); ctx.fill()
        rrect(ctx, 440, 1060, 200, 190, 10); fs(ctx, '#ffca28', lw=6); glow(ctx, 540, 900, 260, (1, 0.85, 0.3), 0.3)   # gold plinth
        for k in range(6): ctx.arc(540 + 140 * math.cos(t * 1.5 + k), 760 + 60 * math.sin(t * 1.5 + k), 7, 0, 6.3); src(ctx, '#ffe082', 0.8); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#d7ccc8', '#bcaaa4')
        for k in range(-5, 16): ctx.move_to(k * 120, FLOOR_Y); ctx.line_to(k * 120 - 300, Y1); src(ctx, '#a1887f'); ctx.set_line_width(3); ctx.stroke()
    elif name == 'swap_room':   # 23 Dec 2026: Grandma's living room for the gift swap: plum walls, garland, a brick fireplace, a ring of mismatched chairs, a pile of small presents
        vgrad(ctx, Y0, FLOOR_Y, '#6a1b9a', '#8e24aa')
        for k in range(14): ctx.arc(-460 + k * 150, 300 + 20 * math.sin(k), 22, 0, 6.3); src(ctx, ['#ffd54f', '#ef5350', '#81c784'][k % 3]); ctx.fill()
        rrect(ctx, 330, 560, 420, 520, 10); fs(ctx, '#bf360c', lw=7)
        for j in range(8):
            for k in range(5): ctx.rectangle(340 + k * 84 + (j % 2) * 40, 570 + j * 64, 80, 60); src(ctx, '#8d2e0e', 0.5); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, 430, 820, 220, 260, 60); src(ctx, '#1b1418'); ctx.fill()
        for k in range(3): ctx.move_to(470 + k * 60, 1060); ctx.curve_to(450 + k * 60, 980, 500 + k * 60 + 20 * math.sin(t * 6 + k), 940, 480 + k * 60, 880); ctx.curve_to(520 + k * 60, 960, 530 + k * 60, 1000, 510 + k * 60, 1060); fs(ctx, '#ff9800', lw=3)
        rrect(ctx, 300, 530, 480, 40, 8); fs(ctx, '#5d4037', lw=6)
        for cx, col in ((-280, '#26a69a'), (20, '#ffca28'), (1060, '#ef5350'), (1360, '#42a5f5')):   # mismatched chairs
            rrect(ctx, cx - 90, 760, 180, 260, 30); fs(ctx, col, lw=6); rrect(ctx, cx - 110, 1000, 220, 80, 20); fs(ctx, shade(col, 0.85), lw=6)
            for lx in (-90, 70): ctx.rectangle(cx + lx, 1080, 20, 170); src(ctx, '#4e342e'); ctx.fill()
        for k, (gx, gy, gw, col) in enumerate(((-420, 1250, 120, '#e53935'), (-260, 1250, 90, '#43a047'), (1180, 1250, 110, '#1e88e5'), (1340, 1250, 80, '#fdd835'))):
            rrect(ctx, gx, gy - gw, gw, gw, 8); fs(ctx, col, lw=5); ctx.rectangle(gx + gw / 2 - 7, gy - gw, 14, gw); src(ctx, '#ffffff'); ctx.fill()
        for k, (px, col, sk, hc) in enumerate(((-280, '#ef5350', '#f1c27d', '#eeeeee'), (20, '#5c6bc0', '#8d5524', '#212121'), (1060, '#ffb300', '#ffdbac', '#6d4c41'), (1360, '#26a69a', '#c68642', '#9e9e9e'))):   # relatives in the chairs, watching
            lean = 8 * math.sin(t * 1.5 + k); rrect(ctx, px - 50 + lean, 860, 100, 150, 36); fs(ctx, col, lw=6)
            ctx.arc(px + lean, 815, 46, 0, 6.3); fs(ctx, sk, lw=5); ctx.arc(px + lean, 805, 46, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); fs(ctx, hc, lw=4)
            for s_ in (-1, 1): ctx.arc(px + lean + s_ * 15, 815, 7, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
            ctx.arc(px + lean, 836, 10, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()   # a little 'ooh'
        vgrad(ctx, FLOOR_Y, Y1, '#a1887f', '#8d6e63'); ellipse(ctx, 540, 1500, 900, 180); src(ctx, '#c62828', 0.55); ctx.fill()
    elif name in ('dad_den', 'dad_den_dark'):   # 23 Dec 2026: Dad's den: wood panels, a big wall TV high in the middle (a fishing show; `_dark` = screen off), a brown recliner at the right, a lamp, a mounted fishing rod
        vgrad(ctx, Y0, FLOOR_Y, '#8d6e63', '#a1887f') if name == 'dad_den' else vgrad(ctx, Y0, FLOOR_Y, '#4e342e', '#5d4037')
        for x in range(-500, 1600, 90): ctx.move_to(x, Y0); ctx.line_to(x, FLOOR_Y); src(ctx, '#5d4037', 0.5); ctx.set_line_width(5); ctx.stroke()
        _tv(ctx, 300, 240, 480, 290, t, on=(name == 'dad_den'))
        ctx.move_to(-440, 330); ctx.line_to(140, 260); src(ctx, '#3e2723'); ctx.set_line_width(10); ctx.stroke(); ctx.arc(-440, 330, 18, 0, 6.3); fs(ctx, '#9e9e9e', lw=4)   # fishing rod on the wall
        rrect(ctx, 1180, 760, 330, 320, 60); fs(ctx, '#795548', lw=7); rrect(ctx, 1140, 960, 410, 140, 40); fs(ctx, '#6d4c41', lw=7)   # recliner
        rrect(ctx, 1150, 1100, 60, 150, 10); rrect(ctx, 1480, 1100, 60, 150, 10); src(ctx, '#3e2723'); ctx.fill()
        ctx.rectangle(-330, 700, 16, 550); src(ctx, '#424242'); ctx.fill(); ctx.move_to(-410, 700); ctx.line_to(-240, 700); ctx.line_to(-280, 580); ctx.line_to(-370, 580); ctx.close_path(); fs(ctx, '#ffe082', lw=6)
        if name == 'dad_den': glow(ctx, -322, 720, 220, (1, 0.9, 0.6), 0.25)
        vgrad(ctx, FLOOR_Y, Y1, '#6d4c41', '#5d4037'); ellipse(ctx, 540, 1450, 760, 150); src(ctx, '#33691e', 0.6); ctx.fill()
        if name == 'dad_den_dark': ctx.rectangle(X0, Y0, X1 - X0, Y1 - Y0); src(ctx, '#000000', 0.25); ctx.fill()
    elif name == 'tiny_flat':   # 23 Dec 2026: a very small first flat: one round window, a folded mattress on the floor, one pot on a hot plate, a bare bulb
        vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#eceff1')
        for k in range(9): ctx.move_to(-480 + k * 240, 200 + 30 * (k % 2)); ctx.line_to(-430 + k * 240, 300); src(ctx, '#b0bec5'); ctx.set_line_width(4); ctx.stroke()   # cracks
        ctx.arc(540, 420, 130, 0, 6.3); fs(ctx, '#90caf9', '#ffffff', 16); ctx.arc(540, 420, 130, 0, 6.3); src(ctx, '#546e7a'); ctx.set_line_width(6); ctx.stroke()
        ctx.move_to(540, Y0); ctx.line_to(540, 150 + 10 * math.sin(t * 1.4)); src(ctx, '#424242'); ctx.set_line_width(4); ctx.stroke()
        ctx.arc(540 + 14 * math.sin(t * 1.4), 180, 26, 0, 6.3); fs(ctx, '#fff59d', lw=4); glow(ctx, 540, 180, 200, (1, 1, 0.7), 0.25)
        rrect(ctx, 760, 1150, 380, 90, 20); fs(ctx, '#90a4ae', lw=6); rrect(ctx, 780, 1090, 340, 70, 20); fs(ctx, '#b0bec5', lw=6)   # folded mattress
        rrect(ctx, 400, 1060, 200, 190, 10); fs(ctx, '#795548', lw=6); rrect(ctx, 415, 1025, 170, 36, 6); fs(ctx, '#424242', lw=5)
        rrect(ctx, 445, 935, 110, 90, 20); fs(ctx, '#b0bec5', lw=6)   # the one pot
        for k in range(3): ph = (t * 0.5 + k / 3) % 1; ctx.arc(500 + 20 * math.sin(ph * 8), 915 - ph * 160, 12 + 10 * ph, 0, 6.3); src(ctx, '#ffffff', 0.6 * (1 - ph)); ctx.fill()
        floor_boards(ctx, '#bcaaa4', '#a1887f')
    elif name == 'pizza_shop':   # 23 Dec 2026: a corner pizza shop at night: red tiles, a brick oven glowing, a big pizza on the table between the friends, a dark window with snow
        vgrad(ctx, Y0, FLOOR_Y, '#fbe9e7', '#ffccbc')
        for j in range(4):
            for k in range(18): ctx.rectangle(-500 + k * 120, 880 + j * 92, 116, 88); src(ctx, '#c62828' if (j + k) % 2 else '#ffffff'); ctx.fill()
        window(ctx, -440, 360, 420, 360, '#0d1b3a', '#283593', frame='#5d4037', night=True, t=t)
        for k in range(8): ctx.arc(-420 + (k * 53) % 380, 380 + ((k * 77 + t * 40) % 330), 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
        ctx.move_to(1100, 880); ctx.line_to(1100, 520); ctx.curve_to(1100, 300, 1560, 300, 1560, 520); ctx.line_to(1560, 880); ctx.close_path(); fs(ctx, '#a1887f', lw=8)
        ctx.arc(1330, 720, 120, math.pi, 0); ctx.line_to(1450, 820); ctx.line_to(1210, 820); ctx.close_path(); src(ctx, '#1b1418'); ctx.fill(); glow(ctx, 1330, 760, 160, (1, 0.5, 0.1), 0.45 + 0.1 * math.sin(t * 5))
        rrect(ctx, 380, 1020, 320, 30, 8); fs(ctx, '#5d4037', lw=6); ctx.rectangle(525, 1050, 30, 200); src(ctx, '#3e2723'); ctx.fill()   # table between them
        ellipse(ctx, 540, 1000, 150, 40); fs(ctx, '#ffb74d', lw=6); ellipse(ctx, 540, 996, 126, 30); src(ctx, '#e53935'); ctx.fill()
        for k in range(6): ellipse(ctx, 470 + k * 28, 990 + 10 * ((k % 2) - 0.5), 12, 6); src(ctx, '#fff59d'); ctx.fill()
        rrect(ctx, 560, 930, 26, 60, 8); fs(ctx, '#e53935', lw=4)   # the ketchup
        vgrad(ctx, FLOOR_Y, Y1, '#8d6e63', '#795548')
    elif name == 'karaoke_room':   # 23 Dec 2026: a private karaoke room: deep blue, a big screen with drifting waves and a bouncing ball, a disco ball throwing spots, a curved sofa, two mic stands
        vgrad(ctx, Y0, FLOOR_Y, '#1a237e', '#311b92')
        for k in range(26):
            a = t * 0.8 + k * 0.7; ctx.arc(540 + 900 * math.cos(a) * ((k % 5) / 5 + 0.2), 500 + 420 * math.sin(a * 1.3), 18, 0, 6.3); src(ctx, ['#ff4081', '#40c4ff', '#ffff00', '#69f0ae'][k % 4], 0.5); ctx.fill()
        rrect(ctx, 260, 430, 560, 330, 14); fs(ctx, '#000000', lw=7); ctx.save(); ctx.rectangle(270, 440, 540, 310); ctx.clip()
        vgrad(ctx, 440, 750, '#7c4dff', '#ff4081', 270, 810)
        for w in range(3):
            ctx.move_to(270, 640 + w * 40)
            for k in range(12): ctx.line_to(270 + k * 50, 640 + w * 40 + 18 * math.sin(t * 2 + k * 0.8 + w))
            src(ctx, '#ffffff', 0.5); ctx.set_line_width(6); ctx.stroke()
        ctx.arc(330 + (t * 160) % 460, 560 - 60 * abs(math.sin(t * 4)), 18, 0, 6.3); src(ctx, '#ffeb3b'); ctx.fill(); ctx.restore()
        ctx.move_to(540, Y0); ctx.line_to(540, 160); src(ctx, '#9e9e9e'); ctx.set_line_width(4); ctx.stroke(); ctx.arc(540, 220, 60, 0, 6.3); fs(ctx, '#cfd8dc', lw=5)
        for k in range(8): ctx.arc(540 + 40 * math.cos(t * 2 + k), 220 + 40 * math.sin(k), 9, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, -480, 960, 520, 200, 60); fs(ctx, '#d81b60', lw=7); rrect(ctx, -480, 880, 520, 120, 50); fs(ctx, '#ad1457', lw=7)   # sofa
        rrect(ctx, 1150, 960, 420, 200, 60); fs(ctx, '#d81b60', lw=7); rrect(ctx, 1150, 880, 420, 120, 50); fs(ctx, '#ad1457', lw=7)
        for k, (px, col, sk) in enumerate(((-400, '#ffca28', '#f1c27d'), (-180, '#66bb6a', '#8d5524'), (1230, '#42a5f5', '#ffdbac'), (1450, '#ab47bc', '#c68642'))):   # friends on the sofas, singing along
            bob = 14 * abs(math.sin(t * 4 + k)); rrect(ctx, px - 55, 830 - bob, 110, 150, 40); fs(ctx, col, lw=6)
            ctx.arc(px, 790 - bob, 48, 0, 6.3); fs(ctx, sk, lw=5); ctx.arc(px, 780 - bob, 48, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); fs(ctx, ['#3e2723', '#212121', '#f9a825', '#bf360c'][k], lw=4)
            for s_ in (-1, 1): ctx.arc(px + s_ * 16, 790 - bob, 6, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
            ctx.arc(px, 808 - bob, 14, 0.2, 2.94); src(ctx, '#1b1418'); ctx.set_line_width(5); ctx.stroke()
            ctx.move_to(px + 50, 870 - bob); ctx.line_to(px + 80 * (1 if k % 2 else -1) + 10, 760 - bob - 20 * math.sin(t * 6 + k)); src(ctx, sk); ctx.set_line_width(16); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, '#283593', '#1a237e')
        for k in range(-4, 14):
            for j in range(6): ctx.rectangle(k * 130, FLOOR_Y + j * 130, 128, 128); src(ctx, ['#ff4081', '#40c4ff', '#ffff00', '#69f0ae'][(k + j + int(t * 4)) % 4], 0.18); ctx.fill()
    elif name == 'cab_curb':   # 23 Dec 2026: a snowy city curb at night: brownstones with lit windows, a street lamp, a plain green cab waiting at the right, snow falling
        vgrad(ctx, Y0, FLOOR_Y, '#0d1b3a', '#283593')
        for k in range(5):
            bx = -500 + k * 430; ctx.rectangle(bx, 260, 420, 840); src(ctx, ['#6d4c41', '#8d6e63', '#5d4037', '#795548', '#6d4c41'][k]); ctx.fill()
            for j in range(3):
                for i in range(3):
                    lit = (k * 3 + j + i) % 4 != 0; rrect(ctx, bx + 40 + i * 130, 330 + j * 230, 90, 140, 6); src(ctx, '#ffe082' if lit else '#263238'); ctx.fill()
        ctx.rectangle(X0, 1100, X1 - X0, 150); src(ctx, '#90a4ae'); ctx.fill(); ctx.rectangle(X0, 1100, X1 - X0, 16); src(ctx, '#eceff1'); ctx.fill()
        ctx.rectangle(-40, 520, 20, 580); src(ctx, '#37474f'); ctx.fill(); ellipse(ctx, -30, 510, 50, 26); fs(ctx, '#ffe082', lw=5); glow(ctx, -30, 560, 240, (1, 0.9, 0.5), 0.3)
        _car(ctx, 1320, 1240, 0.7, '#2e7d32', t, suds=False); rrect(ctx, 1260, 980, 90, 34, 8); fs(ctx, '#fdd835', lw=5)   # the cab (roof light, no lettering)
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8dc', '#b0bec5'); _snowfall(ctx, t, 30, 9, 0.75, 40)
    elif name == 'notebook_flat':   # 23 Dec 2026: Otis's neat flat on New Year's Eve: pale green walls, a desk with a lamp, and leaning towers of plain notebooks everywhere, a big tower in the middle gap
        vgrad(ctx, Y0, FLOOR_Y, '#dcedc8', '#f1f8e9')
        window(ctx, -460, 360, 340, 320, '#0d1b3a', '#4527a0', frame='#ffffff', night=True, t=t)
        for k in range(5): ph = (t * 0.4 + k / 5) % 1; ctx.arc(-420 + k * 60, 640 - ph * 260, 8 + 30 * ph * (k % 2), 0, 6.3); src(ctx, ['#ff4081', '#ffeb3b', '#40c4ff'][k % 3], 1 - ph); ctx.set_line_width(4); ctx.stroke()   # fireworks
        rrect(ctx, 1150, 940, 400, 30, 6); fs(ctx, '#8d6e63', lw=6)
        for lx in (1170, 1510): ctx.rectangle(lx, 970, 20, 280); src(ctx, '#5d4037'); ctx.fill()
        ctx.move_to(1460, 940); ctx.line_to(1440, 800); ctx.line_to(1380, 780); src(ctx, '#37474f'); ctx.set_line_width(8); ctx.stroke(); ellipse(ctx, 1370, 790, 50, 26); fs(ctx, '#ffca28', lw=5)
        for k, (nx, n) in enumerate(((-400, 16), (-250, 22), (-120, 12), (540, 26), (1220, 8), (1330, 18), (1480, 24))): _notebooks(ctx, nx, 1250 if nx != 1220 else 940, n, k)
        floor_boards(ctx, '#d7ccc8', '#bcaaa4')
    elif name in ('airport_hall', 'airport_gate'):   # 24 Dec 2026: a stormy Christmas-Eve airport. `airport_hall`: a tall rainy window with a parked plane, a blank flip board of coloured tiles high in the middle, the info desk with a bell in the gap. `airport_gate`: gate seats full of stranded travellers, garland, a small sad tree in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#cfd8dc', '#eceff1')
        ctx.rectangle(X0, 200, X1 - X0, 640); src(ctx, '#546e7a'); ctx.fill()
        vgrad(ctx, 210, 830, '#37474f', '#78909c')
        px = 900 - 40 * math.sin(t * 0.3)   # the grounded plane outside
        ellipse(ctx, px, 700, 520, 80); fs(ctx, '#eceff1', lw=6); ctx.move_to(px + 420, 690); ctx.line_to(px + 520, 520); ctx.line_to(px + 560, 520); ctx.line_to(px + 520, 690); ctx.close_path(); fs(ctx, '#e53935', lw=5)
        for k in range(9): ellipse(ctx, px - 300 + k * 60, 690, 14, 16); src(ctx, '#37474f'); ctx.fill()
        ellipse(ctx, px, 740, 200, 26, 0.1); fs(ctx, '#b0bec5', lw=5)
        rr = random.Random(3)
        for k in range(70):   # rain on the glass
            x0 = rr.uniform(X0, X1); y0 = 210 + (rr.uniform(0, 620) + t * 500) % 620
            ctx.move_to(x0, y0); ctx.line_to(x0 - 12, y0 + 40); src(ctx, '#e1f5fe', 0.55); ctx.set_line_width(4); ctx.stroke()
        if int(t * 0.7) % 5 == 2 and (t * 0.7) % 1 < 0.12: ctx.rectangle(X0, 210, X1 - X0, 620); src(ctx, '#ffffff', 0.35); ctx.fill()   # lightning
        for x in range(-500, 1600, 260): ctx.rectangle(x, 200, 22, 640); src(ctx, '#455a64'); ctx.fill()
        ctx.rectangle(X0, 840, X1 - X0, 30); src(ctx, '#90a4ae'); ctx.fill()
        for k in range(16): ctx.arc(-470 + k * 135, 880 + 18 * math.sin(k * 1.7), 18, 0, 6.3); src(ctx, ['#e53935', '#43a047', '#fdd835'][k % 3]); ctx.fill()
        if name == 'airport_hall':
            rrect(ctx, 330, 440, 420, 200, 12); fs(ctx, '#212121', lw=8)
            for j in range(3):
                for i in range(6):
                    flip = (int(t * 3) + i * 3 + j * 5) % 11 == 0; col = ['#ef5350', '#fdd835', '#ef5350', '#ff7043'][(i + j) % 4]
                    rrect(ctx, 350 + i * 66, 458 + j * 58, 58, 46 if not flip else 20, 4); src(ctx, col); ctx.fill()
            rrect(ctx, 330, 960, 420, 290, 16); fs(ctx, '#1565c0', lw=7); rrect(ctx, 310, 930, 460, 50, 12); fs(ctx, '#eceff1', lw=6)
            ctx.arc(540, 925, 22, math.pi, 0); fs(ctx, '#fdd835', lw=4); ctx.arc(540, 900, 6, 0, 6.3); src(ctx, '#fdd835'); ctx.fill()
            for cx in (-380, 1460):   # suitcases
                rrect(ctx, cx - 70, 1050, 140, 200, 16); fs(ctx, '#8e24aa' if cx < 0 else '#00897b', lw=6); ctx.move_to(cx - 30, 1050); ctx.line_to(cx - 30, 1000); ctx.line_to(cx + 30, 1000); ctx.line_to(cx + 30, 1050); src(ctx, '#37474f'); ctx.set_line_width(8); ctx.stroke()
        else:
            party = 1.0
            for row, y in ((0, 1000),):
                for cx in list(range(-470, 300, 130)) + list(range(820, 1580, 130)):
                    rrect(ctx, cx - 55, y, 110, 120, 14); fs(ctx, '#455a64', lw=5)
            for k, px in enumerate([-430, -300, -170, -40, 860, 990, 1120, 1250, 1380, 1510]):   # stranded travellers swaying
                sk = ['#8d5524', '#f1c27d', '#c68642', '#ffdbac', '#e0ac69'][k % 5]; col = ['#ef5350', '#42a5f5', '#ffca28', '#66bb6a', '#ab47bc'][k % 5]
                bob = 12 * math.sin(t * 3 + k)
                rrect(ctx, px - 46 + bob * 0.5, 880, 92, 140, 34); fs(ctx, col, lw=5)
                ctx.arc(px + bob, 840, 42, 0, 6.3); fs(ctx, sk, lw=5); ctx.arc(px + bob, 830, 42, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); fs(ctx, ['#3e2723', '#212121', '#bf360c', '#9e9e9e'][k % 4], lw=4)
                for s_ in (-1, 1): ctx.arc(px + bob + s_ * 14, 840, 5, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
                ctx.arc(px + bob, 852, 11, 0.2, 2.94); src(ctx, '#1b1418'); ctx.set_line_width(4); ctx.stroke()
                if k % 3 == 0: ellipse(ctx, px + bob, 805, 40, 14); src(ctx, '#e53935'); ctx.fill()   # paper party hats
            ctx.move_to(540, 1000); ctx.line_to(470, 1180); ctx.line_to(610, 1180); ctx.close_path(); fs(ctx, '#558b2f', lw=6)   # the one small sad tree
            rrect(ctx, 520, 1180, 40, 70, 6); src(ctx, '#6d4c41'); ctx.fill()
            for k in range(5): ctx.arc(500 + k * 20, 1060 + (k % 3) * 35, 9, 0, 6.3); src(ctx, ['#fdd835', '#e53935', '#40c4ff'][k % 3]); ctx.fill()
            ctx.move_to(540, 990); ctx.line_to(548, 1004); ctx.line_to(532, 1004); ctx.close_path(); src(ctx, '#fdd835'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#b0bec5', '#90a4ae')
        for x in range(-500, 1600, 200): ctx.move_to(x, FLOOR_Y); ctx.line_to(x - 200, Y1); src(ctx, '#ffffff', 0.25); ctx.set_line_width(4); ctx.stroke()
    elif name == 'rain_road':   # 24 Dec 2026: a long country road on a stormy night: dark hills, rain, a lone yellow car with its headlights on in the gap, the lane lines rushing past
        vgrad(ctx, Y0, FLOOR_Y, '#0d1b2a', '#263850')
        for k, (hx, hr, col) in enumerate(((-300, 600, '#1b2a3a'), (700, 700, '#16222f'), (1500, 560, '#1b2a3a'))): ctx.arc(hx, 1150, hr, math.pi, 0); src(ctx, col); ctx.fill()
        for k in range(6):   # farm lights far away
            ctx.arc(-420 + k * 380, 900 + 30 * (k % 2), 8, 0, 6.3); src(ctx, '#ffe082'); ctx.fill()
        ctx.rectangle(X0, 1080, X1 - X0, 170); src(ctx, '#37474f'); ctx.fill()
        off = (t * 700) % 300
        for x in range(-800, 1900, 300): ctx.rectangle(x - off, 1160, 150, 14); src(ctx, '#fdd835'); ctx.fill()
        glow(ctx, 1220, 1110, 260, (1, 0.95, 0.6), 0.35)
        _car(ctx, 900, 1250 + 4 * math.sin(t * 9), 0.62, '#fbc02d', t, suds=False)
        rr = random.Random(8)
        for k in range(90):
            x0 = rr.uniform(X0, X1); y0 = (rr.uniform(0, 2600) + t * 900) % 2600 - 300
            ctx.move_to(x0, y0); ctx.line_to(x0 - 18, y0 + 60); src(ctx, '#90caf9', 0.5); ctx.set_line_width(4); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, '#263238', '#1c262b')
    elif name == 'farm_night':   # 24 Dec 2026: Felix's parents' farmhouse kitchen at midnight, empty: dark blue walls, rain on the window, an unlit tree, a long table with empty chairs in the gap, a wall clock
        vgrad(ctx, Y0, FLOOR_Y, '#1c2a44', '#2b3d5c')
        window(ctx, -460, 330, 380, 380, '#0d1b2a', '#1c2a44', frame='#5d4037', night=True, t=t)
        rr = random.Random(4)
        for k in range(18):
            x0 = -450 + rr.uniform(0, 360); y0 = 340 + (rr.uniform(0, 360) + t * 300) % 360
            ctx.move_to(x0, y0); ctx.line_to(x0 - 6, y0 + 26); src(ctx, '#90caf9', 0.6); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(540, 420, 80, 0, 6.3); fs(ctx, '#eceff1', '#5d4037', 7)
        ctx.move_to(540, 420); ctx.line_to(540, 360); ctx.move_to(540, 420); ctx.line_to(540 + 40 * math.cos(t * 0.2), 420 + 40 * math.sin(t * 0.2)); src(ctx, '#3e2723'); ctx.set_line_width(6); ctx.stroke()
        rrect(ctx, 330, 1000, 420, 36, 8); fs(ctx, '#6d4c41', lw=6)
        for lx in (350, 710): ctx.rectangle(lx, 1036, 20, 214); src(ctx, '#4e342e'); ctx.fill()
        for cx in (260, 820):
            rrect(ctx, cx - 50, 820, 100, 190, 12); fs(ctx, '#795548', lw=6); ctx.rectangle(cx - 50, 1010, 100, 20); src(ctx, '#5d4037'); ctx.fill()
            for lx in (-45, 30): ctx.rectangle(cx + lx, 1030, 16, 220); src(ctx, '#4e342e'); ctx.fill()
        ctx.move_to(1350, 520); ctx.line_to(1200, 1100); ctx.line_to(1500, 1100); ctx.close_path(); fs(ctx, '#2e4a2e', lw=6)   # tree, lights off
        for k in range(7): ctx.arc(1290 + (k * 47) % 140, 680 + k * 55, 10, 0, 6.3); src(ctx, '#546e7a'); ctx.fill()
        rrect(ctx, 1320, 1100, 60, 150, 8); src(ctx, '#4e342e'); ctx.fill()
        floor_boards(ctx, '#3e4a5c', '#2f3a48')
        ctx.rectangle(X0, Y0, X1 - X0, Y1 - Y0); src(ctx, '#000020', 0.18); ctx.fill()
    elif name in ('card_den', 'dish_sink'):   # 24 Dec 2026: Grandma's house on Christmas Eve. `card_den`: warm red den, garland, a high shelf of gold trophy cups in the middle, a green felt card table with fanned cards in the gap, a fireplace at the left, a snowy window at the right. `dish_sink`: her kitchen, a deep sink in the gap under an enormous wobbling tower of dirty plates, a snowy night window
        if name == 'card_den':
            vgrad(ctx, Y0, FLOOR_Y, '#8e2b2b', '#a83a3a')
            for k in range(15): ctx.arc(-470 + k * 145, 250 + 18 * math.sin(k), 20, 0, 6.3); src(ctx, ['#ffd54f', '#43a047', '#ffffff'][k % 3]); ctx.fill()
            rrect(ctx, 260, 560, 560, 26, 6); fs(ctx, '#5d4037', lw=6)
            for k, cx in enumerate((320, 420, 540, 660, 760)):   # trophy cups (no lettering)
                h = 120 if k == 2 else 90; sh = 0.6 + 0.4 * abs(math.sin(t * 2 + k))
                ctx.move_to(cx - 40, 560 - h); ctx.curve_to(cx - 40, 560 - h * 0.35, cx + 40, 560 - h * 0.35, cx + 40, 560 - h); ctx.close_path(); fs(ctx, '#ffca28', lw=5)
                ctx.rectangle(cx - 8, 560 - h * 0.4, 16, h * 0.3); src(ctx, '#ffb300'); ctx.fill(); rrect(ctx, cx - 30, 535, 60, 25, 4); fs(ctx, '#6d4c41', lw=4)
                for s_ in (-1, 1): ctx.arc(cx + s_ * 46, 560 - h * 0.8, 16, 0, 6.3); src(ctx, '#ffca28'); ctx.set_line_width(6); ctx.stroke()
                glow(ctx, cx, 560 - h * 0.7, 70, (1, 0.9, 0.4), 0.25 * sh)
            rrect(ctx, -470, 640, 420, 460, 10); fs(ctx, '#6d4c41', lw=7); rrect(ctx, -380, 820, 240, 280, 50); src(ctx, '#1b1418'); ctx.fill()
            for k in range(3): ctx.move_to(-340 + k * 60, 1090); ctx.curve_to(-360 + k * 60, 1010, -310 + k * 60 + 20 * math.sin(t * 6 + k), 970, -330 + k * 60, 910); ctx.curve_to(-290 + k * 60, 990, -280 + k * 60, 1030, -300 + k * 60, 1090); fs(ctx, '#ff9800', lw=3)
            window(ctx, 1150, 380, 380, 360, '#0d1b3a', '#283593', frame='#ffffff', night=True, t=t)
            _snowfall(ctx, t, 0)
            for k in range(10): ctx.arc(1170 + (k * 61) % 340, 400 + ((k * 89 + t * 50) % 320), 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
            ellipse(ctx, 540, 1010, 230, 50); fs(ctx, '#2e7d32', '#5d4037', 10); ctx.rectangle(525, 1050, 30, 200); src(ctx, '#4e342e'); ctx.fill()
            for k in range(5):   # fanned cards and a little stack
                ctx.save(); ctx.translate(430 + k * 18, 1000); ctx.rotate(-0.5 + k * 0.25); rrect(ctx, -22, -34, 44, 64, 6); fs(ctx, '#ffffff', lw=3)
                ctx.arc(0, -4, 8, 0, 6.3); src(ctx, '#e53935' if k % 2 else '#212121'); ctx.fill(); ctx.restore()
            for k in range(4): rrect(ctx, 600 + k * 2, 1000 - k * 6, 54, 34, 5); fs(ctx, '#1565c0', lw=3)
            vgrad(ctx, FLOOR_Y, Y1, '#6d4c41', '#5d4037'); ellipse(ctx, 540, 1460, 820, 160); src(ctx, '#1b5e20', 0.55); ctx.fill()
        else:
            vgrad(ctx, Y0, FLOOR_Y, '#fff8e1', '#ffecb3')
            for y in range(560, 900, 60):
                for x in range(-500, 1600, 60): ctx.rectangle(x, y, 58, 58); src(ctx, '#ffffff' if (x // 60 + y // 60) % 2 else '#b2ebf2'); ctx.fill()
            window(ctx, 360, 160, 360, 280, '#0d1b3a', '#283593', frame='#ffffff', night=True, t=t)
            for k in range(8): ctx.arc(380 + (k * 53) % 320, 180 + ((k * 71 + t * 45) % 250), 6, 0, 6.3); src(ctx, '#ffffff', 0.9); ctx.fill()
            for cx in (-480, 1100):   # cabinets
                rrect(ctx, cx, 900, 480, 350, 10); fs(ctx, '#80cbc4', lw=6); rrect(ctx, cx, 880, 480, 30, 6); fs(ctx, '#eceff1', lw=5)
            rrect(ctx, 300, 900, 480, 350, 10); fs(ctx, '#4db6ac', lw=6); rrect(ctx, 280, 880, 520, 34, 6); fs(ctx, '#eceff1', lw=5)
            rrect(ctx, 360, 885, 360, 40, 10); src(ctx, '#90a4ae'); ctx.fill()
            ctx.move_to(540, 885); ctx.line_to(540, 820); ctx.curve_to(540, 780, 600, 780, 600, 820); src(ctx, '#b0bec5'); ctx.set_line_width(14); ctx.stroke()
            sway = 10 * math.sin(t * 2.2)
            for k in range(22):   # the tower of plates
                w = 120 + 14 * ((k * 7) % 5); x = 540 + sway * (k / 22) ** 2 * 3 + 8 * math.sin(k * 1.3)
                ellipse(ctx, x, 870 - k * 22, w, 18); fs(ctx, ['#ffffff', '#e3f2fd', '#fff3e0'][k % 3], lw=4)
                if k % 4 == 1: ellipse(ctx, x + 30, 866 - k * 22, 18, 6); src(ctx, '#a1887f', 0.8); ctx.fill()
            for k in range(6): ph = (t * 0.6 + k / 6) % 1; ctx.arc(420 + k * 45, 880 - ph * 100, 10 + 8 * ph, 0, 6.3); src(ctx, '#ffffff', 0.8 * (1 - ph)); ctx.fill_preserve(); src(ctx, '#b3e5fc'); ctx.set_line_width(2); ctx.stroke()
            vgrad(ctx, FLOOR_Y, Y1, '#bcaaa4', '#a1887f')
    elif name in ('fryer_garage', 'fryer_garage_open', 'fryer_garage_empty', 'smoke_kitchen', 'fryer_kitchen'):   # `_empty`: sold out, bare shelves and a small stack of new red cocoa-machine boxes (mug icon) in the gap
          # 24 Dec 2026: Rafe's air-fryer business. `fryer_garage`: grey garage with towers of black air fryers (round dial, little window) to the ceiling, a tall tower in the gap, roller door shut; `_open`: the door up, a night street with neighbours queueing and waving. `smoke_kitchen`: Mom's yellow Christmas kitchen, the big oven in the gap pouring black smoke; `fryer_kitchen`: the same kitchen, oven dark, twelve air fryers glowing and steaming along the counter
        def fryer(x, y, s=1.0, on=False):
            ctx.move_to(x - 44 * s, y - 4 * s); ctx.line_to(x - 54 * s, y - 116 * s); ctx.curve_to(x - 40 * s, y - 128 * s, x + 40 * s, y - 128 * s, x + 54 * s, y - 116 * s); ctx.line_to(x + 44 * s, y - 4 * s); ctx.close_path(); fs(ctx, '#263238', lw=4)
            ctx.arc(x, y - 100 * s, 11 * s, 0, 6.3); fs(ctx, '#b0bec5', lw=3)   # dial
            rrect(ctx, x - 38 * s, y - 80 * s, 76 * s, 62 * s, 10 * s); fs(ctx, '#37474f', lw=3)   # the drawer
            rrect(ctx, x - 22 * s, y - 72 * s, 44 * s, 24 * s, 6 * s); src(ctx, '#ff7043' if on else '#546e7a'); ctx.fill()   # window
            rrect(ctx, x - 26 * s, y - 40 * s, 52 * s, 16 * s, 8 * s); fs(ctx, '#90a4ae', lw=3)   # basket handle
            if on:
                glow(ctx, x, y - 80 * s, 70 * s, (1, 0.6, 0.2), 0.3)
                for k in range(2): ph = (t * 0.7 + k / 2 + x * 0.01) % 1; ctx.arc(x + 10 * math.sin(ph * 6), y - 130 * s - ph * 120, 10 + 14 * ph, 0, 6.3); src(ctx, '#ffffff', 0.6 * (1 - ph)); ctx.fill()
        if name.startswith('fryer_garage'):
            vgrad(ctx, Y0, FLOOR_Y, '#9e9e9e', '#bdbdbd')
            for y in range(Y0, FLOOR_Y, 90): ctx.move_to(X0, y); ctx.line_to(X1, y); src(ctx, '#757575', 0.4); ctx.set_line_width(3); ctx.stroke()
            ctx.rectangle(140, 260, 800, 720); src(ctx, '#616161'); ctx.fill()
            if name in ('fryer_garage', 'fryer_garage_empty'):
                for y in range(270, 980, 46): ctx.rectangle(150, y, 780, 38); src(ctx, '#e0e0e0'); ctx.fill()
            else:
                vgrad(ctx, 270, 980, '#0d1b3a', '#3949ab', 150, 930)
                for k in range(6): ctx.arc(200 + k * 140, 330 + 20 * (k % 2), 5, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
                for k in range(9):   # neighbours queueing, waving
                    px = 190 + k * 92; sk = ['#8d5524', '#f1c27d', '#c68642', '#ffdbac'][k % 4]; bob = 8 * abs(math.sin(t * 4 + k))
                    rrect(ctx, px - 30, 860 - bob, 60, 120, 22); fs(ctx, ['#ef5350', '#42a5f5', '#ffca28', '#66bb6a', '#ab47bc'][k % 5], lw=4)
                    ctx.arc(px, 830 - bob, 28, 0, 6.3); fs(ctx, sk, lw=4); ctx.arc(px, 824 - bob, 28, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); fs(ctx, ['#3e2723', '#212121', '#bf360c'][k % 3], lw=3)
                    for s_ in (-1, 1): ctx.arc(px + s_ * 9, 830 - bob, 4, 0, 6.3); src(ctx, '#1b1418'); ctx.fill()
                    if k % 2: ctx.move_to(px + 26, 880 - bob); ctx.line_to(px + 50 + 12 * math.sin(t * 8 + k), 790 - bob); src(ctx, sk); ctx.set_line_width(12); ctx.stroke()
                ctx.rectangle(150, 270, 780, 70); src(ctx, '#e0e0e0'); ctx.fill()
            for k, (tx, n) in enumerate(((-420, 8), (-300, 9), (-180, 7), (-60, 8), (1140, 9), (1260, 7), (1380, 8), (1500, 9))):
                for j in range(n if name != 'fryer_garage_empty' else 0): fryer(tx, 1250 - j * 122, 1.0, on=False)
            if name == 'fryer_garage_empty':
                for x in (-400, 1180):
                    for y in (700, 950): rrect(ctx, x, y, 380, 20, 4); src(ctx, '#795548'); ctx.fill()
                for k, (bx, by) in enumerate(((440, 1250), (580, 1250), (510, 1090), (440 + 140 * 0, 1250 - 320), (580, 1250 - 320))):
                    if k > 2: continue
                    rrect(ctx, bx - 70, by - 160, 140, 160, 8); fs(ctx, '#e53935', lw=5)
                    rrect(ctx, bx - 26, by - 110, 44, 50, 8); fs(ctx, '#ffffff', lw=3); ctx.arc(bx + 24, by - 86, 12, -1.6, 1.6); src(ctx, '#ffffff'); ctx.set_line_width(6); ctx.stroke()
                    for j in range(2): ph = (t * 0.6 + j / 2 + k * 0.3) % 1; ctx.arc(bx - 10 + j * 14, by - 120 - ph * 40, 5 + 4 * ph, 0, 6.3); src(ctx, '#ffffff', 0.7 * (1 - ph)); ctx.fill()
            if name == 'fryer_garage':
                for j in range(6): fryer(540 + 6 * math.sin(t * 1.5 + j) * (j / 6), 1250 - j * 122, 1.0)
            vgrad(ctx, FLOOR_Y, Y1, '#9e9e9e', '#757575')
            ellipse(ctx, 300, 1500, 160, 40); src(ctx, '#424242', 0.3); ctx.fill()
        else:
            vgrad(ctx, Y0, FLOOR_Y, '#fff59d', '#fff9c4')
            for k in range(14): ctx.arc(-470 + k * 150, 230 + 18 * math.sin(k), 20, 0, 6.3); src(ctx, ['#e53935', '#43a047'][k % 2]); ctx.fill()
            for cx in (-480, 1100):
                rrect(ctx, cx, 300, 480, 260, 10); fs(ctx, '#ffffff', lw=6)
                rrect(ctx, cx, 880, 480, 370, 10); fs(ctx, '#ef9a9a', lw=6); rrect(ctx, cx - 10, 850, 500, 34, 6); fs(ctx, '#eceff1', lw=5)
            rrect(ctx, 330, 780, 420, 470, 16); fs(ctx, '#eeeeee', lw=7); rrect(ctx, 330, 760, 420, 60, 10); fs(ctx, '#424242', lw=6)
            for k in range(4): ctx.arc(390 + k * 100, 790, 14, 0, 6.3); src(ctx, '#ff7043' if name == 'smoke_kitchen' else '#9e9e9e'); ctx.fill()
            rrect(ctx, 370, 880, 340, 250, 14); src(ctx, '#212121'); ctx.fill()
            if name == 'smoke_kitchen':
                glow(ctx, 540, 1000, 160, (1, 0.4, 0.1), 0.35 + 0.15 * math.sin(t * 7))
                ellipse(ctx, 540, 1060, 120, 70); fs(ctx, '#a0522d', lw=6)   # the turkey, sticking out of the open oven
                for s_ in (-1, 1): ctx.move_to(540 + s_ * 70, 1030); ctx.line_to(540 + s_ * 120, 980); src(ctx, '#8d4a24'); ctx.set_line_width(26); ctx.stroke(); ctx.arc(540 + s_ * 124, 975, 16, 0, 6.3); fs(ctx, '#ffffff', lw=4)
                for k in range(10):
                    ph = (t * 0.35 + k / 10) % 1; ctx.arc(540 + 160 * math.sin(k * 2.1 + ph * 3) * ph, 860 - ph * 900, 50 + 120 * ph, 0, 6.3); src(ctx, '#212121', 0.9 * (1 - ph * 0.7)); ctx.fill()
            else:
                rrect(ctx, 320, 740, 440, 520, 12); fs(ctx, '#fff9c4', lw=0.01)   # oven pushed aside: a cart of fryers in its place
                rrect(ctx, 340, 1200, 400, 24, 6); fs(ctx, '#90a4ae', lw=5)
                for j in range(3):
                    for i in range(4): fryer(390 + i * 100, 1200 - j * 128, 0.92, on=True)
            floor_boards(ctx, '#ffe0b2', '#ffcc80')
    else:
        raise ValueError(f'unknown bem set {name}')
