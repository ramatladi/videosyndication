"""Best Earthly Memes sets added 29 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere. Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875.
In the 16:9 video only y ~430-1250 shows behind the cast, so the jokes sit there."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets27 import _crowd, FUN

NEW29 = ['thermo_flat', 'thermo_flat_war', 'thermo_flat_cat', 'ginger_kitchen_sold', 'ginger_kitchen_oven', 'heater_store', 'ginger_kitchen', 'ginger_kitchen_night', 'ginger_stall',
         'pack_drive', 'country_road', 'barn_dance']
FRONT29 = []


def _dial(ctx, x, y, r, ang):
    """a round wall thermostat with no numbers: a blue-to-red arc and a needle at angle ang (-1 cold .. 1 hot)"""
    ctx.arc(x, y, r + 18, 0, 6.3); fs(ctx, '#eceff1', lw=7)
    n = 24
    for k in range(n):
        a0 = math.pi * (0.8 + 1.4 * k / n); a1 = math.pi * (0.8 + 1.4 * (k + 1) / n)
        u = k / (n - 1)
        col = (0.2 + 0.8 * u, 0.45 * (1 - abs(u - 0.5) * 2) + 0.3, 1.0 - 0.85 * u)
        ctx.arc(x, y, r - 10, a0, a1); ctx.set_source_rgb(*col); ctx.set_line_width(22); ctx.stroke()
    a = math.pi * 1.5 + ang * math.pi * 0.7
    ctx.move_to(x, y); ctx.line_to(x + (r - 30) * math.cos(a), y + (r - 30) * math.sin(a)); src(ctx, '#263238'); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(x, y, 16, 0, 6.3); src(ctx, '#263238'); ctx.fill()


def _cat(ctx, x, y, s=1.0, sleep=True, t=0.0):
    """Admiral, a black-and-white cat sitting (y = where it sits)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(70, -20); ctx.curve_to(150, -30, 150, -120 + 15 * math.sin(t * 2), 110, -150 + 15 * math.sin(t * 2)); src(ctx, '#212121'); ctx.set_line_width(18); ctx.stroke()   # tail
    ellipse(ctx, 0, -60, 90, 65); fs(ctx, '#212121', lw=6)
    ellipse(ctx, 0, -40, 45, 40); src(ctx, '#fafafa'); ctx.fill()
    for sd in (-1, 1):
        ctx.move_to(sd * 20, -150); ctx.line_to(sd * 60, -215); ctx.line_to(sd * 70, -140); ctx.close_path(); fs(ctx, '#212121', lw=5)
    ctx.arc(0, -140, 58, 0, 6.3); fs(ctx, '#212121', lw=6)
    ellipse(ctx, 0, -120, 30, 22); src(ctx, '#fafafa'); ctx.fill()
    for sd in (-1, 1):
        if sleep:
            ctx.arc(sd * 22, -148, 11, 0.3, math.pi - 0.3); src(ctx, '#fafafa'); ctx.set_line_width(5); ctx.stroke()
        else:
            ctx.arc(sd * 22, -150, 10, 0, 6.3); src(ctx, '#ffeb3b'); ctx.fill(); ctx.arc(sd * 22, -150, 4, 0, 6.3); src(ctx, '#111'); ctx.fill()
    ctx.arc(0, -128, 6, 0, 6.3); src(ctx, '#f48fb1'); ctx.fill()
    ctx.restore()


def _heater(ctx, x, y, s=1.0, t=0.0):
    """a big glowing space heater standing on the floor at y"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, -160, 260, (1, 0.5, 0.2), 0.28 + 0.06 * math.sin(t * 5))
    rrect(ctx, -110, -330, 220, 300, 30); fs(ctx, '#eceff1', lw=7)
    for k in range(5):
        rrect(ctx, -80, -300 + k * 52, 160, 30, 12); src(ctx, '#ff5722', 0.75 + 0.25 * math.sin(t * 6 + k)); ctx.fill()
    rrect(ctx, -130, -30, 260, 30, 10); fs(ctx, '#90a4ae', lw=5)
    ctx.restore()


def _ginger_house(ctx, x, y, s=1.0, crooked=False, lit=False, t=0.0):
    """a gingerbread house sitting at y: walls, icing roof, gumdrops, a door, a chimney (crooked = small, wonky, handmade)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if crooked: ctx.rotate(-0.06)
    ctx.rectangle(-110, -150, 220, 150); fs(ctx, '#b5651d', lw=6)
    ctx.rectangle(60, -260, 36, 80); fs(ctx, '#a0522d', lw=5)   # chimney
    ctx.move_to(-140, -140); ctx.line_to(0, -270 if not crooked else -250); ctx.line_to(140, -150 if not crooked else -120); ctx.close_path(); fs(ctx, '#8b4513', lw=6)
    for k in range(7):   # icing along the roof
        u = k / 6.0; px = -140 + 280 * u; py = -140 - (130 * (1 - abs(u - 0.5) * 2)) + (0 if not crooked else 10 * u)
        ctx.arc(px, py, 14, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
    rrect(ctx, -25, -80, 50, 80, 20); fs(ctx, '#ffccbc' if not lit else '#ffe082', lw=4)
    for sd in (-1, 1):
        rrect(ctx, sd * 70 - 22, -120, 44, 40, 6); src(ctx, '#ffe082' if lit else '#ffffff'); ctx.fill()
    for k in range(5): ctx.arc(-90 + k * 45, -12, 9, 0, 6.3); src(ctx, FUN[k % 6]); ctx.fill()   # gumdrops
    if not crooked:   # a little porch and the tiny swing
        ctx.rectangle(-150, -10, 300, 14); fs(ctx, '#a0522d', lw=4)
        ctx.move_to(-100, -150); ctx.line_to(-100 + 6 * math.sin(t * 2), -60); ctx.move_to(-70, -150); ctx.line_to(-70 + 6 * math.sin(t * 2), -60)
        src(ctx, '#ffffff'); ctx.set_line_width(3); ctx.stroke(); ctx.rectangle(-108 + 6 * math.sin(t * 2), -62, 46, 8); src(ctx, '#e53935'); ctx.fill()
    if lit: glow(ctx, 0, -100, 200, (1, 0.85, 0.5), 0.3)
    ctx.restore()


def _car(ctx, x, y, s=1.0, gifts=True, t=0.0):
    """a teal station wagon, side view, wheels on y; gifts = a tower of wrapped presents strapped on the roof"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -260, -170, 520, 120, 36); fs(ctx, '#26a69a', lw=7)
    ctx.move_to(-190, -170); ctx.line_to(-140, -270); ctx.line_to(200, -270); ctx.line_to(230, -170); ctx.close_path(); fs(ctx, '#26a69a', lw=7)
    for wx0, wx1 in ((-170, -20), (0, 100), (120, 210)):
        ctx.move_to(wx0, -180); ctx.line_to(wx0 + 30, -255); ctx.line_to(wx1, -255); ctx.line_to(wx1 + 10, -180); ctx.close_path(); src(ctx, '#b3e5fc'); ctx.fill()
    for wx in (-160, 160):
        ctx.arc(wx, -40, 52, 0, 6.3); fs(ctx, '#263238', lw=6); ctx.arc(wx, -40, 20, 0, 6.3); src(ctx, '#b0bec5'); ctx.fill()
    ellipse(ctx, 250, -120, 16, 12); src(ctx, '#fff59d'); ctx.fill()
    if gifts:
        stack = [(-150, 150, 70, '#e53935'), (20, 140, 90, '#7e57c2'), (-120, 120, 60, '#43a047'), (40, 100, 60, '#ffb300'), (-60, 110, 50, '#29b6f6')]
        yy = {0: -270}
        base = -270
        for k, (gx, gw, gh, c) in enumerate(stack):
            lvl = 0 if k < 2 else (1 if k < 4 else 2)
            gy = base - gh - (0 if lvl == 0 else (90 if lvl == 1 else 160))
            ctx.rectangle(gx, gy, gw, gh); fs(ctx, c, lw=5)
            ctx.rectangle(gx + gw / 2 - 8, gy, 16, gh); src(ctx, '#ffffff', 0.9); ctx.fill()
        ctx.move_to(-170, -275); ctx.line_to(-60, -440); ctx.line_to(190, -275); src(ctx, '#5d4037'); ctx.set_line_width(6); ctx.stroke()   # the strap
    ctx.restore()


def _cow(ctx, x, y, s=1.0, t=0.0, look=0.0):
    """one very calm brown cow, side view, hooves on y; look turns its head toward the viewer a little"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for lx in (-110, -60, 60, 110): ctx.rectangle(lx - 14, -110, 28, 110); fs(ctx, '#6d4c41', lw=5)
    ellipse(ctx, 0, -170, 170, 90); fs(ctx, '#8d6e63', lw=7)
    ellipse(ctx, -50, -190, 50, 35); src(ctx, '#fafafa'); ctx.fill(); ellipse(ctx, 70, -150, 40, 30); src(ctx, '#fafafa'); ctx.fill()
    ctx.move_to(-165, -190); ctx.curve_to(-230, -170 + 10 * math.sin(t * 3), -220, -120, -235, -90); src(ctx, '#6d4c41'); ctx.set_line_width(10); ctx.stroke()
    hx = 200 - look * 40
    ellipse(ctx, hx, -230, 70, 62); fs(ctx, '#8d6e63', lw=6)
    ellipse(ctx, hx + 10, -195, 52, 34); fs(ctx, '#f8bbd0', lw=4)
    for sd in (-1, 1):
        ctx.arc(hx + sd * 26 - 4, -250, 9, 0, 6.3); src(ctx, '#111'); ctx.fill()
        ctx.move_to(hx + sd * 40, -280); ctx.line_to(hx + sd * 60, -320); src(ctx, '#fff8e1'); ctx.set_line_width(12); ctx.stroke()
        ellipse(ctx, hx + sd * 75, -265, 28, 14, sd * 0.4); fs(ctx, '#8d6e63', lw=4)
    for sd in (-1, 1): ctx.arc(hx + 10 + sd * 18, -195, 6, 0, 6.3); src(ctx, '#5d4037'); ctx.fill()
    ctx.restore()


def _lantern(ctx, x, y, t, k):
    ctx.move_to(x, y - 60); ctx.line_to(x, y - 20); src(ctx, '#3e2723'); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, x - 22, y - 20, 44, 60, 10); src(ctx, '#ffd54f', 0.85 + 0.15 * math.sin(t * 4 + k)); ctx.fill()
    glow(ctx, x, y + 10, 90, (1, 0.85, 0.4), 0.25)


def _snow(ctx, t, n=30, a=0.85):
    for k in range(n): ctx.arc(-500 + (k * 173) % 2080, -300 + ((k * 211 + t * 90) % 1550), 7, 0, 6.3); src(ctx, '#ffffff', a); ctx.fill()


def draw29(ctx, name, t):
    if name in ('thermo_flat', 'thermo_flat_war', 'thermo_flat_cat'):   # a cosy-ish flat: the thermostat dial big on the wall in the gap; snowy window; radiator
        cat = name.endswith('cat')
        vgrad(ctx, Y0, FLOOR_Y, '#b39ddb', '#ede7f6')
        for x in range(-500, 1600, 140): ctx.rectangle(x, Y0, 70, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.1); ctx.fill()
        window(ctx, -440, 440, 360, 380, '#90caf9', '#e3f2fd', frame='#fafafa', t=t, clouds=False)
        ctx.save(); ctx.rectangle(-440, 440, 360, 380); ctx.clip(); _snow(ctx, t, 20); ctx.restore()
        window(ctx, 1150, 440, 360, 380, '#90caf9', '#e3f2fd', frame='#fafafa', t=t, clouds=False)
        ctx.save(); ctx.rectangle(1150, 440, 360, 380); ctx.clip(); _snow(ctx, t, 20); ctx.restore()
        # the thermostat: in the fight it swings hard left and right; with the cat on it, it sits exactly halfway
        ang = 0.0 if cat else 0.85 * math.tanh(8 * math.sin(t * 1.7))   # snaps hard hot / hard cold, never rests halfway
        _dial(ctx, 540, 720, 150, ang)
        # a shelf right under it
        rrect(ctx, 360, 900, 360, 26, 6); fs(ctx, '#8d6e63', lw=5)
        if cat:
            _cat(ctx, 540, 566, 0.8, sleep=True, t=t)   # sitting right on top of the dial, which points straight up
            glow(ctx, 540, 720, 600, (1, 0.8, 0.5), 0.12)
        else:   # Admiral asleep on the far windowsill for now
            _cat(ctx, -260, 840, 0.55, sleep=True, t=t)
        # radiator under the right window
        rrect(ctx, 1180, 1080, 300, 150, 10); fs(ctx, '#cfd8dc', lw=5)
        for k in range(7): ctx.rectangle(1195 + k * 40, 1095, 20, 120); src(ctx, '#b0bec5'); ctx.fill()
        # a couch with a knitted blanket at the far left
        rrect(ctx, -480, 980, 420, 270, 50); fs(ctx, '#4db6ac', lw=7); rrect(ctx, -450, 1060, 360, 100, 30); fs(ctx, '#80cbc4', lw=5)
        for k in range(5): ctx.rectangle(-430 + k * 70, 990, 40, 70); src(ctx, FUN[k % 6], 0.7); ctx.fill()
        plant(ctx, 1000, 1250, 0.8)
        floor_boards(ctx, '#bcaaa4', '#a1887f')
        ellipse(ctx, 540, 1470, 700, 110); src(ctx, '#f48fb1', 0.3); ctx.fill()
        if name != 'thermo_flat': _heater(ctx, 540, 1250, 0.78, t)   # the giant space heater, home from the store, under the dial
        return
    if name == 'heater_store':   # a home store aisle: glowing space heaters at the left, wool sweater stacks at the right, a giant heater in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#fff3e0', '#ffe0b2')
        for k in range(5): rrect(ctx, -420 + k * 440, 60, 300, 26, 10); src(ctx, '#ffffff', 0.9); ctx.fill()
        # heater shelves (left)
        rrect(ctx, -480, 440, 760, 810, 8); fs(ctx, '#90a4ae', lw=7)
        for j in range(3):
            ctx.rectangle(-470, 680 + j * 240, 740, 14); src(ctx, '#607d8b'); ctx.fill()
            for k in range(4): _heater(ctx, -380 + k * 175, 680 + j * 240, 0.42, t + k)
        # sweater shelves (right)
        rrect(ctx, 820, 440, 760, 810, 8); fs(ctx, '#a1887f', lw=7)
        for j in range(3):
            ctx.rectangle(830, 680 + j * 240, 740, 14); src(ctx, '#6d4c41'); ctx.fill()
            for k in range(5):
                for m in range(3):
                    rrect(ctx, 850 + k * 140, 640 + j * 240 - m * 46, 120, 42, 10); fs(ctx, FUN[(k + j + m) % 6], lw=4)
        # the biggest space heater in the store, on a plinth in the gap
        rrect(ctx, 390, 1150, 300, 100, 8); fs(ctx, '#eceff1', lw=6)
        _heater(ctx, 540, 1150, 1.25, t)
        floor_boards(ctx, '#e0e0e0', '#cfcfcf')
        return
    if name.startswith('ginger_kitchen'):   # a warm kitchen: the gingerbread house on a table in the gap
        night = name.endswith('night')
        vgrad(ctx, Y0, FLOOR_Y, '#ffcc80' if not night else '#4e342e', '#fff3e0' if not night else '#795548')
        for x in range(-500, 1600, 60):   # tiles
            for y in range(440, 900, 60): rrect(ctx, x + 4, y + 4, 52, 52, 6); src(ctx, '#ffffff', 0.18 if not night else 0.06); ctx.fill()
        window(ctx, 1130, 430, 360, 360, '#81d4fa' if not night else '#0d1b3e', '#e1f5fe' if not night else '#283593', frame='#fafafa', night=night, t=t, clouds=not night)
        ctx.save(); ctx.rectangle(1130, 430, 360, 360); ctx.clip(); _snow(ctx, t, 14); ctx.restore()
        # counter and oven at the left, with icing bags and gumdrop jars
        rrect(ctx, -480, 900, 560, 350, 8); fs(ctx, '#a1887f', lw=7); rrect(ctx, -500, 880, 600, 30, 6); fs(ctx, '#efebe9', lw=5)
        rrect(ctx, -440, 960, 220, 230, 10); fs(ctx, '#eceff1', lw=6); rrect(ctx, -420, 1000, 180, 120, 8); src(ctx, '#ff7043' if not night else '#3e2723', 0.7); ctx.fill()
        for k in range(3): rrect(ctx, -160 + k * 70, 780, 50, 100, 10); fs(ctx, '#e1f5fe', lw=4);
        for k in range(3):
            for m in range(4): ctx.arc(-145 + k * 70 + (m % 2) * 18, 860 - m * 18, 9, 0, 6.3); src(ctx, FUN[(k + m) % 6]); ctx.fill()
        # the table in the gap with the house on it
        rrect(ctx, 330, 1030, 420, 28, 6); fs(ctx, '#8d6e63', lw=6)
        for lx in (350, 710): ctx.rectangle(lx, 1058, 18, 192); src(ctx, '#6d4c41'); ctx.fill()
        if night:   # one tiny crooked house of his own, a lamp glow
            _ginger_house(ctx, 540, 1030, 0.5, crooked=True, lit=True, t=t)
            glow(ctx, 540, 900, 380, (1, 0.85, 0.5), 0.2)
        elif name == 'ginger_kitchen_sold':   # morning: the table is empty, a few crumbs
            for k in range(7): ctx.arc(420 + k * 40, 1022 - (k % 2) * 4, 5, 0, 6.3); src(ctx, '#8b4513'); ctx.fill()
        elif name == 'ginger_kitchen_oven':   # a toaster oven on the table: a tiny gingerbread house glowing inside it
            rrect(ctx, 380, 820, 320, 210, 18); fs(ctx, '#b0bec5', lw=7)
            rrect(ctx, 405, 845, 210, 160, 10); src(ctx, '#3e2723'); ctx.fill()
            ctx.save(); rrect(ctx, 405, 845, 210, 160, 10); ctx.clip(); _ginger_house(ctx, 510, 1000, 0.48, crooked=True, lit=True, t=t); ctx.restore()
            glow(ctx, 510, 930, 160, (1, 0.6, 0.2), 0.35)
            for k in range(2): ctx.arc(655, 880 + k * 60, 16, 0, 6.3); fs(ctx, '#263238', lw=4)
        else:
            _ginger_house(ctx, 540, 1030, 1.05, t=t)
        plant(ctx, 1000, 1250, 0.8)
        floor_boards(ctx, '#bcaaa4', '#a1887f')
        ellipse(ctx, 540, 1470, 700, 110); src(ctx, '#e57373', 0.3); ctx.fill()
        return
    if name == 'ginger_stall':   # a snowy winter street at dusk: a striped stall with towers of gingerbread houses, a queue of buyers
        vgrad(ctx, Y0, FLOOR_Y, '#5c6bc0', '#f8bbd0')
        x = -500; rng = random.Random(29)
        while x < 1580:   # houses behind
            w = rng.uniform(230, 330); h = rng.uniform(420, 600)
            ctx.rectangle(x, FLOOR_Y - 150 - h, w - 12, h); src(ctx, rng.choice(['#8d6e63', '#a1887f', '#90a4ae', '#b0bec5'])); ctx.fill()
            ctx.move_to(x - 10, FLOOR_Y - 150 - h); ctx.line_to(x + w / 2 - 6, FLOOR_Y - 230 - h); ctx.line_to(x + w - 2, FLOOR_Y - 150 - h); src(ctx, '#fafafa'); ctx.fill()
            for yy in range(int(FLOOR_Y - 100 - h), FLOOR_Y - 250, 110):
                for xx in range(int(x + 30), int(x + w - 70), 90): ctx.rectangle(xx, yy, 44, 54); src(ctx, '#ffe082', 0.85); ctx.fill()
            x += w
        for k in range(16): ctx.arc(-480 + k * 130, 420 + 22 * math.sin(k), 10, 0, 6.3); src(ctx, FUN[k % 6], 0.6 + 0.4 * ((int(t * 3) + k) % 2)); ctx.fill()
        # the queue of buyers at the far right and far left
        _crowd(ctx, [1250, 1380, 1510], 1140, t, 1.8, seed=41)
        _crowd(ctx, [-430, -300], 1140, t, 1.8, seed=42)
        # the stall in the gap: striped awning, a counter, towers of houses
        for k in range(6): ctx.rectangle(300 + k * 80, 700, 80, 90); src(ctx, '#e53935' if k % 2 else '#fafafa'); ctx.fill()
        for k in range(6): ctx.arc(340 + k * 80, 790, 40, 0, math.pi); src(ctx, '#e53935' if k % 2 else '#fafafa'); ctx.fill()
        for px in (310, 770): ctx.rectangle(px - 8, 790, 16, 460); src(ctx, '#6d4c41'); ctx.fill()
        rrect(ctx, 300, 1060, 480, 190, 8); fs(ctx, '#8d6e63', lw=6)
        for k, (hx, hy, s) in enumerate(((380, 1060, 0.38), (540, 1060, 0.42), (700, 1060, 0.38), (460, 950, 0.34), (620, 950, 0.34), (540, 850, 0.3))):
            if k >= 3: rrect(ctx, hx - 70, hy, 140, 12, 3); fs(ctx, '#d7ccc8', lw=3)
            _ginger_house(ctx, hx, hy, s, t=t)
        vgrad(ctx, FLOOR_Y, Y1, '#fafafa', '#cfd8dc')
        _snow(ctx, t, 26)
        return
    if name == 'pack_drive':   # a mother's house in the snowy morning: the station wagon in the gap, gifts strapped on the roof
        vgrad(ctx, Y0, FLOOR_Y, '#81d4fa', '#e1f5fe')
        # the house at the left
        rrect(ctx, -500, 480, 640, 770, 6); fs(ctx, '#ffccbc', lw=7)
        ctx.move_to(-540, 500); ctx.line_to(-180, 250); ctx.line_to(180, 500); ctx.close_path(); fs(ctx, '#8d6e63', lw=7)
        ctx.move_to(-540, 500); ctx.line_to(-180, 250); ctx.line_to(180, 500); src(ctx, '#ffffff'); ctx.set_line_width(20); ctx.stroke()
        for wx in (-420, -180): window(ctx, wx, 600, 150, 160, '#ffe082', '#fff8e1', frame='#fafafa', clouds=False)
        rrect(ctx, -30, 900, 130, 350, 8); fs(ctx, '#c62828', lw=6); ctx.arc(70, 1080, 9, 0, 6.3); src(ctx, '#ffd54f'); ctx.fill()
        # a wreath, a pine and a mailbox-free fence at the right
        ctx.arc(35, 960, 34, 0, 6.3); src(ctx, '#2e7d32'); ctx.set_line_width(16); ctx.stroke()
        for k in range(3):
            px = 1180 + k * 160
            for j in range(3):
                w = 120 - j * 30; yb = 1180 - j * 120
                ctx.move_to(px - w, yb); ctx.line_to(px, yb - 170); ctx.line_to(px + w, yb); ctx.close_path(); src(ctx, '#2e7d32'); ctx.fill()
                ctx.move_to(px - w * 0.5, yb - 80); ctx.line_to(px, yb - 170); ctx.line_to(px + w * 0.5, yb - 80); ctx.close_path(); src(ctx, '#ffffff'); ctx.fill()
        vgrad(ctx, FLOOR_Y - 20, Y1, '#fafafa', '#cfd8dc')
        ctx.rectangle(X0, 1300, X1 - X0, 220); src(ctx, '#90a4ae', 0.5); ctx.fill()   # the cleared driveway
        _car(ctx, 560, 1260, 0.95, gifts=True, t=t)
        _snow(ctx, t, 18, 0.7)
        return
    if name == 'country_road':   # snowy farmland: a fence, a fork with two blank arrow signs, the very calm cow in the gap
        vgrad(ctx, Y0, 900, '#90caf9', '#e3f2fd')
        for k in range(4):   # rolling white hills
            ellipse(ctx, -400 + k * 650, 980, 520, 220); src(ctx, '#fafafa' if k % 2 else '#eceff1'); ctx.fill()
        # a far red barn and silo on the hill (right)
        rrect(ctx, 1150, 640, 230, 200, 6); fs(ctx, '#c62828', lw=6); ctx.move_to(1135, 645); ctx.line_to(1265, 560); ctx.line_to(1395, 645); ctx.close_path(); fs(ctx, '#8d1c1c', lw=6)
        rrect(ctx, 1400, 560, 90, 280, 40); fs(ctx, '#b0bec5', lw=6)
        vgrad(ctx, 900, Y1, '#f5f5f5', '#e0e0e0')
        # the road crossing the front
        ctx.rectangle(X0, 1300, X1 - X0, 200); src(ctx, '#78909c'); ctx.fill()
        for x in range(-500, 1600, 200): ctx.rectangle(x + ((-t * 260) % 200) - 100, 1395, 100, 14); src(ctx, '#fff59d'); ctx.fill()
        # the fence behind the cow
        ctx.rectangle(X0, 1010, X1 - X0, 12); src(ctx, '#6d4c41'); ctx.fill(); ctx.rectangle(X0, 1080, X1 - X0, 12); src(ctx, '#6d4c41'); ctx.fill()
        for x in range(-500, 1600, 110): rrect(ctx, x, 970, 26, 180, 4); fs(ctx, '#8d6e63', lw=3)
        _cow(ctx, 540, 1230, 0.85, t=t, look=0.6 + 0.4 * math.sin(t * 0.7))
        _car(ctx, 1390, 1330, 0.72, gifts=True, t=t)   # their car, pulled over on the verge at the right
        # the signpost at the far left: two blank arrows pointing opposite ways
        ctx.rectangle(-260, 760, 20, 490); src(ctx, '#6d4c41'); ctx.fill()
        ctx.move_to(-250, 800); ctx.line_to(-60, 800); ctx.line_to(-20, 840); ctx.line_to(-60, 880); ctx.line_to(-250, 880); ctx.close_path(); fs(ctx, '#fff8e1', lw=5)
        ctx.move_to(-250, 900); ctx.line_to(-440, 900); ctx.line_to(-480, 940); ctx.line_to(-440, 980); ctx.line_to(-250, 980); ctx.close_path(); fs(ctx, '#fff8e1', lw=5)
        _snow(ctx, t, 14, 0.6)
        return
    if name == 'barn_dance':   # inside a big red barn at night: lanterns, hay bales, neighbours dancing, the cow watching from a stall in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#8d1c1c', '#c62828')
        for x in range(-500, 1600, 100): ctx.rectangle(x, Y0, 8, FLOOR_Y - Y0); src(ctx, '#000000', 0.18); ctx.fill()
        for x0 in (-500, 540):   # roof beams
            ctx.move_to(x0, 380); ctx.line_to(x0 + 520, 250); ctx.line_to(x0 + 1040, 380); src(ctx, '#4e342e'); ctx.set_line_width(26); ctx.stroke()
        for k in range(10): _lantern(ctx, -440 + k * 220, 470 + 30 * (k % 2), t, k)
        # the stall in the gap, the cow looking over the half door
        rrect(ctx, 330, 760, 420, 490, 6); fs(ctx, '#5d4037', lw=7)
        ctx.save(); ctx.rectangle(330, 600, 420, 400); ctx.clip(); _cow(ctx, 470, 1150, 0.95, t=t, look=1.0); ctx.restore()
        rrect(ctx, 330, 1000, 420, 250, 6); fs(ctx, '#a1887f', lw=7)
        ctx.move_to(330, 1000); ctx.line_to(750, 1250); ctx.move_to(750, 1000); ctx.line_to(330, 1250); src(ctx, '#6d4c41'); ctx.set_line_width(14); ctx.stroke()
        # hay bales at both sides
        for hx, hy in ((-470, 1100), (-300, 1100), (-390, 960), (1190, 1100), (1360, 1100), (1280, 960)):
            rrect(ctx, hx, hy, 160, 140, 12); fs(ctx, '#ffca28', lw=5)
            for m in range(3): ctx.move_to(hx + 15, hy + 30 + m * 40); ctx.line_to(hx + 145, hy + 30 + m * 40); src(ctx, '#f9a825'); ctx.set_line_width(4); ctx.stroke()
        # neighbours dancing behind, waving
        _crowd(ctx, [-120, 0, 1060, 1150], 1060, t, 1.6, seed=55, cheer=True)
        vgrad(ctx, FLOOR_Y, Y1, '#a1887f', '#8d6e63')
        for k in range(30): ctx.move_to(-500 + (k * 71) % 2080, FLOOR_Y + 20 + (k * 37) % 300); ctx.line_to(-470 + (k * 71) % 2080, FLOOR_Y + 10 + (k * 37) % 300); src(ctx, '#ffca28', 0.8); ctx.set_line_width(4); ctx.stroke()
        return


def draw_front29(ctx, name, t):
    pass
