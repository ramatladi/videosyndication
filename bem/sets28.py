"""Best Earthly Memes sets added 28 Dec 2026 (same world as engine/scenes.py: 1080 wide, floor at FLOOR_Y,
drawn over x -500..1580). No lettering anywhere. Video casts stand at x 150 / 930 (gap ~360-720); Shorts at 205 / 875.
In the 16:9 video only y ~430-1250 shows behind the cast, so the jokes sit there."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from cast import src, ellipse, fs, rrect
from scenes import vgrad, glow, floor_boards, window, plant, FLOOR_Y, X0, X1, Y0, Y1
from sets26 import _firework
from sets27 import _crowd, FUN

NEW28 = ['wfh_flat', 'wfh_flat_full', 'rto_office', 'puzzle_den', 'puzzle_den_night', 'snowman_yard', 'snowman_yard_night',
         'snowman_yard_dawn', 'fold_flat', 'harbor_nye']
FRONT28 = []


def _steam(ctx, x, y, t, n=3, a=0.6):
    for k in range(n):
        p = (t * 0.6 + k / n) % 1.0
        ellipse(ctx, x + 14 * math.sin(t * 2 + k * 2) + (k - 1) * 18, y - p * 140, 16 + 20 * p, 20 + 16 * p); src(ctx, '#ffffff', a * (1 - p)); ctx.fill()


def _coffee_machine(ctx, x, y, t, fancy=True):
    """a coffee machine standing on a counter top at y: shiny chrome (fancy) or a sad old grey box"""
    if fancy:
        rrect(ctx, x - 130, y - 300, 260, 300, 30); fs(ctx, '#b0bec5', lw=7)
        rrect(ctx, x - 110, y - 280, 220, 70, 16); fs(ctx, '#eceff1', lw=4)
        for k, c in enumerate(('#ff7043', '#66bb6a', '#42a5f5')): ctx.arc(x - 60 + k * 60, y - 245, 14, 0, 6.3); src(ctx, c, 0.6 + 0.4 * ((int(t * 3) + k) % 2)); ctx.fill()
        rrect(ctx, x - 40, y - 200, 80, 40, 8); fs(ctx, '#455a64', lw=4)
        ctx.move_to(x - 70, y - 300); ctx.line_to(x - 40, y - 280); src(ctx, '#ffffff', 0.7); ctx.set_line_width(8); ctx.stroke()
        rrect(ctx, x - 40, y - 110, 80, 90, 14); fs(ctx, '#ffffff', lw=5)   # the cup
        ctx.arc(x + 48, y - 70, 24, -1.6, 1.6); src(ctx, '#1b1418'); ctx.set_line_width(6); ctx.stroke()
        _steam(ctx, x, y - 120, t)
        glow(ctx, x, y - 160, 220, (1, 0.85, 0.6), 0.18)
    else:
        rrect(ctx, x - 110, y - 260, 220, 260, 10); fs(ctx, '#8d8d8d', lw=7)
        rrect(ctx, x - 80, y - 230, 160, 50, 6); fs(ctx, '#616161', lw=4)
        ctx.arc(x + 40, y - 205, 10, 0, 6.3); src(ctx, '#ef5350', 0.3 + 0.7 * (int(t * 2) % 2)); ctx.fill()
        rrect(ctx, x - 35, y - 100, 70, 80, 8); fs(ctx, '#d7ccc8', lw=5)
        ellipse(ctx, x + 60, y + 6, 90, 14); src(ctx, '#6d4c41', 0.6); ctx.fill()   # a puddle
        p = (t * 0.5) % 1.0; ellipse(ctx, x + 70, y - 270 - p * 60, 24 + 20 * p, 16 + 10 * p); src(ctx, '#e0e0e0', 0.7 * (1 - p)); ctx.fill()


def _piece(ctx, x, y, s, col, rot=0.0):
    """one jigsaw puzzle piece (a square with two knobs), centred on x, y"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.move_to(-30, -30); ctx.line_to(-10, -30); ctx.arc(0, -36, 12, math.pi * 0.8, math.pi * 0.2); ctx.line_to(30, -30)
    ctx.line_to(30, -10); ctx.arc(36, 0, 12, -math.pi * 0.7, math.pi * 0.7); ctx.line_to(30, 30); ctx.line_to(-30, 30); ctx.close_path()
    fs(ctx, col, lw=4 / max(s, 0.3))
    ctx.restore()


def _puzzle(ctx, x, y, w, h, done, t):
    """the big puzzle on its table: a picture of a sunset lake with mountains, built in tiles; done = 0 (edges only) or 1 (all but one hole)"""
    rrect(ctx, x - 20, y - 20, w + 40, h + 40, 8); fs(ctx, '#795548', lw=6)
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    vgrad(ctx, y, y + h * 0.55, '#ff8a65', '#ffe082', x0=x, x1=x + w)
    ctx.move_to(x, y + h * 0.55); ctx.line_to(x + w * 0.25, y + h * 0.2); ctx.line_to(x + w * 0.45, y + h * 0.5); ctx.line_to(x + w * 0.7, y + h * 0.15); ctx.line_to(x + w, y + h * 0.55); ctx.close_path(); src(ctx, '#5c6bc0'); ctx.fill()
    vgrad(ctx, y + h * 0.55, y + h, '#29b6f6', '#0277bd', x0=x, x1=x + w)
    ctx.restore()
    cols, rows = 6, 4; cw, ch = w / cols, h / rows
    rng = random.Random(4)
    for i in range(cols):
        for j in range(rows):
            edge = i in (0, cols - 1) or j in (0, rows - 1)
            hole = (i, j) == (4, 2)
            if (not done and not edge) or (done and hole):
                ctx.rectangle(x + i * cw, y + j * ch, cw, ch); src(ctx, '#5d4037'); ctx.fill()
            if done and hole:   # the one missing piece: a dark jigsaw-shaped hole
                _piece(ctx, x + (i + 0.5) * cw, y + (j + 0.5) * ch, cw / 70, '#3e2723')
    for i in range(1, cols): ctx.move_to(x + i * cw, y); ctx.line_to(x + i * cw, y + h)
    for j in range(1, rows): ctx.move_to(x, y + j * ch); ctx.line_to(x + w, y + j * ch)
    src(ctx, '#000000', 0.18); ctx.set_line_width(2); ctx.stroke()
    if not done:   # loose pieces around the frame
        for k in range(14):
            _piece(ctx, x + rng.uniform(-60, w + 60), y + h + rng.uniform(30, 70) if k % 2 else y + rng.uniform(h * 0.3, h * 0.8),
                   0.55, rng.choice(['#ff8a65', '#ffe082', '#5c6bc0', '#29b6f6', '#0277bd']), rng.uniform(0, 3))


def _snowman(ctx, x, y, mode, t):
    """the snowman in the gap; mode 'build' (no face yet), 'piece' (left eye is a blue puzzle piece), 'wink' (left eye shut)"""
    for r, yy in ((140, y - 140), (105, y - 360), (78, y - 520)):
        ctx.arc(x, yy, r, 0, 6.3); fs(ctx, '#ffffff', '#90a4ae', 7)
    for k in range(3): ctx.arc(x, y - 400 + k * 60 + 0, 10, 0, 6.3); src(ctx, '#263238'); ctx.fill()   # coal buttons
    for s in (-1, 1):   # stick arms
        ctx.move_to(x + s * 95, y - 380); ctx.line_to(x + s * 230, y - 470 - (20 * math.sin(t * 2) if s > 0 else 0)); src(ctx, '#6d4c41'); ctx.set_line_width(10); ctx.stroke()
    if mode == 'build': return
    ctx.move_to(x, y - 515); ctx.line_to(x + 90, y - 500); ctx.line_to(x, y - 490); ctx.close_path(); fs(ctx, '#ff7043', lw=4)   # carrot nose
    ctx.arc(x, y - 505, 40, 0.35, math.pi - 0.35); src(ctx, '#263238'); ctx.set_line_width(7); ctx.stroke()
    ctx.arc(x + 32, y - 548, 12, 0, 6.3); src(ctx, '#263238'); ctx.fill()   # right eye, coal
    if mode == 'piece': _piece(ctx, x - 38, y - 552, 1.05, '#29b6f6', 0.3)
    else:
        ctx.arc(x - 34, y - 548, 14, math.pi + 0.3, -0.3); src(ctx, '#263238'); ctx.set_line_width(7); ctx.stroke()
    # a scarf
    rrect(ctx, x - 80, y - 455, 160, 30, 14); fs(ctx, '#e53935', lw=5); rrect(ctx, x + 30, y - 440, 30, 90, 10); fs(ctx, '#e53935', lw=5)


def _bigfirework(ctx, x, y, t, ph, col):
    """a big, bright firework burst (the ones a line names must read on a phone)"""
    p = (t * 0.55 + ph) % 1.0
    if p < 0.2:
        ctx.arc(x, y + (0.2 - p) * 900, 9, 0, 6.3); src(ctx, '#ffffff'); ctx.fill(); return
    r = (p - 0.2) * 520; a = max(0.0, 1 - (p - 0.2) / 0.8) ** 0.6
    glow(ctx, x, y, r * 1.3 + 20, (1, 0.9, 0.7), 0.45 * a)
    for ring, rr in ((0, r), (1, r * 0.6)):
        for k in range(18):
            ang = k * math.pi / 9 + ring * 0.17
            ctx.move_to(x + math.cos(ang) * rr * 0.75, y + math.sin(ang) * rr * 0.75 + (p - 0.2) * 50); ctx.line_to(x + math.cos(ang) * rr, y + math.sin(ang) * rr + (p - 0.2) * 60)
            src(ctx, col if ring == 0 else '#ffffff', a); ctx.set_line_width(12); ctx.stroke()


def _harbor_boat(ctx, x, y, t):
    """a small white boat with string lights and a violinist playing on deck (bobbing gently)"""
    b = 8 * math.sin(t * 1.6)
    ctx.save(); ctx.translate(x, y + b); ctx.scale(0.62, 0.62)
    ctx.move_to(-300, -120); ctx.line_to(300, -120); ctx.line_to(240, 0); ctx.line_to(-250, 0); ctx.close_path(); fs(ctx, '#fafafa', lw=7)
    ctx.rectangle(-300, -130, 600, 18); src(ctx, '#1565c0'); ctx.fill()
    rrect(ctx, -120, -260, 200, 140, 14); fs(ctx, '#eceff1', lw=6); rrect(ctx, -90, -235, 60, 50, 6); src(ctx, '#ffe082'); ctx.fill(); rrect(ctx, 0, -235, 60, 50, 6); src(ctx, '#ffe082'); ctx.fill()
    ctx.move_to(-10, -260); ctx.line_to(-10, -470); src(ctx, '#5d4037'); ctx.set_line_width(10); ctx.stroke()
    for k in range(9):   # string lights from the mast to bow and stern
        for sd in (-1, 1):
            lx = -10 + sd * k * 34; ly = -470 + k * 38
            on = (int(t * 4) + k) % 2
            ctx.arc(lx, ly, 9, 0, 6.3); src(ctx, FUN[(k + (sd > 0)) % 6], 1.0 if on else 0.45); ctx.fill()
    # the violinist at the stern
    vx = 170
    rrect(ctx, vx - 34, -270, 68, 150, 22); fs(ctx, '#212121', lw=5)
    ctx.arc(vx, -305, 34, 0, 6.3); fs(ctx, '#c68642', lw=5); ctx.arc(vx, -314, 35, math.pi, 0); src(ctx, '#3e2723'); ctx.fill()
    ctx.save(); ctx.translate(vx - 30, -260); ctx.rotate(-0.5); ellipse(ctx, 0, 0, 40, 18); fs(ctx, '#a1683a', lw=4); ctx.restore()
    ctx.move_to(vx - 80, -300 + 14 * math.sin(t * 6)); ctx.line_to(vx + 10, -220 + 14 * math.sin(t * 6)); src(ctx, '#d7ccc8'); ctx.set_line_width(4); ctx.stroke()
    for k in range(2):   # floating notes (shapes, not letters)
        p = (t * 0.5 + k * 0.5) % 1.0; nx = vx + 40 + 50 * p; ny = -330 - 150 * p
        ellipse(ctx, nx, ny, 12, 9, -0.4); src(ctx, '#ffffff', 1 - p); ctx.fill(); ctx.move_to(nx + 10, ny); ctx.line_to(nx + 10, ny - 40); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def _flat(ctx, t, full=False):
    """Desmond's cosy flat: peach wall, snowy window at the right, bookshelf at the left, coffee machine on a counter in the gap"""
    vgrad(ctx, Y0, FLOOR_Y, '#ffccbc', '#ffe0b2')
    for x in range(-500, 1600, 120): ctx.rectangle(x, Y0, 60, FLOOR_Y - Y0); src(ctx, '#ffffff', 0.12); ctx.fill()
    window(ctx, 1120, 430, 380, 400, '#90caf9', '#e3f2fd', frame='#fafafa', t=t)
    ctx.save(); ctx.rectangle(1120, 430, 380, 400); ctx.clip()
    for k in range(20): ctx.arc(1120 + (k * 67) % 380, 430 + ((k * 53 + t * 60) % 400), 6, 0, 6.3); src(ctx, '#ffffff'); ctx.fill()
    ctx.restore()
    # bookshelf at the far left
    rrect(ctx, -470, 520, 300, 730, 8); fs(ctx, '#8d6e63', lw=7)
    for j in range(4):
        ctx.rectangle(-460, 690 + j * 170, 280, 12); src(ctx, '#5d4037'); ctx.fill()
        for k in range(7): rrect(ctx, -450 + k * 38, 600 + j * 170, 30, 90 - (k % 3) * 12, 4); fs(ctx, FUN[(k + j) % 6], lw=3)
    if full:   # the back row of coworkers crowding round the counter, mugs up
        _crowd(ctx, [300, 400, 680, 780], 1000, t, 1.7, seed=31, cheer=True)
    # the counter and the coffee machine (the best coffee in the city)
    rrect(ctx, 360, 960, 360, 290, 10); fs(ctx, '#a1683a', lw=7); rrect(ctx, 340, 940, 400, 30, 8); fs(ctx, '#d7ccc8', lw=6)
    _coffee_machine(ctx, 540, 940, t, fancy=True)
    # a small desk with the laptop at the right
    rrect(ctx, 1150, 1000, 300, 26, 6); fs(ctx, '#795548', lw=5)
    for lx in (1165, 1420): ctx.rectangle(lx, 1026, 16, 224); src(ctx, '#5d4037'); ctx.fill()
    rrect(ctx, 1220, 900, 160, 100, 8); fs(ctx, '#455a64', lw=5); rrect(ctx, 1232, 912, 136, 76, 4); src(ctx, '#80deea', 0.6 + 0.2 * math.sin(t * 2)); ctx.fill()
    # robe on a hook and a rug
    ctx.arc(-80, 600, 10, 0, 6.3); src(ctx, '#5d4037'); ctx.fill()
    ctx.move_to(-80, 600); ctx.line_to(-150, 660); ctx.line_to(-170, 980); ctx.line_to(10, 980); ctx.line_to(-10, 660); ctx.close_path(); fs(ctx, '#7986cb', lw=6)
    floor_boards(ctx, '#bcaaa4', '#a1887f')
    ellipse(ctx, 540, 1460, 700, 110); src(ctx, '#ef9a9a', 0.45); ctx.fill()
    if full:   # the whole office has moved in: coworkers on the bookshelf side, at the window, around the counter, mugs up
        _crowd(ctx, [-430, -300, 1210, 1360, 1510], 1180, t, 1.8, seed=28, cheer=True)
        _crowd(ctx, [-370, -240, 1290, 1440], 1250, t, 1.9, seed=29)
        for k in range(6): rrect(ctx, -440 + k * 50, 1180, 34, 44, 6); fs(ctx, FUN[k % 6], lw=3)   # mugs left on the floor


def draw28(ctx, name, t):
    if name in ('wfh_flat', 'wfh_flat_full'): return _flat(ctx, t, full=name.endswith('full'))
    if name == 'rto_office':   # cold grey open office: blank monitors, flickering tube light, snowy frosted window, a sad coffee machine in the gap
        vgrad(ctx, Y0, FLOOR_Y, '#90a4ae', '#cfd8dc')
        fl = 0.5 + 0.5 * (math.sin(t * 23) > -0.6)
        for k in range(4): rrect(ctx, -400 + k * 520, 80, 360, 30, 10); src(ctx, '#ffffff', 0.4 + 0.5 * (fl if k == 2 else 1)); ctx.fill()
        for k in range(3): window(ctx, -420 + k * 640, 420, 420, 340, '#b0bec5', '#eceff1', frame='#78909c', clouds=False)
        for k in range(30): ctx.arc(-420 + (k * 211) % 2000, 420 + ((k * 37 + t * 50) % 340), 5, 0, 6.3); src(ctx, '#ffffff', 0.8); ctx.fill()
        for dx in (-380, -60, 1140, 1440):   # rows of empty desks with dark monitors
            rrect(ctx, dx - 130, 1010, 260, 22, 4); fs(ctx, '#b0bec5', lw=5)
            for lx in (dx - 120, dx + 105): ctx.rectangle(lx, 1032, 14, 218); src(ctx, '#607d8b'); ctx.fill()
            rrect(ctx, dx - 70, 880, 140, 100, 6); fs(ctx, '#263238', lw=5); ctx.rectangle(dx - 10, 980, 20, 30); src(ctx, '#455a64'); ctx.fill()
        # Harriet's desk plants at the far left, little and loved
        for px in (-460, -300): plant(ctx, px, 990, 0.55)
        rrect(ctx, 360, 960, 360, 290, 6); fs(ctx, '#78909c', lw=7); rrect(ctx, 340, 940, 400, 30, 6); fs(ctx, '#b0bec5', lw=6)
        _coffee_machine(ctx, 540, 940, t, fancy=False)
        # a cold radiator with icicles
        rrect(ctx, 1240, 1120, 260, 120, 8); fs(ctx, '#b0bec5', lw=5)
        for k in range(6): ctx.move_to(1260 + k * 42, 1120); ctx.line_to(1270 + k * 42, 1160 + (k % 2) * 20); ctx.line_to(1280 + k * 42, 1120); src(ctx, '#e1f5fe'); ctx.fill()
        floor_boards(ctx, '#9e9e9e', '#8d8d8d')
        return
    if name in ('puzzle_den', 'puzzle_den_night'):   # wood den, fireplace at the right, the big puzzle on a table in the gap
        night = name.endswith('night')
        vgrad(ctx, Y0, FLOOR_Y, '#6d4c41' if not night else '#3e2723', '#a1887f' if not night else '#5d4037')
        for x in range(-500, 1600, 90): ctx.rectangle(x, Y0, 6, FLOOR_Y - Y0); src(ctx, '#000000', 0.12); ctx.fill()
        window(ctx, -420, 430, 340, 360, '#ffcc80' if not night else '#0d1b3e', '#fff3e0' if not night else '#1a237e', frame='#efebe9', night=night, t=t, clouds=not night)
        # fireplace at the right
        rrect(ctx, 1150, 820, 380, 430, 8); fs(ctx, '#8d6e63', lw=7); rrect(ctx, 1220, 920, 240, 330, 50); src(ctx, '#212121'); ctx.fill()
        for k in range(3):
            fy = 1170 - 40 * abs(math.sin(t * 5 + k)) - (0 if not night else 30)
            ctx.move_to(1260 + k * 60, 1240); ctx.curve_to(1250 + k * 60, fy, 1290 + k * 60, fy - 40, 1300 + k * 60, 1240); src(ctx, '#ff9800' if not night else '#ff7043'); ctx.fill()
        glow(ctx, 1340, 1160, 260, (1, 0.6, 0.2), 0.25)
        ctx.arc(1340, 640, 80, 0, 6.3); fs(ctx, '#fff8e1', '#5d4037', 7)   # clock, no numbers (3 a.m. at night)
        hands = ((math.pi * 0.5, 45), (0.0, 62)) if night else ((t * 0.2 + 4, 45), (t * 2.4, 62))
        for a, l in hands: ctx.move_to(1340, 640); ctx.line_to(1340 + l * math.sin(a), 640 - l * math.cos(a)); src(ctx, '#1b1418'); ctx.set_line_width(7); ctx.stroke()
        # the table and the puzzle (tilted up a little so it reads)
        # a low table seen from above at an angle: the puzzle lies flat on its top
        ctx.move_to(330, 880); ctx.line_to(750, 880); ctx.line_to(800, 1070); ctx.line_to(280, 1070); ctx.close_path(); fs(ctx, '#8d6e63', lw=6)
        rrect(ctx, 280, 1070, 520, 34, 4); fs(ctx, '#5d4037', lw=6)
        for lx in (300, 760): ctx.rectangle(lx, 1104, 20, 146); src(ctx, '#4e342e'); ctx.fill()
        ctx.save(); ctx.translate(0, 905); ctx.scale(1, 0.6)
        _puzzle(ctx, 365, 0, 350, 240, 1 if night else 0, t)
        ctx.restore()
        if night:   # empty cups and plates of two days stacked up, lamp glow
            for k in range(4): rrect(ctx, 820 + (k % 2) * 60, 1170 - (k // 2) * 70, 50, 60, 8); fs(ctx, FUN[k], lw=3)
            for k in range(5): ellipse(ctx, 200, 1230 - k * 14, 70, 14); fs(ctx, '#fafafa', lw=3)
            glow(ctx, 540, 900, 360, (1, 0.9, 0.6), 0.22)
        else:
            rrect(ctx, 820, 1090, 200, 140, 8); fs(ctx, '#ffb74d', lw=5)   # the box lid, just the picture
            ctx.save(); rrect(ctx, 835, 1105, 170, 110, 4); ctx.clip(); vgrad(ctx, 1105, 1160, '#ff8a65', '#ffe082', x0=835, x1=1005); vgrad(ctx, 1160, 1215, '#29b6f6', '#0277bd', x0=835, x1=1005); ctx.restore()
        floor_boards(ctx, '#8d6e63', '#795548')
        ellipse(ctx, 540, 1470, 700, 110); src(ctx, '#c62828', 0.25); ctx.fill()
        return
    if name.startswith('snowman_yard'):   # snowy back yard, fence and pines, the snowman in the gap
        mode = {'snowman_yard': 'build', 'snowman_yard_night': 'piece', 'snowman_yard_dawn': 'wink'}[name]
        if mode == 'build': vgrad(ctx, Y0, FLOOR_Y, '#4fc3f7', '#e1f5fe')
        elif mode == 'piece': vgrad(ctx, Y0, FLOOR_Y, '#0b1030', '#3949ab')
        else: vgrad(ctx, Y0, FLOOR_Y, '#7e57c2', '#ffab91')
        if mode == 'piece':
            for k in range(40): ctx.arc(-500 + (k * 197) % 2080, -280 + (k * 113) % 900, 3, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.4 * math.sin(t * 3 + k)); ctx.fill()
            ctx.arc(1300, 160, 70, 0, 6.3); src(ctx, '#f7f1d5'); ctx.fill(); glow(ctx, 1300, 160, 200, (1, 1, 0.8), 0.2)
        elif mode == 'wink':
            ctx.arc(1250, 900, 160, math.pi, 0); src(ctx, '#ffcc80'); ctx.fill(); glow(ctx, 1250, 860, 400, (1, 0.7, 0.4), 0.3)
        for k in range(9):   # pines
            px = -480 + k * 260; ph = 380 + (k % 3) * 60
            for j in range(3):
                w = 150 - j * 35; yb = 960 - j * ph * 0.28
                ctx.move_to(px - w, yb); ctx.line_to(px, yb - ph * 0.45); ctx.line_to(px + w, yb); ctx.close_path(); src(ctx, '#2e7d32' if mode == 'build' else '#1b5e20'); ctx.fill()
                ctx.move_to(px - w * 0.6, yb - ph * 0.15); ctx.line_to(px, yb - ph * 0.45); ctx.line_to(px + w * 0.6, yb - ph * 0.15); ctx.close_path(); src(ctx, '#ffffff', 0.9); ctx.fill()
        ctx.rectangle(X0, 1000, X1 - X0, 14); src(ctx, '#8d6e63'); ctx.fill()   # fence
        for x in range(-500, 1600, 70): rrect(ctx, x, 950, 40, 160, 6); fs(ctx, '#a1887f', lw=4); ellipse(ctx, x + 20, 950, 26, 10); src(ctx, '#ffffff'); ctx.fill()
        # the lit back door of the house at the far left
        rrect(ctx, -480, 700, 260, 550, 10); fs(ctx, '#bcaaa4', lw=6); rrect(ctx, -420, 860, 140, 390, 8); src(ctx, '#ffe082' if mode != 'build' else '#8d6e63'); ctx.fill()
        if mode != 'build': glow(ctx, -350, 1050, 220, (1, 0.9, 0.5), 0.2)
        vgrad(ctx, FLOOR_Y, Y1, '#fafafa', '#cfd8dc')
        vgrad(ctx, 1080, FLOOR_Y, '#e3f2fd', '#fafafa')
        _snowman(ctx, 540, 1250, mode, t)
        if mode == 'build':
            for k in range(30): ctx.arc(-500 + (k * 173) % 2080, -300 + ((k * 211 + t * 90) % 1550), 7, 0, 6.3); src(ctx, '#ffffff', 0.85); ctx.fill()
        return
    if name == 'fold_flat':   # a small flat at night: laundry basket and a tower of folded socks on a table in the gap, string lights, couch
        vgrad(ctx, Y0, FLOOR_Y, '#4db6ac', '#b2dfdb')
        window(ctx, 1130, 420, 360, 380, '#0d1b3e', '#283593', frame='#fafafa', night=True, t=t)
        ctx.save(); ctx.rectangle(1130, 420, 360, 380); ctx.clip()
        for k in range(8): ctx.rectangle(1140 + k * 46, 640 - (k % 3) * 60, 36, 200 + (k % 3) * 60); src(ctx, '#1a237e'); ctx.fill(); ctx.rectangle(1150 + k * 46, 680, 10, 12); src(ctx, '#ffe082'); ctx.fill()
        ctx.restore()
        for k in range(22):   # string lights along the top
            lx = -480 + k * 95; ly = 380 + 26 * math.sin(k * 0.8)
            on = (int(t * 3) + k) % 2
            ctx.arc(lx, ly, 11, 0, 6.3); src(ctx, FUN[k % 6], 1.0 if on else 0.5); ctx.fill()
        rrect(ctx, -470, 940, 460, 310, 50); fs(ctx, '#ff8a65', lw=7); rrect(ctx, -440, 1040, 400, 110, 30); fs(ctx, '#ffab91', lw=5)   # couch
        # the table with the basket and the folded socks
        rrect(ctx, 330, 1040, 420, 28, 6); fs(ctx, '#8d6e63', lw=6)
        for lx in (350, 710): ctx.rectangle(lx, 1068, 18, 182); src(ctx, '#6d4c41'); ctx.fill()
        rrect(ctx, 360, 900, 200, 140, 20); fs(ctx, '#d7ccc8', lw=6)
        for k in range(4): ctx.move_to(375, 930 + k * 28); ctx.line_to(545, 930 + k * 28); src(ctx, '#a1887f'); ctx.set_line_width(4); ctx.stroke()
        for k in range(3): ellipse(ctx, 420 + k * 50, 895, 40, 20); fs(ctx, FUN[k + 1], lw=4)   # laundry poking out
        for k in range(6): rrect(ctx, 600, 1010 - k * 30, 110, 28, 10); fs(ctx, FUN[k % 6], lw=4)   # the folded sock tower
        plant(ctx, 1000, 1250, 0.9)
        floor_boards(ctx, '#bcaaa4', '#a1887f')
        ellipse(ctx, 540, 1470, 680, 110); src(ctx, '#ffcc80', 0.4); ctx.fill()
        return
    if name == 'harbor_nye':   # harbor at midnight: fireworks, city lights, the little boat with the violinist in the gap, the dock in front
        vgrad(ctx, Y0, 900, '#0b1030', '#283593')
        for k in range(40): ctx.arc(-500 + (k * 197) % 2080, -280 + (k * 113) % 900, 3, 0, 6.3); src(ctx, '#ffffff', 0.5 + 0.4 * math.sin(t * 3 + k)); ctx.fill()
        for k, (fx, fy, c) in enumerate(((-250, 180, '#ff4081'), (260, 90, '#ffd740'), (860, 200, '#69f0ae'), (1380, 120, '#40c4ff'), (560, 260, '#b388ff'))): _firework(ctx, fx, fy, t, k * 0.21, c)
        _bigfirework(ctx, 120, 230, t, 0.0, '#ff4081'); _bigfirework(ctx, 960, 180, t, 0.5, '#ffd740')
        x = -500; rng = random.Random(9)
        while x < 1580:   # the far city
            w = rng.uniform(90, 170); h = rng.uniform(150, 420)
            ctx.rectangle(x, 900 - h, w - 10, h); src(ctx, '#1a1f4d'); ctx.fill()
            for j in range(int(h // 60)):
                if rng.random() < 0.6: ctx.rectangle(x + 15, 900 - h + 20 + j * 60, 16, 20); src(ctx, '#ffe082', 0.8); ctx.fill()
            x += w
        vgrad(ctx, 900, 1110, '#1a237e', '#0d1442')
        for k in range(14): ctx.move_to(-500 + ((k * 170 + t * 40) % 2100), 930 + (k % 4) * 40); ctx.line_to(-440 + ((k * 170 + t * 40) % 2100), 930 + (k % 4) * 40); src(ctx, '#ffd740', 0.35); ctx.set_line_width(5); ctx.stroke()
        _harbor_boat(ctx, 540, 1000, t)
        # the dock planks
        vgrad(ctx, 1110, Y1, '#8d6e63', '#5d4037')
        for x in range(-500, 1600, 120): ctx.move_to(x, 1110); ctx.line_to(x, Y1); src(ctx, '#000000', 0.2); ctx.set_line_width(4); ctx.stroke()
        for px in (-380, 1460): rrect(ctx, px - 22, 960, 44, 200, 8); fs(ctx, '#6d4c41', lw=5)
        glow(ctx, 540, 1000, 500, (1, 0.8, 0.6), 0.12 + 0.06 * math.sin(t * 4))
        return


def draw_front28(ctx, name, t):
    pass
