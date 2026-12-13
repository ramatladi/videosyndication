"""Extra Best Earthly Memes sets (13 Dec 2026), drawn in the same world as engine/scenes.py
(1080 wide, floor at FLOOR_Y, drawn over x -500..1580). No lettering anywhere: signs are shapes and icons only."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import cairo
from cast import hexc, src, ellipse, fs, rrect, shade
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW = ['food_truck', 'laundromat', 'rooftop_night', 'gym', 'backyard', 'arcade']


def _string_lights(ctx, t, y0=380, amp=40, cols=('#ff5252', '#ffd740', '#69f0ae', '#40c4ff')):
    pts = [(-480 + i * 90, y0 + amp * math.sin(i * 0.9)) for i in range(24)]
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    src(ctx, '#222222'); ctx.set_line_width(3); ctx.stroke()
    for i, (lx, ly) in enumerate(pts):
        ctx.arc(lx, ly + 10, 11, 0, 6.3); src(ctx, cols[i % len(cols)]); ctx.fill()
        glow(ctx, lx, ly + 10, 50, (1, 0.9, 0.6), 0.22 + 0.12 * math.sin(t * 3 + i))


def draw(ctx, name, t):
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
    else:
        raise ValueError(f'unknown bem set {name}')
