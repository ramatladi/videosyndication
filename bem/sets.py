"""Extra Best Earthly Memes sets (13 Dec 2026), drawn in the same world as engine/scenes.py
(1080 wide, floor at FLOOR_Y, drawn over x -500..1580). No lettering anywhere: signs are shapes and icons only."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import cairo
from cast import hexc, src, ellipse, fs, rrect, shade
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1

NEW = ['food_truck', 'laundromat', 'rooftop_night', 'gym', 'backyard', 'arcade',
       'snow_driveways', 'diner', 'ice_night', 'dog_park',   # these four added 14 Dec 2026
       'attic', 'post_office', 'dining_room', 'appliance_store', 'bus_stop']   # added 15 Dec 2026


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
    else:
        raise ValueError(f'unknown bem set {name}')
