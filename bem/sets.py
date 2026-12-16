"""Extra Best Earthly Memes sets (13 Dec 2026), drawn in the same world as engine/scenes.py
(1080 wide, floor at FLOOR_Y, drawn over x -500..1580). No lettering anywhere: signs are shapes and icons only."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import cairo
from cast import hexc, src, ellipse, fs, rrect, shade
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW = ['food_truck', 'laundromat', 'rooftop_night', 'gym', 'backyard', 'arcade',
       'snow_driveways', 'diner', 'ice_night', 'dog_park',   # these four added 14 Dec 2026
       'attic', 'post_office', 'dining_room', 'appliance_store', 'bus_stop',   # added 15 Dec 2026
       'break_room', 'quiet_flat', 'bowling', 'trattoria', 'noodle_bar', 'loft', 'loft_empty', 'rented_bed', 'stoop']   # added 16 Dec 2026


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
    else:
        raise ValueError(f'unknown bem set {name}')
