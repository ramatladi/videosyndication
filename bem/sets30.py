"""Best Earthly Memes sets added 30 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere. Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875.
In the 16:9 video only y ~430-1250 shows behind the cast, so the jokes sit there."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets27 import _crowd, FUN

NEW30 = ['coupon_flat', 'checkout_lane', 'checkout_lane_owed', 'ye_office', 'office_mart', 'ye_office_full', 'finance_floor',
         'finance_party', 'finance_party_pop', 'brunch_early', 'party_flat', 'party_flat_up', 'party_flat_full']
FRONT30 = []


def _coupon(ctx, x, y, w, h, col, ang=0.0):
    """a clipped coupon: a coloured slip with a dashed edge and a little scissor-cut notch (no text)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -w / 2, -h / 2, w, h, 6); fs(ctx, col, lw=3)
    ctx.set_dash([10, 7]); rrect(ctx, -w / 2 + 8, -h / 2 + 8, w - 16, h - 16, 4); src(ctx, '#ffffff', 0.9); ctx.set_line_width(3); ctx.stroke(); ctx.set_dash([])
    ctx.arc(-w / 4, 0, h * 0.18, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
    ctx.restore()


def _binder(ctx, x, y, s=1.0):
    """a huge bulging coupon binder lying open, slips sticking out everywhere"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -200, -150, 400, 150, 14); fs(ctx, '#7b1fa2', lw=6)
    for k in range(12):
        ctx.rectangle(-180 + k * 30, -175 - (k % 3) * 12, 24, 40); src(ctx, FUN[k % 6]); ctx.fill()
    rrect(ctx, -190, -150, 380, 24, 6); src(ctx, '#ffffff', 0.25); ctx.fill()
    for k in range(3): ctx.arc(-120 + k * 120, -75, 12, 0, 6.3); src(ctx, '#cfd8dc'); ctx.fill()
    ctx.restore()


def _scissors(ctx, x, y, s=1.0, ang=0.3):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    for sd in (-1, 1):
        ctx.move_to(0, 0); ctx.line_to(110, sd * 14); src(ctx, '#b0bec5'); ctx.set_line_width(12); ctx.stroke()
        ctx.arc(-26, sd * 22, 20, 0, 6.3); src(ctx, '#e53935'); ctx.set_line_width(9); ctx.stroke()
    ctx.restore()


def _register(ctx, x, y, s=1.0, drawer=False, t=0.0):
    """a checkout register on a stand (blank screen); drawer = the cash drawer sprung open with notes"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -90, -240, 180, 120, 12); fs(ctx, '#37474f', lw=6); rrect(ctx, -70, -225, 140, 85, 8); src(ctx, '#80deea', 0.9); ctx.fill()
    ctx.rectangle(-12, -120, 24, 40); src(ctx, '#455a64'); ctx.fill()
    rrect(ctx, -140, -80, 280, 80, 10); fs(ctx, '#546e7a', lw=6)
    if drawer:
        rrect(ctx, -130, -10, 260, 70, 8); fs(ctx, '#78909c', lw=5)
        for k in range(5): rrect(ctx, -115 + k * 48, -2, 40, 50, 4); src(ctx, '#66bb6a' if k % 2 else '#81c784'); ctx.fill()
        glow(ctx, 0, 20, 220, (1, 0.95, 0.5), 0.3 + 0.1 * math.sin(t * 6))
    ctx.restore()


def _cashier(ctx, x, y, t, s=1.0):
    """the cashier behind the conveyor, a simple background figure with a cap"""
    sw = 4 * math.sin(t * 2.5)
    rrect(ctx, x - 50 * s + sw, y - 170 * s, 100 * s, 170 * s, 30 * s); fs(ctx, '#26a69a', lw=4)
    ctx.arc(x + sw, y - 215 * s, 46 * s, 0, 6.3); fs(ctx, '#e0ac69', lw=4)
    ctx.arc(x + sw, y - 225 * s, 48 * s, math.pi, 0); src(ctx, '#e53935'); ctx.fill()
    ctx.rectangle(x + sw, y - 232 * s, 70 * s, 14 * s); src(ctx, '#e53935'); ctx.fill()
    for sd in (-1, 1): ctx.arc(x + sw + sd * 16 * s, y - 212 * s, 6 * s, 0, 6.3); src(ctx, '#212121'); ctx.fill()


def _groceries(ctx, x, y, n, seed=3):
    rng = random.Random(seed)
    for k in range(n):
        kind = rng.randint(0, 2); px = x + k * 52; c = FUN[rng.randint(0, 5)]
        if kind == 0: rrect(ctx, px, y - 80, 44, 80, 6); fs(ctx, c, lw=3)
        elif kind == 1: rrect(ctx, px, y - 60, 40, 60, 14); fs(ctx, '#fafafa', lw=3); ctx.rectangle(px, y - 40, 40, 16); src(ctx, c); ctx.fill()
        else: ellipse(ctx, px + 22, y - 26, 24, 26); fs(ctx, '#ff7043' if k % 2 else '#aed581', lw=3)


def _desk(ctx, x, y, s=1.0, t=0.0):
    """an office desk with a blank glowing monitor and a mug"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -170, -150, 340, 26, 6); fs(ctx, '#8d6e63', lw=5)
    for lx in (-150, 135): ctx.rectangle(lx, -124, 16, 124); src(ctx, '#5d4037'); ctx.fill()
    rrect(ctx, -90, -300, 180, 120, 10); fs(ctx, '#263238', lw=5); rrect(ctx, -78, -290, 156, 98, 6); src(ctx, '#4fc3f7', 0.6); ctx.fill()
    ctx.rectangle(-10, -180, 20, 30); src(ctx, '#263238'); ctx.fill()
    rrect(ctx, 110, -195, 34, 45, 8); fs(ctx, '#ffca28', lw=4)
    ctx.restore()


def _popcorn_machine(ctx, x, y, s=1.0, t=0.0, popping=False):
    """a big red popcorn machine, glass cabinet full of popcorn, standing on the floor at y"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -120, -170, 240, 170, 10); fs(ctx, '#c62828', lw=7)
    for lx in (-90, 90): ctx.arc(lx, -10, 16, 0, 6.3); fs(ctx, '#263238', lw=4)
    rrect(ctx, -130, -520, 260, 350, 10); fs(ctx, '#e3f2fd', lw=7)
    rng = random.Random(7)
    for k in range(70):
        px = rng.uniform(-115, 115); py = rng.uniform(-300, -180)
        ctx.arc(px, py, rng.uniform(9, 14), 0, 6.3); src(ctx, '#fff59d' if k % 3 else '#ffffff'); ctx.fill()
    if popping:
        for k in range(14):
            ph = (t * 1.3 + k * 0.137) % 1.0
            px = -80 + (k * 37) % 160; py = -420 + ph * 140
            ctx.arc(px + 20 * math.sin(k + t * 3), py, 11, 0, 6.3); src(ctx, '#ffffff', 1 - ph * 0.5); ctx.fill()
    ctx.move_to(-150, -520); ctx.line_to(0, -600); ctx.line_to(150, -520); ctx.close_path(); fs(ctx, '#c62828', lw=7)
    ctx.arc(0, -560, 18, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
    if popping: glow(ctx, 0, -340, 260, (1, 0.9, 0.5), 0.25)
    ctx.restore()


def _beanbag(ctx, x, y, col, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-110, 0); ctx.curve_to(-130, -120, -40, -180, 0, -170); ctx.curve_to(60, -180, 130, -110, 110, 0); ctx.close_path(); fs(ctx, col, lw=6)
    ellipse(ctx, -20, -110, 40, 22, -0.4); src(ctx, '#ffffff', 0.25); ctx.fill()
    ctx.restore()


def _disco(ctx, x, y, r, t):
    ctx.move_to(x, y - r - 160); ctx.line_to(x, y - r); src(ctx, '#90a4ae'); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(x, y, r, 0, 6.3); src(ctx, '#cfd8dc'); ctx.fill()
    for i in range(-3, 4):
        for j in range(-3, 4):
            px = x + i * r / 3.6; py = y + j * r / 3.6
            if (px - x) ** 2 + (py - y) ** 2 < r * r * 0.85:
                ctx.rectangle(px - r / 9, py - r / 9, r / 5, r / 5); src(ctx, FUN[(i + j + int(t * 4)) % 6], 0.55); ctx.fill()
    glow(ctx, x, y, r * 3, (1, 1, 1), 0.15)


def _palm(ctx, x, y, s=1.0, t=0.0):
    """an inflatable palm tree"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k in range(6): rrect(ctx, -26 + 4 * math.sin(k), -60 - k * 60, 52, 64, 22); fs(ctx, '#a1887f', lw=4)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.55 + 0.05 * math.sin(t * 2)
        ellipse(ctx, 90 * math.cos(a), -400 + 70 * math.sin(a), 110, 30, a); fs(ctx, '#66bb6a', lw=4)
    ctx.restore()


def _stapler(ctx, x, y, s=1.0):
    """a giant gold stapler"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -160, -40, 320, 40, 12); fs(ctx, '#f9a825', lw=6)
    ctx.move_to(-150, -50); ctx.line_to(150, -90); ctx.line_to(160, -60); ctx.line_to(-150, -40); ctx.close_path(); fs(ctx, '#ffd54f', lw=6)
    glow(ctx, 0, -50, 180, (1, 0.85, 0.3), 0.2)
    ctx.restore()


def _office_room(ctx, t, dusk=True):
    vgrad(ctx, Y0, FLOOR_Y, '#90a4ae', '#cfd8dc')
    for x in range(-500, 1600, 360):   # tall windows at dusk with snow
        window(ctx, x + 20, 430, 300, 420, '#5c6bc0' if dusk else '#81d4fa', '#ffab91' if dusk else '#e1f5fe', frame='#eceff1', t=t, clouds=False)
        ctx.save(); ctx.rectangle(x + 20, 430, 300, 420); ctx.clip()
        for k in range(8): ctx.arc(x + 20 + (k * 53) % 300, 430 + ((k * 97 + t * 80) % 420), 6, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
        ctx.restore()
    # a wall clock with no numbers, hands near midnight
    ctx.arc(540, 390, 60, 0, 6.3); fs(ctx, '#fafafa', lw=6)
    for a, L in ((-math.pi / 2 - 0.08, 40), (-math.pi / 2 + 0.3 * math.sin(t * 0.3), 52)):
        ctx.move_to(540, 390); ctx.line_to(540 + L * math.cos(a), 390 + L * math.sin(a)); src(ctx, '#263238'); ctx.set_line_width(6); ctx.stroke()


def _party_lights(ctx, t, n=18):
    for k in range(n):
        x = -480 + k * 120; y = 420 + 30 * math.sin(k * 1.3)
        ctx.arc(x, y, 14, 0, 6.3); src(ctx, FUN[k % 6], 0.55 + 0.45 * ((int(t * 4) + k) % 2)); ctx.fill()
    ctx.move_to(-500, 420)
    for k in range(n): ctx.line_to(-480 + k * 120, 420 + 30 * math.sin(k * 1.3) - 14)
    src(ctx, '#37474f'); ctx.set_line_width(3); ctx.stroke()


def _balloon(ctx, x, y, r, col, t=0.0, k=0):
    by = y + 10 * math.sin(t * 2 + k)
    ctx.move_to(x, by + r); ctx.curve_to(x + 14, by + r + 60, x - 14, by + r + 110, x, by + r + 170); src(ctx, '#eeeeee'); ctx.set_line_width(3); ctx.stroke()
    ellipse(ctx, x, by, r * 0.85, r); fs(ctx, col, lw=4)
    ellipse(ctx, x - r * 0.3, by - r * 0.35, r * 0.18, r * 0.28, -0.4); src(ctx, '#ffffff', 0.5); ctx.fill()


def _streamers(ctx, y0, t, full=True):
    xs = range(-500, 1600, 180) if full else range(-500, 300, 180)
    for k, x in enumerate(xs):
        ctx.move_to(x, y0); ctx.curve_to(x + 60, y0 + 90, x + 120, y0 + 90, x + 180, y0); src(ctx, FUN[k % 6]); ctx.set_line_width(12); ctx.stroke()


def draw30(ctx, name, t):
    if name == 'coupon_flat':   # a yellow kitchen: a table in the gap buried under clipped coupons, the giant binder, scissors
        vgrad(ctx, Y0, FLOOR_Y, '#fff59d', '#fffde7')
        for x in range(-500, 1600, 80): ctx.rectangle(x, Y0, 40, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.25); ctx.fill()
        window(ctx, -420, 450, 360, 360, '#81d4fa', '#e1f5fe', frame='#fafafa', t=t)
        window(ctx, 1140, 450, 360, 360, '#81d4fa', '#e1f5fe', frame='#fafafa', t=t)
        # a fridge at the far left papered in coupons
        rrect(ctx, -480, 860, 260, 390, 18); fs(ctx, '#eceff1', lw=7)
        for k in range(8): _coupon(ctx, -430 + (k % 3) * 80, 920 + (k // 3) * 90, 70, 44, FUN[k % 6], 0.1 * (k % 3 - 1))
        # the table in the gap
        rrect(ctx, 310, 1000, 460, 30, 6); fs(ctx, '#a1887f', lw=6)
        for lx in (330, 730): ctx.rectangle(lx, 1030, 18, 220); src(ctx, '#6d4c41'); ctx.fill()
        _binder(ctx, 540, 1000, 0.75)
        rng = random.Random(30)
        for k in range(16): _coupon(ctx, 340 + rng.uniform(0, 400), 985 - rng.uniform(0, 20) - (k % 3) * 8, 80, 46, FUN[k % 6], rng.uniform(-0.5, 0.5))
        _scissors(ctx, 700, 960, 0.7, 2.6 + 0.12 * math.sin(t * 6))
        for k in range(10): _coupon(ctx, -100 + k * 140, 1300 + (k % 3) * 40, 80, 46, FUN[(k + 2) % 6], 0.3 * math.sin(k))   # clippings on the floor
        plant(ctx, 1000, 1250, 0.8)
        floor_boards(ctx, '#bcaaa4', '#a1887f')
        for k in range(10): _coupon(ctx, -300 + k * 190, 1320 + (k % 3) * 60, 80, 46, FUN[(k + 2) % 6], 0.3 * math.sin(k))
        return
    if name.startswith('checkout_lane'):   # a bright grocery checkout: conveyor in the gap, the cashier, a long queue behind at the far right
        owed = name.endswith('owed')
        vgrad(ctx, Y0, FLOOR_Y, '#e8f5e9', '#ffffff')
        for k in range(6): rrect(ctx, -440 + k * 360, 60, 240, 24, 10); src(ctx, '#ffffff'); ctx.fill()
        # shelves behind
        for sx in (-480, 900):
            rrect(ctx, sx, 440, 680, 560, 8); fs(ctx, '#90a4ae', lw=6)
            for j in range(3):
                ctx.rectangle(sx + 10, 600 + j * 170, 660, 12); src(ctx, '#607d8b'); ctx.fill()
                _groceries(ctx, sx + 30, 600 + j * 170, 12, seed=j + sx)
        # the conveyor belt and register in the gap
        rrect(ctx, 300, 1010, 480, 60, 10); fs(ctx, '#263238', lw=5)
        for k in range(10): ctx.rectangle(310 + ((k * 48 + t * 60) % 460), 1018, 6, 44); src(ctx, '#455a64'); ctx.fill()
        rrect(ctx, 300, 1070, 480, 180, 8); fs(ctx, '#b0bec5', lw=6)
        _cashier(ctx, 430, 1000, t, 0.9)
        _register(ctx, 560, 1010, 0.95, drawer=owed, t=t)
        if owed:
            for k in range(5):
                ph = (t * 0.8 + k * 0.2) % 1.0
                ctx.save(); ctx.translate(480 + k * 40, 990 - ph * 260); ctx.rotate(0.6 * math.sin(k + t * 3)); rrect(ctx, -34, -18, 68, 36, 4); fs(ctx, '#66bb6a', lw=3); ctx.restore()
        _groceries(ctx, 640, 1010, 2, seed=11)
        if owed:   # a huge curling receipt pooled on the floor
            ctx.move_to(560, 880); ctx.curve_to(520, 1100, 600, 1150, 540, 1250); ctx.curve_to(500, 1330, 620, 1380, 560, 1440)
            src(ctx, '#fafafa'); ctx.set_line_width(46); ctx.stroke()
            for k in range(5): ellipse(ctx, 440 + k * 60, 1450 + (k % 2) * 20, 50, 20); src(ctx, '#fafafa'); ctx.fill()
        # the queue at the far right and far left, getting impatient
        _crowd(ctx, [1010, 1110, 1240, 1360, 1480], 1150, t, 1.8, seed=301)
        _crowd(ctx, [-440, -320, -200, 80], 1150, t, 1.8, seed=302)
        floor_boards(ctx, '#eceff1', '#cfd8dc')
        return
    if name in ('ye_office', 'ye_office_full'):   # the open office at dusk on the 30th; full = crammed with what the budget bought
        full = name.endswith('full')
        _office_room(ctx, t)
        if full:
            _party_lights(ctx, t)
            _disco(ctx, 540, 560, 70, t)
        for dx in (-420, 1180): _desk(ctx, dx, 1150, 0.9, t)
        if full:   # the popcorn machine in the gap, beanbags everywhere, a palm, the gold stapler
            _popcorn_machine(ctx, 540, 1240, 0.95, t, popping=True)
            _crowd(ctx, [-330, -120, 1180, 1390], 1080, t, 1.5, seed=321, cheer=True)   # his team, lounging up on the pile
            for row, (yy, sc) in enumerate(((1000, 0.8), (1130, 0.9), (1260, 1.0))):
                for k in range(6):
                    for side in (-1, 1):
                        bx = (-470 + k * 75 + (row % 2) * 35) if side < 0 else (1120 + k * 75 + (row % 2) * 35)
                        _beanbag(ctx, bx, yy, FUN[(k + row + (side > 0)) % 6], sc)
            _palm(ctx, 1450, 1050, 0.8, t)
            _stapler(ctx, -420, 990, 0.6)
        else:   # an empty corner in the gap, a sad little plant
            plant(ctx, 540, 1180, 0.9)
        floor_boards(ctx, '#78909c', '#607d8b')
        return
    if name == 'office_mart':   # a huge office-supply warehouse: shelves of boxes, beanbag stacks, a disco ball, the popcorn machine on a plinth in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#e3f2fd', '#ffffff')
        for k in range(6): rrect(ctx, -440 + k * 360, 60, 240, 24, 10); src(ctx, '#ffffff'); ctx.fill()
        rrect(ctx, -480, 440, 640, 810, 8); fs(ctx, '#b0bec5', lw=6)
        for j in range(3):
            ctx.rectangle(-470, 680 + j * 240, 620, 12); src(ctx, '#607d8b'); ctx.fill()
            for k in range(5): rrect(ctx, -455 + k * 120, 680 + j * 240 - 110, 105, 110, 6); fs(ctx, '#d7ccc8' if (k + j) % 2 else '#bcaaa4', lw=3)
        # beanbags piled at the right
        for row in range(5):   # a mountain of beanbags at the right
            for k in range(6 - row):
                _beanbag(ctx, 900 + row * 55 + k * 120, 1250 - row * 115, FUN[(k + row) % 6], 0.75)
        _disco(ctx, 290, 640, 95, t)
        rrect(ctx, 400, 1150, 280, 100, 8); fs(ctx, '#eceff1', lw=6)
        _popcorn_machine(ctx, 540, 1150, 0.95, t)
        floor_boards(ctx, '#e0e0e0', '#cfcfcf')
        return
    if name in ('finance_floor', 'finance_party', 'finance_party_pop'):   # the Finance floor downstairs: grey, filing cabinets, a big round safe in the gap; party = lights, streamers, cake, dancing accountants
        party = name != 'finance_floor'
        vgrad(ctx, Y0, FLOOR_Y, '#607d8b' if not party else '#4a148c', '#b0bec5' if not party else '#7b1fa2')
        for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 6, FLOOR_Y - Y0); src(ctx, '#000000', 0.12); ctx.fill()
        for cx in (-470, -330, 1170, 1310, 1450):   # filing cabinets
            rrect(ctx, cx, 760, 120, 490, 6); fs(ctx, '#90a4ae', lw=5)
            for d in range(4): rrect(ctx, cx + 12, 780 + d * 118, 96, 100, 4); fs(ctx, '#b0bec5', lw=3); rrect(ctx, cx + 45, 820 + d * 118, 30, 10, 3); src(ctx, '#455a64'); ctx.fill()
        if party:
            _party_lights(ctx, t)
            _streamers(ctx, 470, t)
            for k in range(12): glow(ctx, -400 + ((k * 190 + t * 120) % 2000), 600 + (k % 3) * 150, 120, (FUN_RGB[k % 6]), 0.25)
            # the cake table in the gap
            rrect(ctx, 340, 1040, 400, 26, 6); fs(ctx, '#fafafa', lw=5)
            for lx in (360, 700): ctx.rectangle(lx, 1066, 16, 184); src(ctx, '#eeeeee'); ctx.fill()
            rrect(ctx, 400, 900, 280, 140, 16); fs(ctx, '#f8bbd0', lw=6); rrect(ctx, 440, 800, 200, 100, 14); fs(ctx, '#fce4ec', lw=6)
            for k in range(5): ctx.rectangle(468 + k * 34, 760, 10, 40); src(ctx, FUN[k]); ctx.fill(); glow(ctx, 473 + k * 34, 752, 26, (1, 0.8, 0.3), 0.6)
            _crowd(ctx, [-230, -110, 1050, 1150], 1100, t, 1.6, seed=330, cheer=True)
            vgrad(ctx, FLOOR_Y, Y1, '#ce93d8', '#9575cd')
            if name.endswith('pop'): _popcorn_machine(ctx, 790, 1260, 0.8, t, popping=True)   # Fitz's popcorn machine, brought downstairs
            if name.endswith('pop'): _popcorn_machine(ctx, 790, 1260, 0.8, t, popping=True)   # Fitz's popcorn machine, brought downstairs
        else:   # the big round safe in the gap
            rrect(ctx, 360, 820, 360, 430, 20); fs(ctx, '#78909c', lw=8)
            ctx.arc(540, 1010, 120, 0, 6.3); fs(ctx, '#b0bec5', lw=8)
            for k in range(6):
                a = k * math.pi / 3 + t * 0.2
                ctx.move_to(540, 1010); ctx.line_to(540 + 95 * math.cos(a), 1010 + 95 * math.sin(a)); src(ctx, '#546e7a'); ctx.set_line_width(12); ctx.stroke()
            ctx.arc(540, 1010, 26, 0, 6.3); src(ctx, '#455a64'); ctx.fill()
            # desks with tall paper stacks
            for px in (-150, 1000):
                for m in range(8): rrect(ctx, px, 1150 - m * 26, 120, 22, 3); src(ctx, '#fafafa' if m % 2 else '#eeeeee'); ctx.fill()
            floor_boards(ctx, '#90a4ae', '#78909c')
        return
    if name == 'brunch_early':   # a sunny brunch cafe before opening: every chair still upside down on the tables, lights half on
        vgrad(ctx, Y0, FLOOR_Y, '#ffe0b2', '#fff8e1')
        for x in range(-500, 1600, 100): ctx.rectangle(x, 800, 50, FLOOR_Y - 800); src(ctx, '#ffffff', 0.25); ctx.fill()
        window(ctx, -420, 440, 380, 330, '#ffcc80', '#fff3e0', frame='#6d4c41', t=t)
        window(ctx, 1120, 440, 380, 330, '#ffcc80', '#fff3e0', frame='#6d4c41', t=t)
        for k, lx in enumerate((0, 540, 1080)):   # pendant lamps, only the middle one on
            ctx.move_to(lx, Y0); ctx.line_to(lx, 470); src(ctx, '#4e342e'); ctx.set_line_width(4); ctx.stroke()
            ctx.move_to(lx - 60, 520); ctx.line_to(lx - 30, 470); ctx.line_to(lx + 30, 470); ctx.line_to(lx + 60, 520); ctx.close_path(); fs(ctx, '#ffb300' if k == 1 else '#8d6e63', lw=4)
            if k == 1: glow(ctx, lx, 540, 220, (1, 0.85, 0.5), 0.35)
        for tx in (-330, 540, 1410):   # tables with chairs upside down on top
            rrect(ctx, tx - 150, 1040, 300, 24, 6); fs(ctx, '#8d6e63', lw=5); ctx.rectangle(tx - 10, 1064, 20, 186); src(ctx, '#5d4037'); ctx.fill()
            for sd in (-1, 1):
                cx = tx + sd * 70
                rrect(ctx, cx - 55, 1010, 110, 30, 6); fs(ctx, '#ef6c00', lw=4)
                for lx in (cx - 45, cx + 35): ctx.rectangle(lx, 860, 10, 150); src(ctx, '#4e342e'); ctx.fill()
                rrect(ctx, cx + (40 if sd > 0 else -60), 900, 20, 110, 4); src(ctx, '#ef6c00'); ctx.fill()
        # a mop and bucket by the table in the gap
        ctx.move_to(700, 1250); ctx.line_to(760, 900); src(ctx, '#a1887f'); ctx.set_line_width(10); ctx.stroke()
        rrect(ctx, 650, 1170, 110, 80, 10); fs(ctx, '#29b6f6', lw=5)
        floor_boards(ctx, '#d7ccc8', '#bcaaa4')
        return
    if name in ('party_flat', 'party_flat_up', 'party_flat_full'):   # a flat at 7 p.m. being decorated (one balloon, a big bag of flat ones, a ladder); full = balloons, streamers, guests jumping out
        full = name.endswith('full')
        vgrad(ctx, Y0, FLOOR_Y, '#80cbc4' if not full else '#f48fb1', '#e0f2f1' if not full else '#fce4ec')
        for x in range(-500, 1600, 160): ctx.rectangle(x, Y0, 80, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.12); ctx.fill()
        window(ctx, 1140, 450, 340, 360, '#1a237e', '#3949ab', frame='#fafafa', night=True, t=t)
        # a sofa at the far left
        rrect(ctx, -480, 990, 420, 260, 50); fs(ctx, '#5c6bc0', lw=7); rrect(ctx, -450, 1070, 360, 90, 30); fs(ctx, '#7986cb', lw=5)
        if full:
            _streamers(ctx, 430, t); _streamers(ctx, 560, t)
            rng = random.Random(31)
            for k in range(22): _balloon(ctx, -450 + k * 95 + rng.uniform(-20, 20), 560 + rng.uniform(0, 220), rng.uniform(40, 60), FUN[k % 6], t, k)
            _crowd(ctx, [-150, -60, 30, 1010, 1100, 1190, 1280], 1080, t, 1.5, seed=334, cheer=True)
            _crowd(ctx, [-100, 10, 400, 680, 1060, 1230], 1150, t, 1.75, seed=333, cheer=True)
            for k in range(30):   # confetti
                ctx.rectangle(-500 + (k * 167) % 2080, -300 + ((k * 211 + t * 160) % 1550), 14, 22); src(ctx, FUN[k % 6]); ctx.fill()
            # the table in the gap: a big birthday cake
            rrect(ctx, 360, 1040, 360, 26, 6); fs(ctx, '#fafafa', lw=5)
            for lx in (380, 680): ctx.rectangle(lx, 1066, 16, 184); src(ctx, '#eeeeee'); ctx.fill()
            rrect(ctx, 420, 920, 240, 120, 16); fs(ctx, '#fff59d', lw=6)
        elif name == 'party_flat_up':   # mid-decorating: streamers up, balloons everywhere, the bag empty
            _streamers(ctx, 430, t)
            rng = random.Random(32)
            for k in range(18): _balloon(ctx, -450 + k * 115 + rng.uniform(-20, 20), 600 + rng.uniform(0, 260), rng.uniform(40, 58), FUN[k % 6], t, k)
            rrect(ctx, 360, 1040, 360, 26, 6); fs(ctx, '#fafafa', lw=5)
            for lx in (380, 680): ctx.rectangle(lx, 1066, 16, 184); src(ctx, '#eeeeee'); ctx.fill()
        else:
            _streamers(ctx, 430, t, full=False)
            _balloon(ctx, 470, 760, 55, '#ff4081', t)   # exactly one balloon
            # the bag of flat balloons on the table in the gap and a step ladder
            rrect(ctx, 360, 1040, 360, 26, 6); fs(ctx, '#fafafa', lw=5)
            for lx in (380, 680): ctx.rectangle(lx, 1066, 16, 184); src(ctx, '#eeeeee'); ctx.fill()
            ctx.move_to(520, 1040); ctx.curve_to(470, 900, 700, 900, 660, 1040); ctx.close_path(); fs(ctx, '#e0e0e0', lw=5)
            for k in range(9): ellipse(ctx, 545 + (k % 3) * 40, 960 + (k // 3) * 22, 20, 9, 0.5 * k); src(ctx, FUN[k % 6]); ctx.fill()
            for sd in (-1, 1): ctx.move_to(1020 + sd * 60, 1250); ctx.line_to(1020 + sd * 20, 820); src(ctx, '#b0bec5'); ctx.set_line_width(12); ctx.stroke()
            for k in range(4): ctx.move_to(975 + k * 10, 1150 - k * 100); ctx.line_to(1065 - k * 10, 1150 - k * 100); src(ctx, '#b0bec5'); ctx.set_line_width(10); ctx.stroke()
        floor_boards(ctx, '#bcaaa4', '#a1887f')
        return


FUN_RGB = [(1, 0.25, 0.5), (1, 0.84, 0.25), (0.25, 0.77, 1), (0.41, 0.94, 0.68), (0.7, 0.53, 1), (1, 0.43, 0.25)]


def draw_front30(ctx, name, t):
    pass
