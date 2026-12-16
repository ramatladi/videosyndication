"""Cinema-style sets (Sello, 10 Dec 2026): indoor and outdoor places with life in them — moving cars, trains, planes,
the ocean, snow, crowds of passers-by, kids playing. World is the same as scenes.py: x -500..1580, floor/horizon line at
FLOOR_Y = 1250, cast feet at about 1700. Key action sits between y 600 and 1250 so it shows in both 16:9 and 9:16.
draw_world(ctx, name, t) draws the set; draw_world_front(ctx, name, t) draws foreground layers (snow, foliage).
GRADE[name] gives each set its own colour grade and light (used by video.py)."""
import math, random, cairo
from hero import hexc, src, ellipse, shade, tint, lerp, clamp

FLOOR_Y = 1250
X0, X1, Y0, Y1 = -500, 1580, -300, 2350
WORLDS = ['beach', 'airport', 'train_station', 'snowy_street', 'cozy_home', 'city_street', 'park', 'kitchen_home', 'plane_cabin']
GRADE = {  # (tint rgb multipliers, sun position in frame 0-1 or None, mood)
    'beach': ((1.04, 1.0, 0.95), (0.82, 0.2)), 'airport': ((1.06, 0.98, 0.92), (0.75, 0.25)),
    'train_station': ((0.95, 0.98, 1.08), None), 'snowy_street': ((0.9, 0.97, 1.12), None),
    'cozy_home': ((1.08, 1.0, 0.9), None), 'city_street': ((1.02, 1.0, 0.98), (0.85, 0.15)),
    'park': ((1.03, 1.02, 0.95), (0.15, 0.15)), 'kitchen_home': ((1.05, 1.0, 0.94), (0.3, 0.2)),
    'plane_cabin': ((1.0, 1.0, 1.02), None),
}

def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2); ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def vgrad(ctx, y0, y1, stops, x0=X0, x1=X1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, c in enumerate(stops): g.add_color_stop_rgba(k / max(1, len(stops) - 1), *hexc(c))
    ctx.set_source(g); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()

def glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb, a); g.add_color_stop_rgba(1, *rgb, 0)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.arc(x, y, r, 0, 6.3); ctx.fill(); ctx.restore()

def fillc(ctx, c, a=1.0): src(ctx, c, a); ctx.fill()

def cloud(ctx, x, y, s, c='#ffffff', a=0.95):
    for dx, dy, r in ((0, 0, 60), (55, -25, 70), (120, 0, 55), (60, 15, 60), (-45, 12, 40), (165, 18, 35)):
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 6.3); ctx.new_sub_path()
    src(ctx, c, a); ctx.fill()
    for dx, dy, r in ((0, 18, 50), (70, 26, 55), (130, 20, 40)):
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 6.3); ctx.new_sub_path()
    src(ctx, '#c9d6e8', 0.35 * a); ctx.fill()

def person_far(ctx, x, y, s, c, t, walk=1.0, case=None, seed=0):
    """small background passer-by (soft silhouette in colour)."""
    ph = t * 7 + seed
    for k in (-1, 1):
        ctx.move_to(x + k * 8 * s, y - 90 * s); ctx.line_to(x + k * 8 * s + math.sin(ph + (0 if k > 0 else math.pi)) * 18 * s * walk, y)
        src(ctx, shade(c, 0.5)); ctx.set_line_width(14 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    rrect(ctx, x - 26 * s, y - 210 * s, 52 * s, 130 * s, 20 * s); fillc(ctx, c)
    ctx.arc(x, y - 238 * s, 26 * s, 0, 6.3); fillc(ctx, shade(c, 0.45))
    if case:
        rrect(ctx, x + 30 * s, y - 70 * s, 46 * s, 66 * s, 8 * s); fillc(ctx, case)
        ctx.move_to(x + 40 * s, y - 70 * s); ctx.line_to(x + 30 * s, y - 120 * s); src(ctx, '#555555'); ctx.set_line_width(5 * s); ctx.stroke()

def car(ctx, x, y, s, c, d=1, lights=False, t=0.0):
    """side-view car; d = +1 faces right."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * d, s)
    ctx.new_path(); ctx.move_to(-210, -40); ctx.curve_to(-215, -95, -190, -110, -140, -112); ctx.line_to(-90, -112)
    ctx.curve_to(-60, -175, -30, -180, 40, -180); ctx.curve_to(90, -178, 110, -150, 135, -115)
    ctx.curve_to(195, -110, 220, -90, 220, -45); ctx.line_to(220, -25); ctx.line_to(-210, -25); ctx.close_path()
    src(ctx, c); ctx.fill_preserve(); src(ctx, shade(c, 0.55)); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(-205, -70); ctx.line_to(215, -70); src(ctx, tint(c, 0.35), 0.7); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.move_to(-75, -112); ctx.curve_to(-50, -165, -25, -168, 30, -168); ctx.line_to(30, -112); ctx.close_path(); fillc(ctx, '#9cc3dd')
    ctx.new_path(); ctx.move_to(45, -168); ctx.curve_to(85, -166, 100, -145, 118, -112); ctx.line_to(45, -112); ctx.close_path(); fillc(ctx, '#9cc3dd')
    ctx.move_to(-60, -150); ctx.line_to(-30, -120); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(6); ctx.stroke()
    for wx in (-130, 140):
        ctx.arc(wx, -25, 42, 0, 6.3); fillc(ctx, '#1d1d22'); ctx.arc(wx, -25, 20, 0, 6.3); fillc(ctx, '#b8bcc4')
        a = t * 12
        for k in range(5): ctx.move_to(wx, -25); ctx.line_to(wx + 18 * math.cos(a + k * 1.26), -25 + 18 * math.sin(a + k * 1.26)); src(ctx, '#80848c'); ctx.set_line_width(3); ctx.stroke()
    ellipse(ctx, 212, -70, 10, 14); fillc(ctx, '#fff3c4'); ellipse(ctx, -205, -70, 8, 12); fillc(ctx, '#d9363e')
    ctx.restore()
    if lights:
        g = cairo.LinearGradient(x + d * 210 * s, 0, x + d * 650 * s, 0)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.45); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        ctx.move_to(x + d * 212 * s, y - 75 * s); ctx.line_to(x + d * 650 * s, y - 140 * s); ctx.line_to(x + d * 650 * s, y + 20 * s); ctx.close_path()
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.fill(); ctx.restore()
        glow(ctx, x - d * 205 * s, y - 70 * s, 50 * s, (1, 0.2, 0.2), 0.5)

def parked_car(ctx, x, c, sign=None):
    """the family car standing at the near kerb of city_street, with an optional street sign next to it
    (c None = the space is empty, only the sign and the painted bay lines are drawn)."""
    for bx in (x - 225, x + 225):
        ctx.move_to(bx, 1208); ctx.line_to(bx - 14, 1250); src(ctx, '#f4f4f4', 0.9); ctx.set_line_width(7); ctx.stroke()
    if c: car(ctx, x, 1262, 0.95, c, 1, t=0.0)
    if sign:
        sx = x + 262
        ctx.rectangle(sx - 5, 830, 10, 440); fillc(ctx, '#8b9199')
        h = 34 + 30 * len(sign); rrect(ctx, sx - 66, 830, 132, h, 10); fillc(ctx, '#c0392b')
        rrect(ctx, sx - 60, 836, 120, h - 12, 7); fillc(ctx, '#fdfdfd')
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(19)
        for k, w in enumerate(sign):
            e = ctx.text_extents(w); ctx.move_to(sx - e.x_advance / 2, 870 + 30 * k); src(ctx, '#c0392b'); ctx.show_text(w); ctx.new_path()

def plane(ctx, x, y, s, ang=0.0, livery='#2f6db3', gear=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-330, -30); ctx.line_to(-400, -150); ctx.line_to(-350, -150); ctx.line_to(-260, -40); ctx.close_path(); fillc(ctx, livery)
    ctx.new_path(); ctx.move_to(-380, -20); ctx.curve_to(-380, -50, -340, -55, -300, -55); ctx.line_to(280, -55)
    ctx.curve_to(360, -55, 400, -30, 410, 0); ctx.curve_to(400, 25, 360, 35, 280, 35); ctx.line_to(-300, 35); ctx.curve_to(-350, 30, -380, 10, -380, -20); ctx.close_path()
    src(ctx, '#f4f6f9'); ctx.fill_preserve(); src(ctx, '#9aa4b1'); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(-300, 8, 600, 12); fillc(ctx, livery)
    for k in range(18): ellipse(ctx, -250 + k * 28, -22, 7, 9); fillc(ctx, '#33475b')
    ctx.new_path(); ctx.move_to(350, -40); ctx.curve_to(375, -40, 395, -25, 400, -10); ctx.line_to(355, -10); ctx.close_path(); fillc(ctx, '#33475b')
    ctx.new_path(); ctx.move_to(-60, 10); ctx.line_to(-200, 110); ctx.line_to(-150, 115); ctx.line_to(60, 20); ctx.close_path(); fillc(ctx, '#d5dbe3')
    rrect(ctx, -110, 40, 110, 40, 18); fillc(ctx, '#c3cad3')
    ctx.new_path(); ctx.move_to(-340, -10); ctx.line_to(-410, 30); ctx.line_to(-380, 32); ctx.line_to(-310, 0); ctx.close_path(); fillc(ctx, '#d5dbe3')
    if gear:
        for gx in (-90, 300):
            ctx.move_to(gx, 35); ctx.line_to(gx, 70); src(ctx, '#555'); ctx.set_line_width(8); ctx.stroke(); ctx.arc(gx, 78, 14, 0, 6.3); fillc(ctx, '#222')
    ctx.restore()

def train(ctx, x, y, cars=4, c='#d8dde3', stripe='#c0392b', t=0.0, people=True):
    """side-view commuter train, nose at x (moving left), body from y-300 to y."""
    L = 620
    for k in range(cars):
        x0 = x + k * (L + 18)
        ctx.new_path()
        if k == 0:
            ctx.move_to(x0 + L, y - 300); ctx.line_to(x0 + 120, y - 300); ctx.curve_to(x0 + 30, y - 290, x0 - 10, y - 200, x0, y - 40); ctx.line_to(x0 + L, y - 40); ctx.close_path()
        else:
            rrect(ctx, x0, y - 300, L, 260, 18)
        g = cairo.LinearGradient(0, y - 300, 0, y - 40); g.add_color_stop_rgba(0, *hexc(tint(c, 0.4))); g.add_color_stop_rgba(0.5, *hexc(c)); g.add_color_stop_rgba(1, *hexc(shade(c, 0.75)))
        ctx.set_source(g); ctx.fill_preserve(); src(ctx, shade(c, 0.5)); ctx.set_line_width(4); ctx.stroke()
        ctx.rectangle(x0 + (40 if k == 0 else 0), y - 110, L - (40 if k == 0 else 0), 26); fillc(ctx, stripe)
        for w in range(5):
            wx = x0 + 150 + w * 92
            if k > 0: wx -= 100
            rrect(ctx, wx, y - 250, 70, 90, 10); fillc(ctx, '#ffe9b0' if people else '#2c3e50')
            if people and (w * 7 + k * 3) % 4 != 0:
                ctx.arc(wx + 35, y - 200, 16, 0, 6.3); fillc(ctx, ['#6b4a3a', '#2d2d2d', '#a0522d', '#d9a066'][(w + k) % 4])
                rrect(ctx, wx + 15, y - 185, 40, 30, 10); fillc(ctx, ['#3e6aa8', '#8e44ad', '#2e8b57', '#c0392b'][(w + k * 2) % 4])
        rrect(ctx, x0 + L - 130 if k == 0 else x0 + L - 110, y - 260, 70, 210, 6); fillc(ctx, shade(c, 0.85))
        for wx in (x0 + 90, x0 + L - 90): ctx.arc(wx, y - 30, 26, 0, 6.3); fillc(ctx, '#2b2b2b')
    if True:
        ellipse(ctx, x + 22, y - 90, 14, 10); fillc(ctx, '#fff7d6'); glow(ctx, x + 10, y - 90, 140, (1, 0.95, 0.7), 0.45)
        rrect(ctx, x + 60, y - 270, 60, 40, 6); fillc(ctx, '#2c3e50')

def gull(ctx, x, y, s, t, seed=0):
    f = math.sin(t * 6 + seed) * 18 * s
    ctx.move_to(x - 30 * s, y - f); ctx.curve_to(x - 15 * s, y - 14 * s - f * 0.5, x - 5 * s, y - 8 * s, x, y)
    ctx.curve_to(x + 5 * s, y - 8 * s, x + 15 * s, y - 14 * s - f * 0.5, x + 30 * s, y - f)
    src(ctx, '#3a4250'); ctx.set_line_width(4 * s); ctx.stroke()

def palm(ctx, x, y, s, t):
    ctx.new_path(); ctx.move_to(x - 18 * s, y); ctx.curve_to(x - 10 * s, y - 300 * s, x + 40 * s, y - 520 * s, x + 90 * s, y - 640 * s)
    ctx.line_to(x + 110 * s, y - 630 * s); ctx.curve_to(x + 60 * s, y - 510 * s, x + 18 * s, y - 300 * s, x + 18 * s, y); ctx.close_path(); fillc(ctx, '#8a6240')
    for k in range(12): ctx.move_to(x - 15 * s + k * 0.5, y - k * 50 * s); ctx.line_to(x + 20 * s + k * 7 * s, y - k * 52 * s); src(ctx, '#6e4b30'); ctx.set_line_width(3); ctx.stroke()
    tx, ty = x + 100 * s, y - 640 * s; sw = math.sin(t * 1.2) * 0.06
    for k in range(7):
        a = -math.pi + k * math.pi / 6 + sw
        ctx.save(); ctx.translate(tx, ty); ctx.rotate(a)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(120 * s, -60 * s, 240 * s, -20 * s, 300 * s, 70 * s); ctx.curve_to(220 * s, 10 * s, 120 * s, 0, 0, 0)
        fillc(ctx, '#2f8f4e' if k % 2 else '#3fa35e'); ctx.restore()
    for k in range(3): ctx.arc(tx - 15 + k * 18, ty + 18, 16 * s, 0, 6.3); fillc(ctx, '#6b4a2b')

def snowflakes(ctx, t, n=160, seed=3, near=False):
    rng = random.Random(seed)
    for i in range(n):
        x0 = rng.uniform(X0, X1); sp = rng.uniform(40, 110) * (1.8 if near else 1); r = rng.uniform(2, 5) * (2.2 if near else 1)
        y = (rng.uniform(Y0, Y1) + t * sp) % (Y1 - Y0) + Y0
        x = x0 + 30 * math.sin(t * 0.8 + i)
        ctx.arc(x, y, r, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.85 if not near else 0.55); ctx.fill()

def xmas_lights(ctx, x0, x1, y, sag, t, n=None, seed=0):
    n = n or int((x1 - x0) / 40)
    ctx.move_to(x0, y)
    ctx.curve_to(lerp(x0, x1, 0.3), y + sag, lerp(x0, x1, 0.7), y + sag, x1, y); src(ctx, '#203020'); ctx.set_line_width(3); ctx.stroke()
    cols = [(1, 0.3, 0.3), (0.3, 0.9, 0.4), (1, 0.85, 0.3), (0.4, 0.6, 1)]
    for i in range(n + 1):
        u = i / n; bx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * lerp(x0, x1, 0.3) + 3 * (1 - u) * u ** 2 * lerp(x0, x1, 0.7) + u ** 3 * x1
        by = y + 3 * (1 - u) ** 2 * u * sag + 3 * (1 - u) * u ** 2 * sag
        c = cols[(i + seed) % 4]; on = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7 + seed)
        ellipse(ctx, bx, by + 10, 7, 10); ctx.set_source_rgba(*c, 1); ctx.fill()
        glow(ctx, bx, by + 10, 34, c, 0.35 * on)

def tree(ctx, x, y, s, c='#3f8f4a', snow=False):
    ctx.rectangle(x - 18 * s, y - 160 * s, 36 * s, 160 * s); fillc(ctx, '#7a5230')
    for dx, dy, r in ((0, -330, 150), (-110, -240, 110), (110, -240, 110), (0, -470, 110), (-60, -170, 90), (70, -170, 90)):
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 6.3); ctx.new_sub_path()
    fillc(ctx, c)
    for dx, dy, r in ((-40, -380, 70), (-120, -270, 60), (40, -520, 50)):
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 6.3); ctx.new_sub_path()
    fillc(ctx, tint(c, 0.2), 0.7)
    if snow:
        for dx, dy, r in ((0, -560, 70), (-110, -330, 60), (110, -330, 60)): ellipse(ctx, x + dx * s, y + dy * s, r * s, r * 0.35 * s); fillc(ctx, '#f4f8ff')

def pine(ctx, x, y, s, c='#2f6b44', snow=True):
    ctx.rectangle(x - 14 * s, y - 60 * s, 28 * s, 60 * s); fillc(ctx, '#5a3b25')
    for k in range(4):
        w = (190 - k * 38) * s; yy = y - 60 * s - k * 95 * s
        ctx.move_to(x - w, yy); ctx.line_to(x, yy - 170 * s); ctx.line_to(x + w, yy); ctx.close_path(); fillc(ctx, shade(c, 1 - k * 0.04))
        if snow: ctx.move_to(x - w * 0.6, yy - 50 * s); ctx.line_to(x, yy - 170 * s); ctx.line_to(x + w * 0.5, yy - 60 * s); ctx.close_path(); fillc(ctx, '#eef4ff', 0.85)

def house(ctx, x, y, w, h, wall, roof, t, lights=True, snow=True, door='#7a2e2e', lit=True):
    ctx.rectangle(x, y - h, w, h); fillc(ctx, wall)
    ctx.move_to(x - 40, y - h); ctx.line_to(x + w / 2, y - h - w * 0.42); ctx.line_to(x + w + 40, y - h); ctx.close_path(); fillc(ctx, roof)
    if snow: ctx.move_to(x - 44, y - h); ctx.line_to(x + w / 2, y - h - w * 0.42 - 8); ctx.line_to(x + w + 44, y - h); ctx.line_to(x + w + 20, y - h + 16); ctx.line_to(x + w / 2, y - h - w * 0.42 + 18); ctx.line_to(x - 20, y - h + 16); ctx.close_path(); fillc(ctx, '#f2f6ff')
    for wx in (x + w * 0.15, x + w * 0.62):
        rrect(ctx, wx, y - h * 0.72, w * 0.23, h * 0.32, 6); fillc(ctx, '#ffd98a' if lit else '#33415c')
        if lit: glow(ctx, wx + w * 0.11, y - h * 0.56, w * 0.35, (1, 0.8, 0.45), 0.35)
        ctx.move_to(wx + w * 0.115, y - h * 0.72); ctx.line_to(wx + w * 0.115, y - h * 0.4); ctx.move_to(wx, y - h * 0.56); ctx.line_to(wx + w * 0.23, y - h * 0.56); src(ctx, shade(wall, 0.6)); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, x + w * 0.42, y - h * 0.45, w * 0.16, h * 0.45, 6); fillc(ctx, door)
    ctx.arc(x + w * 0.5, y - h * 0.32, w * 0.05, 0, 6.3); src(ctx, '#2e6b3a'); ctx.set_line_width(7); ctx.stroke()
    if lights: xmas_lights(ctx, x - 30, x + w + 30, y - h + 6, 30, t, seed=int(x) % 4)

# ===================================================================================================== sets
def draw_world(ctx, name, t):
    rng = random.Random(name)
    if name == 'beach':
        vgrad(ctx, Y0, 960, ['#3f8fd8', '#7cc0f0', '#d7effc', '#fdeacc'])
        glow(ctx, 1300, 640, 520, (1, 0.92, 0.65), 0.55); ctx.arc(1300, 640, 70, 0, 6.3); fillc(ctx, '#fff6d8')
        for i in range(4): cloud(ctx, ((i * 640 + t * 14) % 2600) - 700, 380 + (i % 2) * 140 + i * 30, 0.9 + 0.2 * (i % 2))
        ctx.move_to(X0, 960); ctx.curve_to(-200, 900, 0, 910, 160, 945); ctx.line_to(160, 960); ctx.close_path(); fillc(ctx, '#7fa0b8')
        vgrad(ctx, 955, 1200, ['#2f86c3', '#3da4d6', '#62c6e3'])
        for i in range(70):   # sun glints
            gx = 1300 + rng.uniform(-260, 260) * (1 + (rng.random())); gy = rng.uniform(965, 1150)
            a = 0.5 + 0.5 * math.sin(t * 4 + i * 2.3)
            ctx.rectangle(gx, gy, rng.uniform(10, 40), 3); ctx.set_source_rgba(1, 0.97, 0.85, 0.7 * a); ctx.fill()
        bx = 200 + ((t * 12) % 1400)    # sailboat drifting
        ctx.move_to(bx - 60, 975); ctx.line_to(bx + 60, 975); ctx.line_to(bx + 40, 995); ctx.line_to(bx - 40, 995); ctx.close_path(); fillc(ctx, '#7a4b2a')
        ctx.move_to(bx, 975); ctx.line_to(bx, 860); ctx.line_to(bx + 55, 965); ctx.close_path(); fillc(ctx, '#ffffff')
        ctx.move_to(bx - 4, 970); ctx.line_to(bx - 4, 880); ctx.line_to(bx - 45, 965); ctx.close_path(); fillc(ctx, '#e74c3c')
        for k in range(4): gull(ctx, 200 + k * 160 + 60 * math.sin(t * 0.5 + k), 600 + k * 30 + 20 * math.sin(t * 0.7 + k), 1.2, t, k)
        # waves rolling to the shore
        for k in range(5):
            ph = (t * 0.35 + k / 5) % 1.0; yy = 1090 + ph * 150
            ctx.move_to(X0, yy)
            for x in range(X0, X1 + 60, 60): ctx.line_to(x, yy + 8 * math.sin(x * 0.012 + t * 1.5 + k))
            ctx.set_source_rgba(1, 1, 1, 0.75 * math.sin(math.pi * ph)); ctx.set_line_width(6); ctx.stroke()
        wet = 1215 + 25 * math.sin(t * 2.2)
        vgrad(ctx, 1180, Y1, ['#d6c19b', '#efd8a8', '#f2dcae', '#e5c995'])
        ctx.move_to(X0, wet)
        for x in range(X0, X1 + 40, 40): ctx.line_to(x, wet + 10 * math.sin(x * 0.01 + t))
        ctx.line_to(X1, 1180); ctx.line_to(X0, 1180); ctx.close_path(); ctx.set_source_rgba(0.85, 0.95, 1, 0.85); ctx.fill()
        for i in range(260): ctx.arc(rng.uniform(X0, X1), rng.uniform(1260, Y1), rng.uniform(1.5, 3.5), 0, 6.3); ctx.set_source_rgba(0.6, 0.45, 0.25, 0.25); ctx.fill()
        # a kid flying a kite far down the beach
        kx, ky = 1330 + 30 * math.sin(t * 0.9), 700 + 40 * math.sin(t * 1.3)
        ctx.move_to(1240, 1180); ctx.curve_to(1260, 1000, 1300, 850, kx, ky + 50); src(ctx, '#ffffff', 0.7); ctx.set_line_width(2); ctx.stroke()
        ctx.move_to(kx, ky - 50); ctx.line_to(kx + 35, ky); ctx.line_to(kx, ky + 50); ctx.line_to(kx - 35, ky); ctx.close_path(); fillc(ctx, '#e74c3c')
        ctx.move_to(kx, ky - 50); ctx.line_to(kx, ky + 50); src(ctx, '#f1c40f'); ctx.set_line_width(4); ctx.stroke()
        ctx.move_to(kx, ky + 50)
        for k in range(6): ctx.line_to(kx - 10 * math.sin(t * 4 + k), ky + 70 + k * 18)
        src(ctx, '#f1c40f'); ctx.set_line_width(3); ctx.stroke()
        person_far(ctx, 1240, 1200, 0.55, '#f39c12', t, walk=0.3, seed=2)
        palm(ctx, -330, 1330, 1.1, t); palm(ctx, -150, 1300, 0.8, t + 1)
        ctx.save(); ctx.translate(1380, 1330)   # umbrella + towel
        ctx.move_to(0, 0); ctx.line_to(-40, -330); src(ctx, '#ddd'); ctx.set_line_width(8); ctx.stroke()
        for k in range(6):
            ctx.move_to(-40, -330); ctx.arc(-40, -330, 220, math.pi + k * math.pi / 6, math.pi + (k + 1) * math.pi / 6); ctx.close_path(); fillc(ctx, ['#e74c3c', '#ffffff'][k % 2])
        ctx.restore()
        ctx.save(); ctx.translate(1200, 1420); ctx.scale(1, 0.35); rrect(ctx, -180, -80, 360, 160, 20); ctx.restore(); fillc(ctx, '#3fa9c9')
        # beach ball the kid and grandpa kick around (playing)
        u = (t * 0.45) % 2.0; f = u if u < 1 else 2 - u
        bx2 = lerp(250, 830, f); by2 = 1560 - 260 * math.sin(math.pi * (u % 1.0))
        ellipse(ctx, bx2, 1585, 40, 9); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.fill()
        ctx.save(); ctx.translate(bx2, by2); ctx.rotate(t * 4)
        for k in range(6):
            ctx.move_to(0, 0); ctx.arc(0, 0, 42, k * math.pi / 3, (k + 1) * math.pi / 3); ctx.close_path(); fillc(ctx, ['#e74c3c', '#ffffff', '#3498db', '#ffffff', '#f1c40f', '#ffffff'][k])
        ctx.restore()
    elif name == 'airport':
        vgrad(ctx, Y0, 520, ['#e9e5df', '#dcd6cc'])
        vgrad(ctx, 520, 1230, ['#f2a65a', '#f6c78a', '#fbe2b8', '#cfd9e6'], -480, 1560)   # sunset outside the glass
        glow(ctx, 1150, 900, 600, (1, 0.75, 0.4), 0.5); ctx.arc(1150, 930, 80, 0, 6.3); fillc(ctx, '#fff0cc')
        for i in range(3): cloud(ctx, ((i * 800 + t * 8) % 2600) - 700, 650 + i * 40, 0.7, '#fff2e0', 0.8)
        ctx.rectangle(-480, 1080, 2040, 150); fillc(ctx, '#7d8796')
        ctx.rectangle(-480, 1130, 2040, 40); fillc(ctx, '#596270')
        for x in range(-480, 1560, 120): ctx.rectangle(x, 1148, 60, 5); fillc(ctx, '#f4f4f4')
        for x in range(-480, 1560, 80): glow(ctx, x, 1175, 20, (0.4, 0.7, 1), 0.6)
        ctx.rectangle(-480, 1060, 2040, 22); fillc(ctx, '#9aa5b4')
        # a parked plane at the gate and one taking off
        plane(ctx, 260, 1035, 0.95, 0, '#c0392b')
        ctx.rectangle(620, 960, 260, 60); fillc(ctx, '#b8bec8')   # jet bridge
        cyc = 16.0; u = (t % cyc) / cyc
        if u < 0.55: px, py, a = lerp(-700, 900, (u / 0.55) ** 2), 1110, 0.0
        else:
            v = (u - 0.55) / 0.45; px, py, a = 900 + v * 1100, 1110 - v * v * 700, -0.25 * min(1, v * 3)
        plane(ctx, px, py, 0.6, a, '#2f6db3', gear=u < 0.75)
        # window mullions
        for x in range(-480, 1600, 260): ctx.rectangle(x - 8, 520, 16, 710); fillc(ctx, '#4b5563')
        ctx.rectangle(-480, 860, 2040, 12); fillc(ctx, '#4b5563')
        ctx.rectangle(X0, 500, X1 - X0, 30); fillc(ctx, '#5b6472'); ctx.rectangle(X0, 1220, X1 - X0, 30); fillc(ctx, '#5b6472')
        ctx.save(); ctx.rectangle(-480, 520, 2040, 710); ctx.clip()
        ctx.move_to(-300, 520); ctx.line_to(100, 520); ctx.line_to(-200, 1230); ctx.line_to(-600, 1230); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill()
        ctx.restore()
        # departures board
        rrect(ctx, -440, 560, 420, 260, 10); fillc(ctx, '#1d232b')
        ctx.select_font_face('DejaVu Sans Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30)
        ctx.move_to(-415, 600); src(ctx, '#f5c542'); ctx.show_text('DEPARTURES')
        rows = [('MIAMI', '4:15', 'BOARDING'), ('DENVER', '4:40', 'ON TIME'), ('BOSTON', '5:05', 'ON TIME'), ('SEATTLE', '5:30', 'DELAYED')]
        ctx.set_font_size(24)
        for i, (c_, tm, stt) in enumerate(rows):
            y = 645 + i * 42; ctx.move_to(-415, y); src(ctx, '#e8edf2'); ctx.show_text(f'{c_:<8} {tm}')
            ctx.move_to(-170, y); src(ctx, '#2ecc71' if stt != 'DELAYED' else '#e74c3c'); ctx.show_text(stt if (stt != 'BOARDING' or int(t * 2) % 2) else '')
        # floor: glossy
        vgrad(ctx, FLOOR_Y, Y1, ['#cfc7bb', '#b9b0a3', '#a39a8c'])
        for x in range(-2600, 3700, 220):
            x1 = 540 + (x - 540) * 0.1; ctx.move_to(x1, FLOOR_Y); ctx.line_to(x, Y1); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.set_line_width(2); ctx.stroke()
        for y in (1330, 1460, 1650, 1950): ctx.move_to(X0, y); ctx.line_to(X1, y); ctx.set_source_rgba(1, 1, 1, 0.15); ctx.stroke()
        ctx.save(); ctx.rectangle(X0, FLOOR_Y, X1 - X0, 300); ctx.clip(); ctx.translate(0, 2 * FLOOR_Y); ctx.scale(1, -1)
        vgrad(ctx, 950, 1230, ['#f2a65a', '#fbe2b8']); ctx.restore()
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, 300); ctx.set_source_rgba(0.8, 0.77, 0.72, 0.8); ctx.fill()
        # travellers crossing behind the cast
        for k in range(6):
            sp = 70 + k * 13; d = 1 if k % 2 else -1
            x = ((t * sp * d + k * 520) % 2300) - 600
            person_far(ctx, x, 1300 + (k % 3) * 18, 0.62, ['#2c3e50', '#8e44ad', '#c0392b', '#16a085', '#d35400', '#34495e'][k], t, case=['#e67e22', '#34495e', '#1abc9c', None, '#9b59b6', '#c0392b'][k], seed=k)
        for x in (-420, 1200):   # rows of gate seats
            for k in range(4):
                rrect(ctx, x + k * 90, 1290, 80, 70, 12); fillc(ctx, '#2f4f6f'); rrect(ctx, x + k * 90, 1230, 80, 70, 14); fillc(ctx, '#3b6a94')
            ctx.rectangle(x, 1360, 360, 10); fillc(ctx, '#8a939e')
    elif name == 'train_station':
        vgrad(ctx, Y0, 900, ['#1b2a4a', '#3a4f7a', '#8aa0c4'])
        x = -500
        while x < 1580:   # city behind the tracks
            w = rng.uniform(180, 300); h = rng.uniform(200, 520)
            ctx.rectangle(x, 900 - h, w - 12, h + 50); fillc(ctx, rng.choice(['#2a3756', '#33416a', '#25304d']))
            for yy in range(int(900 - h + 25), 900, 50):
                for xx in range(int(x + 18), int(x + w - 40), 44):
                    if rng.random() > 0.5: ctx.rectangle(xx, yy, 22, 28); ctx.set_source_rgba(1, 0.85, 0.5, 0.8); ctx.fill()
            x += w
        ctx.rectangle(X0, 900, X1 - X0, 360); fillc(ctx, '#3d4352')
        for y in (1180, 1225): ctx.rectangle(X0, y, X1 - X0, 10); fillc(ctx, '#a3a9b5')
        for x in range(-500, 1600, 60): ctx.rectangle(x, 1170, 30, 75); fillc(ctx, '#4b3a2e')
        cyc = 20.0; u = (t % cyc) / cyc   # the train pulls in from the right, waits, pulls out to the left
        if u < 0.35: nx = lerp(1700, 60, 1 - (1 - u / 0.35) ** 2)
        elif u < 0.65: nx = 60
        else: nx = lerp(60, -3200, ((u - 0.65) / 0.35) ** 2)
        train(ctx, nx, 1240, 5, '#dfe4ea', '#2f6db3', t)
        # canopy roof + columns
        ctx.rectangle(X0, 300, X1 - X0, 200); fillc(ctx, '#23293a')
        for x in range(-500, 1600, 380):
            ctx.rectangle(x + 170, 480, 34, 780); fillc(ctx, '#4b5568')
            ctx.arc(x + 186, 480, 190, math.pi, 2 * math.pi); src(ctx, '#4b5568'); ctx.set_line_width(16); ctx.stroke()
        for x in range(-400, 1600, 380):
            ctx.move_to(x, 500); ctx.line_to(x, 560); src(ctx, '#222'); ctx.set_line_width(4); ctx.stroke()
            ellipse(ctx, x, 575, 40, 18); fillc(ctx, '#ffe7a8'); glow(ctx, x, 600, 300, (1, 0.85, 0.55), 0.35)
        # station clock
        ctx.move_to(540, 500); ctx.line_to(540, 560); src(ctx, '#222'); ctx.set_line_width(8); ctx.stroke()
        ctx.arc(540, 640, 82, 0, 6.3); fillc(ctx, '#2b2b2b'); ctx.arc(540, 640, 70, 0, 6.3); fillc(ctx, '#f7f4ea')
        for k in range(12): a = k * math.pi / 6; ctx.move_to(540 + 58 * math.cos(a), 640 + 58 * math.sin(a)); ctx.line_to(540 + 66 * math.cos(a), 640 + 66 * math.sin(a)); src(ctx, '#222'); ctx.set_line_width(4); ctx.stroke()
        for L_, a, w in ((40, -math.pi / 2 + 0.9 + t * 0.002, 7), (58, -math.pi / 2 + t * 0.1, 4)):
            ctx.move_to(540, 640); ctx.line_to(540 + L_ * math.cos(a), 640 + L_ * math.sin(a)); src(ctx, '#222'); ctx.set_line_width(w); ctx.stroke()
        # platform
        vgrad(ctx, FLOOR_Y, Y1, ['#8d939e', '#6e7480', '#555b66'])
        ctx.rectangle(X0, FLOOR_Y, X1 - X0, 26); fillc(ctx, '#f1c40f')
        for x in range(X0, X1, 40): ctx.rectangle(x, FLOOR_Y + 4, 20, 18); fillc(ctx, '#2b2b2b', 0.4)
        for k in range(5):
            sp = 60 + k * 15; d = 1 if k % 2 else -1
            person_far(ctx, ((t * sp * d + k * 470) % 2300) - 600, 1320 + (k % 2) * 20, 0.6, ['#7f8c8d', '#c0392b', '#2c3e50', '#16a085', '#8e44ad'][k], t, case=['#34495e', None, '#e67e22', None, '#1abc9c'][k], seed=k)
        rrect(ctx, 1180, 1330, 300, 26, 8); fillc(ctx, '#6b4a2b'); rrect(ctx, 1180, 1270, 300, 24, 8); fillc(ctx, '#7a5532')
    elif name == 'snowy_street':
        vgrad(ctx, Y0, 1000, ['#0c1430', '#1e2d5a', '#40507e'])
        rng2 = random.Random(5)
        for i in range(70): ctx.arc(rng2.uniform(X0, X1), rng2.uniform(Y0, 700), rng2.uniform(1, 2.5), 0, 6.3); ctx.set_source_rgba(1, 1, 0.9, 0.5 + 0.4 * math.sin(t * 2 + i)); ctx.fill()
        ctx.arc(-250, 560, 60, 0, 6.3); fillc(ctx, '#f6f1da'); glow(ctx, -250, 560, 260, (0.8, 0.85, 1), 0.3)
        for k, x in enumerate((-480, -90, 330, 760, 1170)):
            house(ctx, x, 1060, 330, 300 + 40 * (k % 2), ['#8c5a4a', '#5f7a8c', '#a88f6a', '#7d5b7a', '#6a8a6d'][k], ['#3a2a2a', '#2c3440', '#4a3a2a', '#3a2a3a', '#2a3a2c'][k], t, lit=k != 3)
        for x in (-210, 210, 620, 1050, 1480): pine(ctx, x, 1080, 0.55)
        vgrad(ctx, 1060, 1100, ['#dfe8f7', '#cdd8ec'])
        ctx.rectangle(X0, 1100, X1 - X0, 150); fillc(ctx, '#3b4256')
        for x in range(-480, 1580, 160): ctx.rectangle(x, 1170, 80, 8); fillc(ctx, '#d9dde6', 0.6)
        cyc = 11.0; u = (t % cyc) / cyc
        car(ctx, lerp(-800, 1900, u), 1215, 0.75, '#c0392b', 1, lights=True, t=t)
        car(ctx, lerp(2000, -900, ((t + 5) % 14) / 14), 1150, 0.62, '#2f6db3', -1, lights=True, t=t)
        for lx in (-380, 1450):
            ctx.rectangle(lx - 8, 640, 16, 610); fillc(ctx, '#222a38'); ellipse(ctx, lx, 640, 40, 18); fillc(ctx, '#ffe7a8'); glow(ctx, lx, 680, 380, (1, 0.85, 0.55), 0.35)
        vgrad(ctx, FLOOR_Y, Y1, ['#e7eef9', '#d4e0f2', '#c3d2ea'])
        for i in range(30): ellipse(ctx, rng.uniform(X0, X1), rng.uniform(FLOOR_Y + 40, Y1), 14, 6); ctx.set_source_rgba(0.6, 0.7, 0.85, 0.35); ctx.fill()
        snowflakes(ctx, t, 140, 3)
    elif name == 'cozy_home':
        vgrad(ctx, Y0, FLOOR_Y, ['#6e3f36', '#8a5446', '#9c6352'])
        for x in range(-500, 1600, 70):
            ctx.rectangle(x, Y0, 34, FLOOR_Y - Y0); ctx.set_source_rgba(1, 0.9, 0.8, 0.05); ctx.fill()
        ctx.rectangle(X0, 1050, X1 - X0, 200); fillc(ctx, '#5a332b'); ctx.rectangle(X0, 1040, X1 - X0, 16); fillc(ctx, '#3e231d')
        # window with snow falling outside
        wx, wy, ww, wh = 330, 560, 420, 440
        ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
        vgrad(ctx, wy, wy + wh, ['#101a38', '#2a3b6b'], wx, wx + ww)
        for x in (wx + 60, wx + 300): pine(ctx, x, wy + wh, 0.5)
        house(ctx, wx + 140, wy + wh - 10, 160, 140, '#6a5a7a', '#2a2a3a', t, lit=True)
        snowflakes(ctx, t, 60, 9)
        ctx.restore()
        ctx.rectangle(wx - 20, wy - 20, ww + 40, wh + 40); src(ctx, '#f0e6d6'); ctx.set_line_width(24); ctx.stroke()
        ctx.rectangle(wx + ww / 2 - 8, wy, 16, wh); ctx.rectangle(wx, wy + wh / 2 - 8, ww, 16); fillc(ctx, '#f0e6d6')
        for s_ in (-1, 1):   # curtains
            x0 = wx - 60 if s_ < 0 else wx + ww - 40
            ctx.move_to(x0, wy - 60); ctx.curve_to(x0 + 70, wy + 200, x0 + 30, wy + 400, x0 + 80 * (1 if s_ < 0 else 0.2), wy + wh + 60); ctx.line_to(x0 + (100 if s_ > 0 else 0), wy + wh + 60); ctx.line_to(x0 + (100 if s_ > 0 else 0), wy - 60); ctx.close_path(); fillc(ctx, '#2f5d50')
        xmas_lights(ctx, wx - 60, wx + ww + 60, wy - 50, 40, t)
        # fireplace
        fx = 1120
        rrect(ctx, fx - 230, 760, 460, 490, 8); fillc(ctx, '#a35d44')
        for y in range(780, 1250, 40):
            for x in range(fx - 230 + (y // 40 % 2) * 30, fx + 230, 60): ctx.rectangle(x, y, 56, 36); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
        rrect(ctx, fx - 260, 740, 520, 40, 6); fillc(ctx, '#e9dcc6')
        rrect(ctx, fx - 140, 900, 280, 350, 120); fillc(ctx, '#1c0f0c')
        for k in range(7):   # fire
            fxk = fx - 90 + k * 30; fh = 90 + 50 * math.sin(t * 9 + k * 1.7) + 30 * math.sin(t * 13 + k)
            ctx.move_to(fxk - 30, 1230); ctx.curve_to(fxk - 30, 1230 - fh * 0.6, fxk + 10 * math.sin(t * 7 + k), 1230 - fh, fxk, 1230 - fh - 20)
            ctx.curve_to(fxk + 25, 1230 - fh * 0.7, fxk + 30, 1230 - fh * 0.3, fxk + 30, 1230); ctx.close_path(); ctx.set_source_rgba(1, 0.45 + 0.2 * (k % 2), 0.1, 0.9); ctx.fill()
            ctx.move_to(fxk - 15, 1230); ctx.curve_to(fxk - 12, 1230 - fh * 0.4, fxk, 1230 - fh * 0.6, fxk, 1230 - fh * 0.65); ctx.curve_to(fxk + 12, 1230 - fh * 0.4, fxk + 15, 1230 - fh * 0.2, fxk + 15, 1230); ctx.close_path(); ctx.set_source_rgba(1, 0.9, 0.4, 0.9); ctx.fill()
        glow(ctx, fx, 1150, 560 + 30 * math.sin(t * 8), (1, 0.6, 0.25), 0.45)
        for k, c in enumerate(('#c0392b', '#2e8b57', '#c0392b', '#2e8b57')):   # stockings
            sx = fx - 180 + k * 110
            ctx.move_to(sx, 780); ctx.line_to(sx, 880); ctx.curve_to(sx, 910, sx + 50, 915, sx + 60, 890); ctx.line_to(sx + 40, 870); ctx.line_to(sx + 40, 780); ctx.close_path(); fillc(ctx, c)
            ctx.rectangle(sx - 4, 780, 48, 22); fillc(ctx, '#f4f0ea')
        # framed family photos
        for k, (px, py) in enumerate(((870, 520), (1080, 470), (1290, 540))):
            rrect(ctx, px, py, 150, 120, 6); fillc(ctx, '#d4a73a'); rrect(ctx, px + 12, py + 12, 126, 96, 4); fillc(ctx, ['#8fb8d8', '#f2c98a', '#a8d5a2'][k])
            ctx.arc(px + 75, py + 52, 18, 0, 6.3); fillc(ctx, '#6b4a3a'); rrect(ctx, px + 50, py + 70, 50, 40, 14); fillc(ctx, '#c0392b')
        # Christmas tree with twinkling lights
        tx = -260
        for k in range(5):
            w = 260 - k * 45; yy = 1230 - k * 140
            ctx.move_to(tx - w, yy); ctx.line_to(tx, yy - 230); ctx.line_to(tx + w, yy); ctx.close_path(); fillc(ctx, shade('#2f7a4a', 1 - k * 0.05))
        ctx.move_to(tx, 470);
        for k in range(10): a = -math.pi / 2 + k * math.pi / 5; r = 50 if k % 2 == 0 else 22; ctx.line_to(tx + r * math.cos(a), 520 + r * math.sin(a))
        ctx.close_path(); fillc(ctx, '#f5d142'); glow(ctx, tx, 520, 150, (1, 0.9, 0.4), 0.5)
        for i in range(40):
            yy = 600 + (i * 53 % 620); ww = (yy - 520) * 0.42; xx = tx + ((i * 37 % 100) / 50 - 1) * ww * 0.85
            c = [(1, 0.3, 0.3), (1, 0.85, 0.3), (0.4, 0.7, 1), (1, 1, 1)][i % 4]
            ctx.arc(xx, yy, 9, 0, 6.3); ctx.set_source_rgba(*c, 1); ctx.fill(); glow(ctx, xx, yy, 40, c, 0.3 * (0.5 + 0.5 * math.sin(t * 3 + i)))
        for k, (gx, c) in enumerate(((-380, '#c0392b'), (-250, '#2f6db3'), (-130, '#f1c40f'))):
            rrect(ctx, gx, 1180 - k % 2 * 30, 100, 90 + k % 2 * 30, 6); fillc(ctx, c); ctx.rectangle(gx + 44, 1180 - k % 2 * 30, 12, 90 + k % 2 * 30); fillc(ctx, '#f4f0ea')
        glow(ctx, 540, 700, 900, (1, 0.8, 0.5), 0.12)
        vgrad(ctx, FLOOR_Y, Y1, ['#7a4e34', '#5e3a26', '#47291a'])
        for x in range(-2600, 3700, 150):
            x1 = 540 + (x - 540) * 0.12; ctx.move_to(x1, FLOOR_Y); ctx.line_to(x, Y1); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.set_line_width(3); ctx.stroke()
        ellipse(ctx, 540, 1560, 760, 170); fillc(ctx, '#8c2f39', 0.85); ellipse(ctx, 540, 1560, 640, 130); src(ctx, '#e7c27a', 0.7); ctx.set_line_width(10); ctx.stroke()
    elif name == 'city_street':
        vgrad(ctx, Y0, 1000, ['#6fb3e8', '#a9d4f2', '#e6f3fb'])
        for i in range(3): cloud(ctx, ((i * 700 + t * 10) % 2600) - 700, 420 + i * 60, 0.8)
        x = -520
        while x < 1600:
            w = rng.uniform(220, 360); h = rng.uniform(450, 820); c = rng.choice(['#c97b63', '#8fa6b8', '#d9b48f', '#7f8fa6', '#b5838d'])
            ctx.rectangle(x, 1090 - h, w - 14, h); fillc(ctx, c)
            ctx.rectangle(x, 1090 - h, w - 14, 18); fillc(ctx, shade(c, 0.7))
            for yy in range(int(1090 - h + 50), 960, 80):
                for xx in range(int(x + 26), int(x + w - 60), 62): rrect(ctx, xx, yy, 36, 50, 4); fillc(ctx, '#d8ecf7' if rng.random() > 0.3 else '#5b6b7a')
            rrect(ctx, x + 30, 960, w - 74, 130, 6); fillc(ctx, shade(c, 0.6))
            ctx.rectangle(x + 30, 950, w - 74, 30); fillc(ctx, rng.choice(['#c0392b', '#16a085', '#f39c12', '#2980b9']))
            x += w
        for tx in (-300, 300, 900, 1450): tree(ctx, tx, 1100, 0.55)
        ctx.rectangle(X0, 1090, X1 - X0, 40); fillc(ctx, '#bdb5a8')
        ctx.rectangle(X0, 1130, X1 - X0, 120); fillc(ctx, '#4a4f5a')
        for x in range(-480, 1580, 180): ctx.rectangle(x + ((-t * 0) % 180), 1186, 90, 8); fillc(ctx, '#f4f4f4', 0.8)
        for k in range(3):   # traffic both ways
            car(ctx, ((t * (220 + k * 40) + k * 900) % 2900) - 800, 1238, 0.65, ['#e74c3c', '#f1c40f', '#ecf0f1'][k], 1, t=t)
            car(ctx, 2100 - ((t * (190 + k * 50) + k * 1000) % 2900), 1170, 0.55, ['#2f6db3', '#27ae60', '#8e44ad'][k], -1, t=t)
        ctx.rectangle(1300, 700, 14, 550); fillc(ctx, '#2d3436'); rrect(ctx, 1280, 700, 54, 140, 10); fillc(ctx, '#2d3436')
        lit = int(t / 4) % 3
        for k, c in enumerate(((1, 0.25, 0.2), (1, 0.8, 0.2), (0.2, 0.9, 0.4))):
            ctx.arc(1307, 725 + k * 42, 14, 0, 6.3); ctx.set_source_rgba(*c, 1 if k == lit else 0.2); ctx.fill()
            if k == lit: glow(ctx, 1307, 725 + k * 42, 60, c, 0.5)
        vgrad(ctx, FLOOR_Y, Y1, ['#c9c1b4', '#b3ab9e'])
        for x in range(-500, 1600, 160): ctx.move_to(x, FLOOR_Y); ctx.line_to(x - 200, Y1); ctx.set_source_rgba(0, 0, 0, 0.1); ctx.set_line_width(3); ctx.stroke()
        for k in range(4):
            sp = 50 + k * 14; d = 1 if k % 2 else -1
            person_far(ctx, ((t * sp * d + k * 600) % 2300) - 600, 1290, 0.6, ['#d35400', '#2c3e50', '#16a085', '#8e44ad'][k], t, seed=k)
    elif name == 'park':
        vgrad(ctx, Y0, 1000, ['#5daaf0', '#9fd0f6', '#e3f3fc'])
        for i in range(3): cloud(ctx, ((i * 700 + t * 12) % 2600) - 700, 430 + i * 50, 0.9)
        ctx.move_to(X0, 1040); ctx.curve_to(0, 930, 500, 1010, 900, 950); ctx.curve_to(1200, 920, 1400, 980, X1, 960); ctx.line_to(X1, 1260); ctx.line_to(X0, 1260); ctx.close_path(); fillc(ctx, '#86c46d')
        for tx in (-380, -80, 1180, 1450): tree(ctx, tx, 1120, 0.75 + 0.1 * (tx % 3))
        # swing set with kids swinging
        ctx.move_to(220, 1180); ctx.line_to(330, 800); ctx.line_to(440, 1180); ctx.move_to(720, 1180); ctx.line_to(830, 800); ctx.line_to(940, 1180)
        src(ctx, '#c0392b'); ctx.set_line_width(14); ctx.stroke(); ctx.move_to(330, 800); ctx.line_to(830, 800); ctx.set_line_width(16); ctx.stroke()
        for k, px in enumerate((470, 690)):
            a = 0.55 * math.sin(t * 2.2 + k * 1.3)
            ex_, ey_ = px + 260 * math.sin(a), 800 + 260 * math.cos(a)
            ctx.move_to(px, 800); ctx.line_to(ex_, ey_); src(ctx, '#7f8c8d'); ctx.set_line_width(4); ctx.stroke()
            rrect(ctx, ex_ - 30, ey_ - 6, 60, 12, 4); fillc(ctx, '#2d3436')
            ctx.save(); ctx.translate(ex_, ey_); ctx.rotate(-a * 0.6)
            rrect(ctx, -16, -70, 32, 62, 12); fillc(ctx, ['#f39c12', '#9b59b6'][k]); ctx.arc(0, -88, 18, 0, 6.3); fillc(ctx, ['#8d5a3b', '#e3b294'][k])
            ctx.move_to(-8, -8); ctx.line_to(-8 + 30 * math.cos(a * 2), 40); ctx.move_to(8, -8); ctx.line_to(8 + 30 * math.cos(a * 2), 40); src(ctx, '#3d5a80'); ctx.set_line_width(10); ctx.stroke()
            ctx.restore()
        # slide
        ctx.move_to(1030, 1180); ctx.line_to(1030, 900); ctx.line_to(1080, 900); ctx.line_to(1080, 1180); src(ctx, '#2980b9'); ctx.set_line_width(10); ctx.stroke()
        ctx.move_to(1080, 905); ctx.curve_to(1150, 960, 1200, 1120, 1300, 1170); src(ctx, '#f1c40f'); ctx.set_line_width(30); ctx.stroke()
        # a dog chasing a ball
        u = (t * 0.25) % 1; bxp = lerp(-400, 1500, u)
        ctx.arc(bxp + 120, 1200 - 60 * abs(math.sin(t * 5)), 14, 0, 6.3); fillc(ctx, '#c8e04a')
        ellipse(ctx, bxp, 1195, 46, 22); fillc(ctx, '#8a5a35'); ellipse(ctx, bxp + 44, 1172, 22, 18); fillc(ctx, '#8a5a35')
        for k in (-1, 1): ctx.move_to(bxp + k * 25, 1205); ctx.line_to(bxp + k * 25 + 12 * math.sin(t * 14 + k), 1230); src(ctx, '#6b4428'); ctx.set_line_width(7); ctx.stroke()
        person_far(ctx, 150 + 40 * math.sin(t), 1215, 0.55, '#e74c3c', t, walk=0.8, seed=4)
        vgrad(ctx, FLOOR_Y, Y1, ['#7cba5c', '#5f9e45', '#4a8436'])
        for i in range(180):
            x = rng.uniform(X0, X1); y = rng.uniform(FLOOR_Y, Y1)
            ctx.move_to(x, y); ctx.line_to(x + 6 + 3 * math.sin(t * 2 + i), y - 20); ctx.set_source_rgba(0.25, 0.5, 0.2, 0.6); ctx.set_line_width(4); ctx.stroke()
        for i in range(25): ctx.arc(rng.uniform(X0, X1), rng.uniform(FLOOR_Y + 30, Y1), 6, 0, 6.3); fillc(ctx, rng.choice(['#ffffff', '#f1c40f', '#ff9ff3']))
    elif name == 'kitchen_home':
        vgrad(ctx, Y0, FLOOR_Y, ['#f6ecd9', '#efdfc2'])
        for y in range(820, 1040, 44):
            for x in range(-500 + (y // 44 % 2) * 44, 1600, 88): rrect(ctx, x + 3, y + 3, 82, 38, 4); fillc(ctx, '#ffffff', 0.7)
        wx, wy, ww, wh = 300, 420, 480, 380
        ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip(); vgrad(ctx, wy, wy + wh, ['#7ec2ef', '#d8effc'], wx, wx + ww)
        cloud(ctx, wx + ((t * 15) % (ww + 300)) - 200, wy + 90, 0.6); tree(ctx, wx + 360, wy + wh + 60, 0.5); ctx.restore()
        ctx.rectangle(wx - 14, wy - 14, ww + 28, wh + 28); src(ctx, '#ffffff'); ctx.set_line_width(26); ctx.stroke()
        ctx.rectangle(wx + ww / 2 - 7, wy, 14, wh); fillc(ctx, '#ffffff')
        for x0 in (-500, 900):
            for k in range(4): rrect(ctx, x0 + k * 170 + 6, 330, 158, 360, 10); fillc(ctx, '#7aa89a'); ctx.arc(x0 + k * 170 + 140, 620, 8, 0, 6.3); fillc(ctx, '#e8e2d4')
        ctx.rectangle(X0, 1040, X1 - X0, 36); fillc(ctx, '#e8e2d4')
        for k in range(12): rrect(ctx, -500 + k * 175 + 6, 1076, 163, 174, 8); fillc(ctx, '#6d978a')
        for k, c in enumerate(('#e74c3c', '#f39c12', '#27ae60')): ctx.arc(-120 + k * 70, 1010, 30, 0, 6.3); fillc(ctx, c)
        for k in range(3):   # steam from a pot
            ctx.move_to(1180 + k * 30, 960); ctx.curve_to(1160 + k * 30 + 20 * math.sin(t * 2 + k), 880, 1200 + k * 30, 840, 1180 + k * 30 + 20 * math.sin(t * 2.5 + k), 780)
            ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(10); ctx.stroke()
        rrect(ctx, 1110, 960, 200, 80, 12); fillc(ctx, '#34495e')
        vgrad(ctx, FLOOR_Y, Y1, ['#c9a27a', '#a07a55'])
        for y in range(FLOOR_Y, Y1, 110):
            for x in range(-500 + (y // 110 % 2) * 55, 1600, 110): ctx.rectangle(x, y, 55, 55); ctx.set_source_rgba(1, 1, 1, 0.07); ctx.fill()
    elif name == 'plane_cabin':
        vgrad(ctx, Y0, FLOOR_Y, ['#d9dde3', '#c7ccd4'])
        ctx.move_to(X0, 420); ctx.curve_to(0, 300, 1080, 300, X1, 420); ctx.line_to(X1, Y0); ctx.line_to(X0, Y0); ctx.close_path(); fillc(ctx, '#eef0f3')
        for x in range(-420, 1600, 330):   # overhead bins
            rrect(ctx, x, 420, 310, 170, 20); fillc(ctx, '#f4f5f7'); ctx.move_to(x + 20, 560); ctx.line_to(x + 290, 560); src(ctx, '#b8bec8'); ctx.set_line_width(4); ctx.stroke()
        for x in range(-400, 1600, 330):   # windows with clouds rushing past
            ctx.save(); ellipse(ctx, x + 150, 800, 80, 110); ctx.clip()
            vgrad(ctx, 690, 910, ['#5b9be0', '#bfe0fb'], x + 60, x + 240)
            for k in range(3): cloud(ctx, x + 300 - ((t * 160 + k * 120 + x) % 420), 760 + k * 50, 0.35)
            ctx.restore(); ellipse(ctx, x + 150, 800, 80, 110); src(ctx, '#aab2bd'); ctx.set_line_width(14); ctx.stroke()
        for x in range(-480, 1600, 330):   # seat backs
            rrect(ctx, x, 950, 200, 300, 40); fillc(ctx, '#2f4f7a'); rrect(ctx, x + 20, 940, 160, 70, 24); fillc(ctx, '#e8edf2')
            rrect(ctx, x + 30, 1080, 140, 100, 10); fillc(ctx, '#1d232b'); rrect(ctx, x + 38, 1088, 124, 84, 6); src(ctx, '#3e7cc0', 0.6 + 0.2 * math.sin(t + x)); ctx.fill()
        vgrad(ctx, FLOOR_Y, Y1, ['#5b6472', '#454c58'])
        ctx.rectangle(X0, FLOOR_Y + 300, X1 - X0, 30); fillc(ctx, '#7d8796')
    else:
        vgrad(ctx, Y0, Y1, ['#dfe6e9', '#b2bec3'])

def draw_world_front(ctx, name, t):
    if name == 'snowy_street': snowflakes(ctx, t, 60, 11, near=True)
    elif name == 'cozy_home':
        ctx.save(); ctx.translate(1400, 1900)   # armchair edge in the foreground
        rrect(ctx, -120, -360, 400, 420, 80); fillc(ctx, '#3b5f4f'); ctx.restore()
    elif name == 'park':
        for k in range(3):
            x = -460 + k * 90
            for j in range(6): ctx.move_to(x + j * 12, 2350); ctx.curve_to(x + j * 12 - 20, 2150, x + j * 14 + 20 * math.sin(t + j), 2000, x + j * 16, 1920 - (j % 3) * 50); src(ctx, '#3d7a2a'); ctx.set_line_width(14); ctx.stroke()
    elif name == 'beach':
        pass
