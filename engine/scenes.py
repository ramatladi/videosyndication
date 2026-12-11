"""Procedural backdrops. World is 1080 wide x 1920 tall; floor line at FLOOR_Y; drawn over x -500..1580.
draw_scene(ctx, name, t) draws the background; draw_front(ctx, name, t) draws foreground props (desks etc.)."""
import math, random, cairo, sys, os
from cast import hexc, src, ellipse, fs, rrect, shade

FLOOR_Y = 1250
X0, X1, Y0, Y1 = -500, 1580, -300, 2350
SCENES = ['studio', 'kitchen', 'living_room', 'classroom', 'office', 'street_night', 'park_day', 'stadium', 'bedroom', 'barn', 'halloween_porch', 'dollar_store', 'snowy_street', 'cozy_cabin', 'winter_market']

def vgrad(ctx, y0, y1, c0, c1, x0=X0, x1=X1, ya=None, yb=None):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *hexc(c0)); g.add_color_stop_rgba(1, *hexc(c1))
    ctx.set_source(g); ctx.rectangle(x0, ya if ya is not None else y0, x1 - x0, (yb if yb is not None else y1) - (ya if ya is not None else y0)); ctx.fill()

def glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb, a); g.add_color_stop_rgba(1, *rgb, 0)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.arc(x, y, r, 0, 6.3); ctx.fill(); ctx.restore()

def floor_boards(ctx, c0, c1, line='#00000040'):
    vgrad(ctx, FLOOR_Y, Y1, c0, c1)
    for xb in range(-2600, 3700, 140):
        x1 = 540 + (xb - 540) * 0.12
        ctx.move_to(x1, FLOOR_Y); ctx.line_to(xb, Y1); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.set_line_width(3); ctx.stroke()

def window(ctx, x, y, w, h, sky0, sky1, frame='#ffffff', night=False, t=0, clouds=True):
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 10); src(ctx, frame); ctx.fill()
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *hexc(sky0)); g.add_color_stop_rgba(1, *hexc(sky1))
    ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()
    if night:
        ctx.arc(x + w * 0.7, y + h * 0.3, 40, 0, 6.3); src(ctx, '#f7f1d5'); ctx.fill()
    elif clouds:
        for i in range(3):
            cx = x + ((i * 170 + t * 12) % (w + 160)) - 80
            ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
            for dx, r in ((0, 34), (34, 44), (72, 30)): ctx.arc(cx + dx, y + 60 + i * 50, r, 0, 6.3)
            src(ctx, '#ffffff', 0.9); ctx.fill(); ctx.restore()
    ctx.rectangle(x + w / 2 - 6, y, 12, h); ctx.rectangle(x, y + h / 2 - 6, w, 12); src(ctx, frame); ctx.fill()

def plant(ctx, x, y, s=1.0):
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.32
        ellipse(ctx, x + math.cos(a) * 70 * s, y - 90 * s + math.sin(a) * 60 * s, 26 * s, 70 * s, a + math.pi / 2); fs(ctx, '#2ecc71' if i % 2 else '#27ae60', lw=4)
    ctx.move_to(x - 55 * s, y - 40 * s); ctx.line_to(x + 55 * s, y - 40 * s); ctx.line_to(x + 40 * s, y + 60 * s); ctx.line_to(x - 40 * s, y + 60 * s); ctx.close_path(); fs(ctx, '#d35400', lw=5)

def draw_scene(ctx, name, t):
    rng = random.Random(name)
    if name == 'studio':
        vgrad(ctx, Y0, FLOOR_Y, '#0f1c3d', '#1d2f5f')
        for i in range(12):
            x = -400 + i * 170; ctx.rectangle(x, Y0, 10, FLOOR_Y - Y0); ctx.set_source_rgba(1, 1, 1, 0.03); ctx.fill()
        rrect(ctx, 220, 260, 640, 240, 40); ctx.set_source_rgba(1, 0.3, 0.6, 0.12); ctx.fill()
        rrect(ctx, 220, 260, 640, 240, 40); src(ctx, '#ff4fa3'); ctx.set_line_width(10); ctx.stroke()
        ctx.arc(330, 380, 60, 0, 6.3); src(ctx, '#ff4fa3'); ctx.set_line_width(10); ctx.stroke()
        for k in range(4): rrect(ctx, 430 + k * 100, 340 + (k % 2) * 30, 70, 90 - (k % 2) * 30, 10); src(ctx, '#4fd1ff'); ctx.fill()
        glow(ctx, 540, 380, 520, (1, 0.3, 0.6), 0.18)
        for x in (60, 1020):
            ctx.rectangle(x - 70, 600, 140, 600); src(ctx, '#162a52'); ctx.fill()
            for y in range(640, 1180, 110):
                for k in range(3): rrect(ctx, x - 55 + k * 38, y, 30, 80, 4); src(ctx, ['#f39c12', '#e74c3c', '#9b59b6', '#1abc9c'][(y // 110 + k) % 4]); ctx.fill()
        floor_boards(ctx, '#2c2238', '#120d18')
    elif name == 'kitchen':
        vgrad(ctx, Y0, FLOOR_Y, '#fdf2e9', '#f6e1cf')
        for y in range(700, 1000, 60):
            for x in range(-500, 1600, 60): ctx.rectangle(x + 2, y + 2, 56, 56); src(ctx, '#ffffff'); ctx.fill()
        window(ctx, 360, 230, 360, 300, '#7ec8f2', '#d6f0ff', t=t)
        for x in (-500, 760):
            ctx.rectangle(x, 160, 820 if x < 0 else 820, 300); ctx.set_source_rgba(0, 0, 0, 0)
        for x0, x1 in ((-500, 300), (780, 1580)):
            for x in range(x0, x1, 160): rrect(ctx, x + 8, 140, 144, 300, 14); fs(ctx, '#7fb3a6', lw=5)
        rrect(ctx, -500, 1000, 2080, 40, 6); src(ctx, '#ecf0f1'); ctx.fill()
        for x in range(-500, 1580, 200): rrect(ctx, x + 10, 1040, 180, 210, 12); fs(ctx, '#5d9c8c', lw=5); ctx.arc(x + 100, 1080, 8, 0, 6.3); src(ctx, '#ecf0f1'); ctx.fill()
        rrect(ctx, 1150, 380, 260, 870, 30); fs(ctx, '#dfe6e9', lw=6); ctx.move_to(1150, 700); ctx.line_to(1410, 700); src(ctx, '#7f8c8d'); ctx.set_line_width(5); ctx.stroke()
        for k, c in enumerate(('#e74c3c', '#f1c40f', '#2ecc71')): ctx.arc(150 + k * 70, 960, 30, 0, 6.3); fs(ctx, c, lw=4)
        vgrad(ctx, FLOOR_Y, Y1, '#c8a27a', '#8e6b4a')
        for y in range(FLOOR_Y, Y1, 100):
            for x in range(-500 + (y // 100 % 2) * 50, 1600, 100): ctx.rectangle(x, y, 50, 50); ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill()
    elif name == 'living_room':
        vgrad(ctx, Y0, FLOOR_Y, '#d9c3a5', '#c4a982')
        for x in range(-500, 1600, 90): ctx.rectangle(x, Y0, 40, FLOOR_Y - Y0); ctx.set_source_rgba(1, 1, 1, 0.07); ctx.fill()
        window(ctx, 120, 260, 300, 380, '#5d6d7e', '#a9cce3', frame='#f5f5f5', t=t)
        rrect(ctx, 600, 330, 380, 240, 16); fs(ctx, '#2d3436'); rrect(ctx, 620, 350, 340, 200, 8); src(ctx, '#74b9ff'); ctx.fill()
        glow(ctx, 790, 450, 300, (0.4, 0.7, 1), 0.12)
        rrect(ctx, -300, 820, 1700, 260, 80); fs(ctx, '#6c5ce7', lw=7)
        rrect(ctx, -320, 950, 1740, 300, 60); fs(ctx, '#5a4bd1', lw=7)
        for x in (100, 380, 660, 940): rrect(ctx, x, 860, 220, 150, 50); fs(ctx, '#a29bfe', lw=5)
        ctx.move_to(-200, 600); ctx.line_to(-120, 300); ctx.line_to(-40, 600); src(ctx, '#ffeaa7'); ctx.fill(); glow(ctx, -120, 500, 300, (1, 0.9, 0.5), 0.2)
        floor_boards(ctx, '#a1724a', '#6e4b2e')
        ellipse(ctx, 540, 1500, 700, 140); src(ctx, '#e17055', 0.5); ctx.fill()
    elif name == 'classroom':
        vgrad(ctx, Y0, FLOOR_Y, '#f3e6c8', '#e8d4a8')
        rrect(ctx, 120, 220, 840, 460, 14); fs(ctx, '#2d5a3d', '#8b5a2b', 22)
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(60)
        for i, txt in enumerate(('2 + 2 = ?', 'a b c', 'quiz today!')): ctx.move_to(190, 330 + i * 110); ctx.set_source_rgba(1, 1, 1, 0.75); ctx.show_text(txt)
        ctx.arc(1150, 300, 90, 0, 6.3); fs(ctx, '#ffffff', lw=10)
        ctx.move_to(1150, 300); ctx.line_to(1150 + 50 * math.sin(t), 300 - 50 * math.cos(t)); src(ctx, '#000000'); ctx.set_line_width(8); ctx.stroke()
        for x in (-260, 1330): window(ctx, x - 130, 260, 260, 360, '#81d4fa', '#e1f5fe', t=t)
        floor_boards(ctx, '#b0a18a', '#7f7260')
        for x in (-150, 1230):
            rrect(ctx, x - 140, 1050, 280, 40, 8); fs(ctx, '#d6a35c', lw=5)
            for s in (-1, 1): ctx.rectangle(x + s * 110 - 8, 1090, 16, 160); src(ctx, '#7f8c8d'); ctx.fill()
    elif name == 'office':
        vgrad(ctx, Y0, FLOOR_Y, '#dfe9f3', '#c9d6e3')
        for x in range(-400, 1500, 520):
            window(ctx, x, 180, 400, 520, '#a7c7e7', '#e8f1fb', frame='#95a5a6', t=t)
            for y in range(180, 700, 26): ctx.rectangle(x, y, 400, 10); src(ctx, '#ecf0f1', 0.85); ctx.fill()
        rrect(ctx, -500, 900, 2080, 350, 0); src(ctx, '#7f8c8d'); ctx.fill()
        for x in range(-480, 1580, 360): rrect(ctx, x, 880, 340, 370, 12); fs(ctx, '#95a5a6', lw=5)
        for x in (60, 1000): rrect(ctx, x - 90, 770, 180, 120, 10); fs(ctx, '#2d3436'); rrect(ctx, x - 80, 780, 160, 100, 6); src(ctx, '#55efc4'); ctx.fill()
        plant(ctx, 540, 1150, 0.9)
        floor_boards(ctx, '#6c7a89', '#3d4855')
    elif name == 'street_night':
        vgrad(ctx, Y0, FLOOR_Y, '#0b1026', '#2b2d5c')
        for i in range(40): ctx.arc(rng.uniform(-400, 1500), rng.uniform(-250, 500), rng.uniform(1, 3), 0, 6.3); ctx.set_source_rgba(1, 1, 0.9, 0.4 + 0.4 * math.sin(t * 2 + i)); ctx.fill()
        ctx.arc(860, 220, 90, 0, 6.3); src(ctx, '#f7f1d5'); ctx.fill(); glow(ctx, 860, 220, 300, (0.8, 0.85, 1), 0.25)
        x = -500
        while x < 1580:
            w = rng.uniform(220, 360); h = rng.uniform(500, 1000)
            ctx.rectangle(x, FLOOR_Y - h, w - 10, h); src(ctx, rng.choice(['#1e2a4a', '#24305a', '#1a2340'])); ctx.fill()
            for yy in range(int(FLOOR_Y - h + 40), FLOOR_Y - 60, 90):
                for xx in range(int(x + 25), int(x + w - 50), 70):
                    on = rng.random() > 0.45
                    ctx.rectangle(xx, yy, 40, 55); ctx.set_source_rgba(1, 0.85, 0.45, 0.85) if on else src(ctx, '#11182e'); ctx.fill()
            x += w
        vgrad(ctx, FLOOR_Y, Y1, '#3b3b4f', '#1c1c28')
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, 40); src(ctx, '#6c6c80'); ctx.fill()
        for lx in (-80, 1160):
            ctx.rectangle(lx - 10, 500, 20, FLOOR_Y - 500); src(ctx, '#2d3436'); ctx.fill()
            ellipse(ctx, lx, 500, 50, 24); src(ctx, '#ffeaa7'); ctx.fill(); glow(ctx, lx, 520, 420, (1, 0.85, 0.5), 0.3)
    elif name == 'park_day':
        vgrad(ctx, Y0, FLOOR_Y, '#74b9ff', '#dff3ff')
        ctx.arc(900, 120, 110, 0, 6.3); src(ctx, '#ffe066'); ctx.fill(); glow(ctx, 900, 120, 380, (1, 0.95, 0.6), 0.35)
        for i in range(3):
            cx = ((i * 520 + t * 18) % 2200) - 500
            for dx, r in ((0, 60), (60, 80), (140, 55)): ctx.arc(cx + dx, 200 + i * 90, r, 0, 6.3)
            src(ctx, '#ffffff', 0.95); ctx.fill()
        ctx.move_to(X0, 1000); ctx.curve_to(0, 860, 500, 980, 900, 900); ctx.curve_to(1200, 860, 1400, 940, X1, 920); ctx.line_to(X1, FLOOR_Y); ctx.line_to(X0, FLOOR_Y); ctx.close_path(); src(ctx, '#7bc96f'); ctx.fill()
        for tx in (-180, 1200, 980):
            ctx.rectangle(tx - 26, 820, 52, 400); src(ctx, '#7a5230'); ctx.fill()
            for dx, dy, r in ((0, 700, 180), (-110, 780, 130), (110, 780, 130), (0, 600, 120)): ctx.arc(tx + dx, dy, r, 0, 6.3); fs(ctx, '#3fa34d', lw=5)
        rrect(ctx, 160, 1060, 300, 30, 8); fs(ctx, '#a0522d', lw=4); rrect(ctx, 160, 1000, 300, 26, 8); fs(ctx, '#a0522d', lw=4)
        vgrad(ctx, FLOOR_Y, Y1, '#6ab04c', '#3d7a2a')
        for i in range(160):
            x = rng.uniform(X0, X1); y = rng.uniform(FLOOR_Y, Y1)
            ctx.move_to(x, y); ctx.line_to(x + 6, y - 22); ctx.set_source_rgba(0.2, 0.45, 0.15, 0.6); ctx.set_line_width(4); ctx.stroke()
    elif name == 'stadium':
        vgrad(ctx, Y0, 400, '#0c1445', '#26306b')
        for lx in (-200, 1280):
            for k in range(3): ctx.arc(lx + (k - 1) * 50, 60, 22, 0, 6.3); src(ctx, '#fffde7'); ctx.fill()
            glow(ctx, lx, 60, 420, (1, 1, 0.85), 0.35)
        for row in range(10):
            y = 300 + row * 75
            ctx.rectangle(X0, y, X1 - X0, 75); src(ctx, '#2c3e50' if row % 2 else '#34495e'); ctx.fill()
            for x in range(-480 + (row % 2) * 30, 1580, 60):
                ctx.arc(x, y + 30, 18, 0, 6.3); src(ctx, rng.choice(['#e74c3c', '#3498db', '#f1c40f', '#ecf0f1', '#2ecc71'])); ctx.fill()
        rrect(ctx, 290, 120, 500, 150, 14); fs(ctx, '#111111', '#7f8c8d', 10)
        ctx.select_font_face('DejaVu Sans Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(90)
        ctx.move_to(350, 230); src(ctx, '#f39c12'); ctx.show_text('HOME 21')
        ctx.rectangle(X0, 1050, X1 - X0, 200); src(ctx, '#1e3d2f'); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, '#2e8b3a', '#1d5e26')
        for y in range(FLOOR_Y + 120, Y1, 260): ctx.rectangle(X0, y, X1 - X0, 12); src(ctx, '#ffffff', 0.8); ctx.fill()
    elif name == 'bedroom':
        vgrad(ctx, Y0, FLOOR_Y, '#c8b6e2', '#b39ddb')
        window(ctx, 640, 240, 340, 340, '#1a237e', '#5c6bc0', frame='#f3e5f5', night=True, t=t)
        for k, (x, c) in enumerate(((120, '#ff7675'), (330, '#74b9ff'))): rrect(ctx, x, 280, 160, 220, 8); fs(ctx, c, lw=5)
        for i in range(14):
            x = -400 + i * 140; ctx.arc(x, 150 + 30 * math.sin(i), 10, 0, 6.3); src(ctx, '#fff59d'); ctx.fill(); glow(ctx, x, 150 + 30 * math.sin(i), 60, (1, 0.95, 0.5), 0.25)
        rrect(ctx, -460, 880, 760, 370, 40); fs(ctx, '#fd79a8', lw=7); rrect(ctx, -440, 820, 260, 120, 40); fs(ctx, '#ffffff', lw=6)
        floor_boards(ctx, '#a1887f', '#6d4c41')
    elif name == 'halloween_porch':
        vgrad(ctx, Y0, FLOOR_Y, '#1b1035', '#3c2a63')
        ctx.arc(250, 200, 100, 0, 6.3); src(ctx, '#f7e7b4'); ctx.fill(); glow(ctx, 250, 200, 360, (1, 0.9, 0.6), 0.3)
        rrect(ctx, 420, 300, 1300, 950, 0); src(ctx, '#3b2f2f'); ctx.fill()
        for y in range(300, 1250, 50): ctx.move_to(420, y); ctx.line_to(1580, y); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, 700, 560, 280, 690, 10); fs(ctx, '#5b3a29', lw=8); ctx.arc(940, 920, 14, 0, 6.3); src(ctx, '#f1c40f'); ctx.fill()
        window(ctx, 1060, 520, 260, 260, '#f39c12', '#e67e22', frame='#2d2020', night=False, t=0, clouds=False)
        glow(ctx, 1190, 650, 300, (1, 0.6, 0.2), 0.3)
        for k, x in enumerate((-300, -120, 1280)):
            r = 70 - k * 10; y = FLOOR_Y - r
            ellipse(ctx, x, y, r * 1.2, r); fs(ctx, '#e67e22', lw=6)
            for s in (-1, 1): ctx.move_to(x + s * r * 0.4, y - r * 0.3); ctx.line_to(x + s * r * 0.15, y); ctx.line_to(x + s * r * 0.6, y); ctx.close_path(); src(ctx, '#ffd166'); ctx.fill()
            glow(ctx, x, y, r * 3, (1, 0.6, 0.15), 0.25)
        floor_boards(ctx, '#5d4037', '#2e1f1a')
    elif name == 'dollar_store':   # bright discount store: shelves of colourful boxes, price signs
        vgrad(ctx, Y0, FLOOR_Y, '#fff8e1', '#ffe9b0')
        for i in range(10): ctx.rectangle(-480 + i * 220, 40, 160, 22); src(ctx, '#ffffff', 0.9); ctx.fill(); glow(ctx, -400 + i * 220, 60, 160, (1, 1, 0.9), 0.15)
        for x0 in (-470, 790):
            rrect(ctx, x0, 300, 760, 900, 10); fs(ctx, '#b0bec5', lw=6)
            for si, y in enumerate(range(360, 1180, 200)):
                ctx.rectangle(x0, y + 150, 760, 18); src(ctx, '#78909c'); ctx.fill()
                xx = x0 + 20
                while xx < x0 + 720:
                    w = rng.uniform(50, 110); h = rng.uniform(70, 145)
                    rrect(ctx, xx, y + 150 - h, w - 6, h, 6); fs(ctx, rng.choice(['#e74c3c', '#3498db', '#f1c40f', '#2ecc71', '#9b59b6', '#e67e22', '#ff7eb6']), lw=3); xx += w
        rrect(ctx, 330, 150, 420, 150, 18); fs(ctx, '#e53935', '#ffffff', 8)
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(84)
        ctx.move_to(375, 260); src(ctx, '#ffffff'); ctx.show_text('ALL $1')
        for k, x in enumerate((-300, 1020)):
            rrect(ctx, x, 230, 150, 90, 10); fs(ctx, '#ffeb3b', lw=4); ctx.set_font_size(54); ctx.move_to(x + 18, 295); src(ctx, '#d32f2f'); ctx.show_text('SALE')
        vgrad(ctx, FLOOR_Y, Y1, '#eceff1', '#b0bec5')
        for y in range(FLOOR_Y, Y1, 110):
            for x in range(-500 + (y // 110 % 2) * 110, 1600, 220): ctx.rectangle(x, y, 110, 110); ctx.set_source_rgba(0, 0, 0, 0.06); ctx.fill()
    elif name == 'snowy_street':   # winter evening street: string lights, snow piles, falling snow
        vgrad(ctx, Y0, FLOOR_Y, '#1c2a4a', '#4a6a9a')
        x = -500
        while x < 1580:
            w = rng.uniform(260, 380); h = rng.uniform(600, 900)
            ctx.rectangle(x, FLOOR_Y - h, w - 14, h); src(ctx, rng.choice(['#7b3f3f', '#4e5d6c', '#5d4a6e', '#3f6b5a'])); ctx.fill()
            ctx.rectangle(x - 6, FLOOR_Y - h - 26, w + 2, 30); src(ctx, '#f5f9ff'); ctx.fill()
            for yy in range(int(FLOOR_Y - h + 70), FLOOR_Y - 120, 150):
                for xx in range(int(x + 30), int(x + w - 80), 110):
                    rrect(ctx, xx, yy, 60, 80, 6); ctx.set_source_rgba(1, 0.82, 0.45, 0.9 if rng.random() > 0.3 else 0.15); ctx.fill()
            x += w
        for i in range(24):
            lx = -480 + i * 90; ly = 420 + 40 * math.sin(i * 0.9)
            ctx.arc(lx, ly, 11, 0, 6.3); src(ctx, ['#ff5252', '#ffd740', '#69f0ae', '#40c4ff'][i % 4]); ctx.fill()
            glow(ctx, lx, ly, 50, (1, 0.9, 0.6), 0.25 + 0.15 * math.sin(t * 3 + i))
        ctx.move_to(-480, 420); [ctx.line_to(-480 + i * 90, 420 + 40 * math.sin(i * 0.9)) for i in range(24)]; src(ctx, '#222222'); ctx.set_line_width(3); ctx.stroke()
        vgrad(ctx, FLOOR_Y, Y1, '#e3ecf7', '#aebfd6')
        for x in (-380, 300, 1250): ellipse(ctx, x, FLOOR_Y + 10, 200, 60); src(ctx, '#ffffff'); ctx.fill()
        for i in range(90):
            sx = (rng.uniform(X0, X1) + 30 * math.sin(t + i)) ; sy = (rng.uniform(Y0, FLOOR_Y) + t * 90 * rng.uniform(0.6, 1.2)) % (FLOOR_Y - Y0) + Y0
            ctx.arc(sx, sy, rng.uniform(3, 7), 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
    elif name == 'cozy_cabin':   # grandma's knitting room: log walls, fireplace, yarn baskets, wreath
        vgrad(ctx, Y0, FLOOR_Y, '#8d5a34', '#6d4326')
        for y in range(-300, FLOOR_Y, 90):
            ctx.rectangle(X0, y, X1 - X0, 80); src(ctx, '#9c6640' if (y // 90) % 2 else '#8a5733'); ctx.fill()
            ctx.move_to(X0, y + 80); ctx.line_to(X1, y + 80); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.set_line_width(4); ctx.stroke()
        rrect(ctx, 260, 560, 560, 690, 10); fs(ctx, '#9e9e9e', lw=6)
        for yy in range(580, 1240, 60):
            for xx in range(270 + (yy // 60 % 2) * 40, 810, 80): rrect(ctx, xx, yy, 74, 54, 6); src(ctx, '#8a8a8a'); ctx.fill()
        rrect(ctx, 380, 880, 320, 370, 30); src(ctx, '#2b1a10'); ctx.fill()
        for k in range(5):
            fx = 420 + k * 60; fl = 120 + 50 * math.sin(t * 7 + k * 1.7)
            ctx.move_to(fx - 30, 1240); ctx.curve_to(fx - 30, 1180, fx, 1240 - fl, fx, 1240 - fl); ctx.curve_to(fx, 1240 - fl, fx + 30, 1180, fx + 30, 1240); ctx.close_path(); src(ctx, ['#ff7043', '#ffca28'][k % 2]); ctx.fill()
        glow(ctx, 540, 1150, 520, (1, 0.6, 0.2), 0.35)
        rrect(ctx, 220, 520, 640, 50, 8); fs(ctx, '#5d3a1f', lw=5)
        ctx.arc(540, 330, 120, 0, 6.3); src(ctx, '#2e7d32'); ctx.set_line_width(46); ctx.stroke()
        for k in range(8): ctx.arc(540 + 120 * math.cos(k * 0.785), 330 + 120 * math.sin(k * 0.785), 14, 0, 6.3); src(ctx, '#e53935'); ctx.fill()
        window(ctx, -360, 280, 320, 380, '#203a63', '#6f8fc4', frame='#5d3a1f', night=True, t=t)
        window(ctx, 1120, 280, 320, 380, '#203a63', '#6f8fc4', frame='#5d3a1f', night=True, t=t)
        for k, (x, c) in enumerate(((-200, '#e91e63'), (-60, '#03a9f4'), (1180, '#ffc107'), (1320, '#8bc34a'))):
            rrect(ctx, x - 70, 1110, 140, 140, 20); fs(ctx, '#a1784f', lw=5); ctx.arc(x, 1105, 48, 0, 6.3); fs(ctx, c, lw=4)
        floor_boards(ctx, '#7a4a2a', '#4a2c18')
        ellipse(ctx, 540, 1520, 620, 130); src(ctx, '#c62828', 0.55); ctx.fill()
    elif name == 'winter_market':   # outdoor holiday market at dusk: wooden stalls with striped awnings, lanterns, tree
        vgrad(ctx, Y0, FLOOR_Y, '#2a1f4f', '#b0607a')
        ctx.move_to(540, 140); ctx.line_to(760, 760); ctx.line_to(320, 760); ctx.close_path(); src(ctx, '#1b5e20'); ctx.fill()
        ctx.move_to(540, 340); ctx.line_to(820, 1000); ctx.line_to(260, 1000); ctx.close_path(); src(ctx, '#2e7d32'); ctx.fill()
        ctx.rectangle(510, 1000, 60, 120); src(ctx, '#5d4037'); ctx.fill()
        for i in range(18):
            ox = 540 + rng.uniform(-220, 220); oy = rng.uniform(420, 980)
            if abs(ox - 540) < (oy - 140) * 0.42: ctx.arc(ox, oy, 14, 0, 6.3); src(ctx, rng.choice(['#ffd740', '#ff5252', '#40c4ff']), 0.6 + 0.4 * math.sin(t * 2 + i)); ctx.fill()
        for x0, c in ((-470, '#c62828'), (860, '#1565c0')):
            rrect(ctx, x0, 620, 600, 630, 6); fs(ctx, '#8d6e63', lw=6)
            for k in range(6):
                ctx.move_to(x0 + k * 100, 520); ctx.line_to(x0 + k * 100 + 100, 520); ctx.line_to(x0 + k * 100 + 100, 640); ctx.curve_to(x0 + k * 100 + 80, 680, x0 + k * 100 + 20, 680, x0 + k * 100, 640); ctx.close_path()
                src(ctx, c if k % 2 else '#ffffff'); ctx.fill()
            rrect(ctx, x0 + 30, 900, 540, 50, 8); fs(ctx, '#6d4c41', lw=4)
            for k in range(6): rrect(ctx, x0 + 50 + k * 88, 820, 70, 80, 14); fs(ctx, rng.choice(['#e91e63', '#ff9800', '#4caf50', '#9c27b0', '#00bcd4']), lw=3)
        for i in range(8):
            lx = -400 + i * 280; ctx.arc(lx, 470, 22, 0, 6.3); src(ctx, '#ffe082'); ctx.fill(); glow(ctx, lx, 470, 140, (1, 0.85, 0.5), 0.3)
        vgrad(ctx, FLOOR_Y, Y1, '#cfd8e3', '#8e9bb0')
        for y in range(FLOOR_Y, Y1, 90):
            for x in range(-500 + (y // 90 % 2) * 60, 1600, 120): rrect(ctx, x, y, 112, 82, 10); ctx.set_source_rgba(0, 0, 0, 0.07); ctx.fill()
        for i in range(60):
            sx = rng.uniform(X0, X1); sy = (rng.uniform(Y0, FLOOR_Y) + t * 70) % (FLOOR_Y - Y0) + Y0
            ctx.arc(sx, sy, rng.uniform(3, 6), 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
    elif name == 'barn':
        here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(here))
        import render as R
        R.draw_bg(ctx, t, 0.0)
    else:
        vgrad(ctx, Y0, FLOOR_Y, '#dfe6e9', '#b2bec3'); floor_boards(ctx, '#95a5a6', '#636e72')

def draw_front(ctx, name, t, desk=False):
    if desk:
        col = {'studio': '#1b1b2f', 'office': '#8d6e63', 'kitchen': '#ecf0f1', 'classroom': '#d6a35c'}.get(name, '#5d4037')
        rrect(ctx, -500, 1420, 2080, 80, 20); fs(ctx, shade(col, 1.3), lw=8)
        ctx.rectangle(-500, 1490, 2080, 900); src(ctx, col); ctx.fill()
        if name == 'studio':
            for x in (200, 540, 880):
                ctx.move_to(x, 1420); ctx.line_to(x, 1300); src(ctx, '#2d3436'); ctx.set_line_width(14); ctx.stroke()
                rrect(ctx, x - 32, 1210, 64, 110, 30); fs(ctx, '#636e72', lw=6)
            ctx.rectangle(-500, 1600, 2080, 14); src(ctx, '#ff4fa3', 0.8); ctx.fill()
