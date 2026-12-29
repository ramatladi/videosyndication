"""Cinema-style characters (Sello, 10 Dec 2026: a look of its own, nothing like the Best Earthly Memes cast).
Feature-film proportions instead of round-headed mascots: egg-shaped heads with a jaw, large almond eyes with coloured
irises and two catch-lights, eyelids and lashes, tapered limbs with real hands, layered clothing, hair with sheen,
cel shading from a key light at the upper left and a warm rim light, no black outlines (each shape is lined in a darker
tone of its own colour). Emotions: happy, laugh, sad, cry (tears run), surprised, angry, love, worried, neutral.
Kinds: "person" (age: kid | teen | adult | elder) and "dog". Local coordinates: feet at (0, 0), y grows downward.
Spec: see WRITING_GUIDE.md section 'Cinema style'."""
import math, cairo

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u
def hexc(h, a=1.0):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def shade(h, k):
    r, g, b, _ = hexc(h); f = lambda c: max(0, min(255, int(c * 255 * k)))
    return '#%02x%02x%02x' % (f(r), f(g), f(b))
def tint(h, k):  # mix toward white
    r, g, b, _ = hexc(h); f = lambda c: max(0, min(255, int((c + (1 - c) * k) * 255)))
    return '#%02x%02x%02x' % (f(r), f(g), f(b))
def src(ctx, h, a=1.0): ctx.set_source_rgba(*hexc(h, a))
def ellipse(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(max(rx, 0.01), max(ry, 0.01)); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
def rrect(ctx, x, y, w, h, r):
    ctx.new_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
def paint(ctx, fill, line=None, lw=3.5, a=1.0):
    """fill, then a thin line in a darker tone of the same colour (no black outlines)."""
    src(ctx, fill, a); ctx.fill_preserve(); src(ctx, line or shade(fill, 0.62), a); ctx.set_line_width(lw); ctx.stroke()

KEY = (-0.6, -0.8)   # key light from the upper left

def cel(ctx, path, fill, dx=26, dy=10, k=0.82, rim=True):
    """Shade a filled path: a darker band on the side away from the light and a warm rim on the lit edge."""
    ctx.save(); ctx.new_path(); ctx.append_path(path); ctx.clip()
    ctx.new_path(); ctx.append_path(path); ctx.translate(-dx * 1.0, -dy); ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.restore()
    ctx.save(); ctx.new_path(); ctx.append_path(path); ctx.clip()
    # shadow = path minus itself shifted toward the light
    ctx.push_group()
    ctx.new_path(); ctx.append_path(path); src(ctx, shade(fill, k)); ctx.fill()
    ctx.translate(-dx, -dy); ctx.new_path(); ctx.append_path(path); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint()
    if rim:
        ctx.push_group()
        ctx.new_path(); ctx.append_path(path); ctx.set_source_rgba(1, 0.93, 0.8, 0.28); ctx.fill()
        ctx.translate(10, 7); ctx.new_path(); ctx.append_path(path); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint()
    ctx.restore()

def shape(ctx, build, fill, line=None, lw=3.5, dx=26, dy=10, k=0.82, rim=True):
    ctx.new_path(); build(); path = ctx.copy_path()
    src(ctx, fill); ctx.fill()
    cel(ctx, path, fill, dx, dy, k, rim)
    ctx.new_path(); ctx.append_path(path); src(ctx, line or shade(fill, 0.6)); ctx.set_line_width(lw); ctx.stroke()
    return path

def limb_path(ctx, pts, widths):
    """Outline of a tapered limb as one closed path (used for simple fills)."""
    L, R = [], []
    for i, (p, w) in enumerate(zip(pts, widths)):
        a = pts[min(i + 1, len(pts) - 1)]; b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]; n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        L.append((p[0] + nx * w, p[1] + ny * w)); R.append((p[0] - nx * w, p[1] - ny * w))
    ctx.move_to(*L[0])
    for q in L[1:]: ctx.line_to(*q)
    for q in reversed(R): ctx.line_to(*q)
    ctx.close_path()

def _pieces(ctx, pts, widths, grow=0.0, dx=0.0):
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; w0, w1 = widths[i] + grow, widths[i + 1] + grow
        ddx, ddy = x1 - x0, y1 - y0; n = math.hypot(ddx, ddy) or 1; nx, ny = -ddy / n, ddx / n
        ctx.move_to(x0 + nx * w0 + dx, y0 + ny * w0); ctx.line_to(x1 + nx * w1 + dx, y1 + ny * w1)
        ctx.line_to(x1 - nx * w1 + dx, y1 - ny * w1); ctx.line_to(x0 - nx * w0 + dx, y0 - ny * w0); ctx.close_path()
        ctx.fill()
    for (x, y), w in zip(pts, widths):
        ctx.arc(x + dx, y, w + grow, 0, 2 * math.pi); ctx.fill()

def limb(ctx, pts, widths, fill, line=None, lw=3.5):
    """Tapered limb drawn as a union of pieces: outline first, then the colour, then a shadow on the far side."""
    src(ctx, line or shade(fill, 0.58)); _pieces(ctx, pts, widths, grow=lw * 0.6)
    src(ctx, shade(fill, 0.8)); _pieces(ctx, pts, widths)
    src(ctx, fill); _pieces(ctx, pts, [w * 0.72 for w in widths], dx=-min(widths) * 0.26)

# --------------------------------------------------------------------------------------------- gestures
# per side s (+1 = the character's left on screen right): (shoulder angle out from straight down, elbow bend)
GESTURES = {
    'rest':     lambda s, t: (0.14, 0.18),
    'talk':     lambda s, t: (0.5 + 0.15 * math.sin(t * 4.6 + s), 1.25 + 0.25 * math.sin(t * 6.3)) if s > 0 else (0.16, 0.25),
    'wave':     lambda s, t: (2.5, 0.5 + 0.45 * math.sin(t * 10)) if s > 0 else (0.14, 0.2),
    'point':    lambda s, t: (1.45, 0.1) if s > 0 else (0.14, 0.2),
    'shrug':    lambda s, t: (0.7, 1.9),
    'arms_up':  lambda s, t: (2.7 + 0.08 * math.sin(t * 8 + s), 0.2),
    'cross':    lambda s, t: (-0.2, -1.6),
    'hips':     lambda s, t: (0.7, -1.7),
    'facepalm': lambda s, t: (0.35, -2.8) if s > 0 else (0.14, 0.2),
    'think':    lambda s, t: (0.3, -2.55) if s > 0 else (-0.12, -1.4),
    'reach':    lambda s, t: (1.25 + 0.05 * math.sin(t * 3), 0.25),          # arms open for a hug
    'hug':      lambda s, t: (0.9, -1.9),                                    # arms wrapped in front
    'wipe':     lambda s, t: (0.4, -2.95 + 0.12 * math.sin(t * 9)) if s > 0 else (0.14, 0.2),  # wiping a tear
    'clap':     lambda s, t: (0.75, -1.45 + 0.25 * math.sin(t * 16)),
    'heart':    lambda s, t: (0.35, -2.2),                                   # hands on the heart
    'throw':    lambda s, t: (2.2 - 2.0 * clamp((t * 2.2) % 1.6), 0.3) if s > 0 else (0.3, 0.3),
    'hold':     lambda s, t: (0.55, -1.35),
}

AGES = {  # realistic proportions (Sello, 10 Dec 2026: as close to real life as possible): adults about 5.6 heads tall
    # hip, shoulder, head centre, head rx, head ry, shoulder half-width, hip half-width, leg half-width, arm lengths, arm widths
    'adult': dict(hip=-470, sh=-790, hc=-894, rx=70, ry=88, sw=104, hw=74, lw=33, arm=(178, 168), aw=(27, 21)),
    'teen':  dict(hip=-420, sh=-705, hc=-809, rx=70, ry=88, sw=90, hw=66, lw=29, arm=(160, 150), aw=(24, 19)),
    'kid':   dict(hip=-265, sh=-475, hc=-583, rx=84, ry=98, sw=74, hw=58, lw=26, arm=(118, 112), aw=(21, 17)),
    'elder': dict(hip=-455, sh=-760, hc=-864, rx=72, ry=88, sw=100, hw=78, lw=33, arm=(170, 162), aw=(26, 21)),
}

class Hero:
    def __init__(self, spec):
        self.s = spec
        self.kind = spec.get('kind', 'person')
        if self.kind not in ('person', 'dog'): self.kind = 'person'
        self.skin = spec.get('skin', spec.get('color', '#e8b48f'))
        self.color = self.skin
        self.seed = (sum(map(ord, spec.get('id', 'x'))) % 97) / 9.7
        self.arm = {-1: [0.14, 0.18], 1: [0.14, 0.18]}
        if self.kind == 'dog':
            self.g = None
            self.head = (55, -470, 120)
            self.face_y = -470
            return
        g = dict(AGES.get(spec.get('age', 'adult'), AGES['adult']))
        b = spec.get('build', 'average')
        if b == 'broad': g['sw'] *= 1.2; g['hw'] *= 1.18; g['lw'] *= 1.15; g['aw'] = (g['aw'][0] * 1.15, g['aw'][1] * 1.12)
        if b == 'slim': g['sw'] *= 0.9; g['hw'] *= 0.88; g['lw'] *= 0.9
        self.g = g
        self.head = (0, g['hc'], g['ry'] * 1.08)
        self.face_y = g['hc']

    def head_world(self): return self.head[0], self.head[1] - 40

    # ------------------------------------------------------------------------------------------ draw
    def draw(self, ctx, st):
        """st: t, talk 0-1, gesture, look -1..1, bob, jump, emotion, walk (0 or phase speed)"""
        t = st['t']; talk = st.get('talk', 0.0)
        gname = st.get('gesture') or ('talk' if talk > 0.15 else 'rest')
        g = GESTURES.get(gname, GESTURES['rest'])
        dom = -1 if st.get('look', 0.0) < -0.1 else 1
        self.prop = st.get('prop')
        for s in (-1, 1):
            tgt = g(s * dom, t)
            if self.prop and s == -1: tgt = (0.22, 1.75 if self.prop != 'receipt' else 2.05)   # the hand that carries something stays up
            self.arm[s][0] += (tgt[0] - self.arm[s][0]) * 0.22
            self.arm[s][1] += (tgt[1] - self.arm[s][1]) * 0.22
        ctx.save()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        # contact shadow
        w = 150 if self.kind == 'person' and self.s.get('age') != 'kid' else 130
        ctx.save(); ctx.scale(1, 0.2)
        g_ = cairo.RadialGradient(0, 20, 0, 0, 20, w)
        g_.add_color_stop_rgba(0, 0, 0, 0, 0.38); g_.add_color_stop_rgba(0.6, 0, 0, 0, 0.18); g_.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.arc(0, 20, w, 0, 6.3); ctx.set_source(g_); ctx.fill(); ctx.restore()
        ctx.translate(0, -st.get('jump', 0.0))
        if self.kind == 'dog':
            self._dog(ctx, t, talk, st)
        else:
            self._person(ctx, t, talk, st)
        ctx.restore()

    # ------------------------------------------------------------------------------------------ person
    def _person(self, ctx, t, talk, st):
        g = self.g; sp = self.s; bob = st.get('bob', 0.0); walk = st.get('walk', 0.0)
        breathe = 4 * math.sin(t * 1.9 + self.seed)
        self._legs(ctx, t, walk)
        ctx.save(); ctx.translate(0, bob * 0.6)
        if sp.get('age') == 'elder': ctx.translate(0, 6)
        self._hair(ctx, back=True)
        self._arms(ctx, t, back=True)
        self._torso(ctx, breathe)
        # neck
        ctx.save(); ctx.translate(0, breathe * 0.5)
        hc, rx, ry = g['hc'], g['rx'], g['ry']
        nw = rx * 0.34
        shape(ctx, lambda: (ctx.rectangle(-nw, hc + ry * 0.55, nw * 2, g['sh'] - (hc + ry * 0.55) + 18)), self.skin, dx=14, k=0.78)
        tilt = 0.05 * st.get('look', 0.0) + (0.06 * math.sin(t * 3.1) if talk > 0.2 else 0)
        if st.get('emotion') in ('sad', 'cry'): tilt += 0.05
        ctx.translate(0, hc); ctx.rotate(tilt); ctx.translate(0, -hc)
        self._head(ctx, t, talk, st)
        ctx.restore()
        ctx.restore()
        ctx.save(); ctx.translate(0, bob * 0.6 + breathe * 0.3)
        self._arms(ctx, t, back=False)
        ctx.restore()

    def _legs(self, ctx, t, walk):
        g = self.g; sp = self.s; out = sp.get('outfit', {})
        pants = out.get('bottom', '#3a4660'); shoes = sp.get('shoes', '#5a3b2a')
        skirt = out.get('top_style') == 'dress' or out.get('bottom_style') in ('skirt', 'shorts')
        legc = out.get('legs', self.skin) if skirt else pants
        for s in (-1, 1):
            sw = math.sin(t * 9 + (0 if s > 0 else math.pi)) * walk
            hx, hy = s * g['hw'] * 0.5, g['hip']
            fx, fy = hx + sw * 60, -18 - max(0, sw) * 22 * walk
            kx, ky = lerp(hx, fx, 0.5) + 6 * s, lerp(hy, fy, 0.5)
            ctx.new_path(); limb(ctx, [(hx, hy), (kx, ky), (fx, fy - 20)], [g['lw'], g['lw'] * 0.8, g['lw'] * 0.68], legc)
            if out.get('bottom_style') == 'shorts':
                ctx.new_path(); limb(ctx, [(hx, hy), (lerp(hx, kx, 0.55), lerp(hy, ky, 0.55))], [g['lw'] * 1.25, g['lw'] * 1.15], pants)
            # shoe: rounded, toe turned a little outward
            ctx.new_path(); ellipse(ctx, fx + s * 12, fy - 8, 50, 27, s * 0.12); p = ctx.copy_path()
            src(ctx, shoes); ctx.fill(); cel(ctx, p, shoes, 10, 6, 0.75)
            ctx.new_path(); ctx.append_path(p); src(ctx, shade(shoes, 0.55)); ctx.set_line_width(3); ctx.stroke()
            ellipse(ctx, fx + s * 12 - 14, fy - 20, 16, 6, s * 0.12); ctx.set_source_rgba(1, 1, 1, 0.3); ctx.fill()
            ctx.new_path(); ctx.arc(fx + s * 12, fy - 8, 1, 0.3, 2.8); ctx.save(); ctx.translate(0, 0); ctx.restore(); ctx.new_path()
            ctx.move_to(fx + s * 12 - 46, fy + 2); ctx.curve_to(fx + s * 12 - 20, fy + 20, fx + s * 12 + 20, fy + 20, fx + s * 12 + 46, fy + 2)
            src(ctx, sp.get('soles', '#f1ece4')); ctx.set_line_width(6); ctx.stroke()

    def _torso_path(self, ctx, breathe):
        g = self.g; sw, hw, sh, hip = g['sw'], g['hw'], g['sh'] + breathe, g['hip']
        ctx.move_to(-sw * 0.55, sh - 12)
        ctx.curve_to(-sw * 0.95, sh - 10, -sw * 1.08, sh + 30, -sw * 1.02, sh + 90)
        ctx.curve_to(-sw * 0.95, sh + 200, -hw * 0.92, hip - 120, -hw * 1.02, hip + 14)
        ctx.line_to(hw * 1.02, hip + 14)
        ctx.curve_to(hw * 0.92, hip - 120, sw * 0.95, sh + 200, sw * 1.02, sh + 90)
        ctx.curve_to(sw * 1.08, sh + 30, sw * 0.95, sh - 10, sw * 0.55, sh - 12)
        ctx.curve_to(sw * 0.2, sh - 20, -sw * 0.2, sh - 20, -sw * 0.55, sh - 12); ctx.close_path()

    def _torso(self, ctx, breathe):
        g = self.g; out = self.s.get('outfit', {}); top = out.get('top', '#c0504d'); style = out.get('top_style', 'sweater')
        acc = out.get('accent', tint(top, 0.55))
        sw, hw, sh, hip = g['sw'], g['hw'], g['sh'] + breathe, g['hip']
        if style in ('dress', 'coat'):
            hem = hip + (0 - hip) * (0.45 if style == 'dress' else 0.55)
            flare = hw * (1.55 if style == 'dress' else 1.3)
            ctx.new_path(); ctx.move_to(-hw * 0.95, hip - 60); ctx.curve_to(-hw * 1.2, hip + 40, -flare, hem - 60, -flare, hem)
            ctx.curve_to(-flare * 0.4, hem + 18, flare * 0.4, hem + 18, flare, hem); ctx.curve_to(flare, hem - 60, hw * 1.2, hip + 40, hw * 0.95, hip - 60); ctx.close_path()
            p = ctx.copy_path(); src(ctx, top); ctx.fill(); cel(ctx, p, top, 30, 0, 0.8)
            ctx.new_path(); ctx.append_path(p); src(ctx, shade(top, 0.6)); ctx.set_line_width(3.5); ctx.stroke()
            if style == 'dress':
                for k in (-0.5, 0, 0.5):
                    ctx.move_to(k * hw, hip); ctx.line_to(k * flare * 1.1, hem); src(ctx, shade(top, 0.75), 0.6); ctx.set_line_width(3); ctx.stroke()
        ctx.new_path(); self._torso_path(ctx, breathe); p = ctx.copy_path()
        src(ctx, top); ctx.fill(); cel(ctx, p, top, 30, 8, 0.8)
        ctx.save(); ctx.new_path(); ctx.append_path(p); ctx.clip()
        pat = out.get('pattern')
        if pat == 'stripes':
            for y in range(int(sh), int(hip) + 20, 46): ctx.rectangle(-300, y + 16, 600, 16); src(ctx, acc, 0.85); ctx.fill()
        elif pat == 'zigzag':   # holiday sweater band
            y = sh + (hip - sh) * 0.38
            ctx.rectangle(-300, y - 30, 600, 60); src(ctx, acc); ctx.fill()
            ctx.move_to(-300, y)
            for i in range(-12, 13): ctx.line_to(i * 25, y + (12 if i % 2 else -12))
            src(ctx, out.get('accent2', '#ffffff')); ctx.set_line_width(6); ctx.stroke()
            for i in range(-6, 7): ellipse(ctx, i * 50, y - 52, 7, 7); src(ctx, out.get('accent2', '#ffffff')); ctx.fill()
        elif pat == 'plaid':
            for x in range(-300, 300, 54): ctx.rectangle(x, sh - 30, 14, 900); src(ctx, acc, 0.45); ctx.fill()
            for y in range(int(sh), int(hip) + 40, 54): ctx.rectangle(-300, y, 600, 14); src(ctx, acc, 0.45); ctx.fill()
        if style == 'jacket' or style == 'uniform' or style == 'coat':
            inner = out.get('inner', '#f4efe6')
            ctx.move_to(-sw * 0.38, sh - 16); ctx.line_to(0, sh + 170); ctx.line_to(sw * 0.38, sh - 16); ctx.close_path(); src(ctx, inner); ctx.fill()
            if style == 'uniform' or out.get('tie'):
                ctx.move_to(-10, sh + 10); ctx.line_to(10, sh + 10); ctx.line_to(16, sh + 150); ctx.line_to(0, sh + 170); ctx.line_to(-16, sh + 150); ctx.close_path()
                src(ctx, out.get('tie', '#1f2a44')); ctx.fill()
            for s in (-1, 1):   # lapels
                ctx.move_to(s * sw * 0.38, sh - 16); ctx.line_to(s * 6, sh + 175); ctx.line_to(s * sw * 0.55, sh + 70); ctx.close_path()
                src(ctx, shade(top, 0.86)); ctx.fill_preserve(); src(ctx, shade(top, 0.6)); ctx.set_line_width(3); ctx.stroke()
            for k in range(3 if style != 'uniform' else 2):
                ellipse(ctx, 14 if style != 'coat' else 22, sh + 230 + k * 70, 7, 7); src(ctx, acc if style == 'uniform' else shade(top, 0.55)); ctx.fill()
        elif style in ('sweater', 'tshirt', 'hoodie', 'dress'):
            ctx.new_path(); ctx.move_to(-sw * 0.36, sh - 14); ctx.curve_to(-sw * 0.25, sh + 34, sw * 0.25, sh + 34, sw * 0.36, sh - 14)
            src(ctx, shade(top, 0.7)); ctx.set_line_width(9); ctx.stroke()
            if style == 'hoodie':
                ctx.move_to(-sw * 0.5, sh - 6); ctx.curve_to(-sw * 0.4, sh + 60, sw * 0.4, sh + 60, sw * 0.5, sh - 6); src(ctx, shade(top, 0.82)); ctx.set_line_width(22); ctx.stroke()
                for s in (-1, 1): ctx.move_to(s * 22, sh + 40); ctx.line_to(s * 26, sh + 150); src(ctx, acc); ctx.set_line_width(5); ctx.stroke()
            if style == 'sweater':
                ctx.rectangle(-400, hip - 26, 800, 40); src(ctx, shade(top, 0.86)); ctx.fill()
                for x in range(-300, 300, 12): ctx.move_to(x, hip - 26); ctx.line_to(x, hip + 14); src(ctx, shade(top, 0.75)); ctx.set_line_width(2); ctx.stroke()
        if out.get('overalls'):
            oc = out['overalls']
            ctx.rectangle(-hw * 0.75, sh + (hip - sh) * 0.35, hw * 1.5, 400); src(ctx, oc); ctx.fill()
            for s in (-1, 1): ctx.move_to(s * hw * 0.6, sh + (hip - sh) * 0.36); ctx.line_to(s * sw * 0.55, sh - 6); src(ctx, oc); ctx.set_line_width(22); ctx.stroke()
            for s in (-1, 1): ellipse(ctx, s * hw * 0.55, sh + (hip - sh) * 0.4, 9, 9); src(ctx, '#e8c547'); ctx.fill()
        if style == 'uniform':
            for s in (-1, 1): ctx.rectangle(s * sw * 0.95 - 34, sh - 4, 68, 14); src(ctx, acc); ctx.fill()
        # soft cloth folds
        for s in (-1, 1):
            ctx.move_to(s * hw * 0.5, hip - 20); ctx.curve_to(s * hw * 0.42, hip - 90, s * hw * 0.55, hip - 140, s * hw * 0.38, hip - 190)
            src(ctx, shade(top, 0.72), 0.5); ctx.set_line_width(3); ctx.stroke()
        ctx.restore()
        ctx.new_path(); ctx.append_path(p); src(ctx, shade(top, 0.6)); ctx.set_line_width(3.5); ctx.stroke()
        if self.s.get('scarf'):
            c = self.s['scarf']; y = sh - 4
            ctx.new_path(); ctx.move_to(-sw * 0.55, y - 20); ctx.curve_to(-sw * 0.3, y + 30, sw * 0.3, y + 30, sw * 0.55, y - 20)
            ctx.curve_to(sw * 0.3, y - 50, -sw * 0.3, y - 50, -sw * 0.55, y - 20); ctx.close_path(); paint(ctx, c)
            ctx.new_path(); ctx.move_to(sw * 0.2, y + 10); ctx.line_to(sw * 0.42, y + 10); ctx.line_to(sw * 0.36 + 10 * math.sin(self.seed), y + 190); ctx.line_to(sw * 0.16, y + 186); ctx.close_path(); paint(ctx, shade(c, 0.92))
            for k in range(3): ctx.move_to(sw * 0.18 + k * 8, y + 186); ctx.line_to(sw * 0.18 + k * 8, y + 206); src(ctx, c); ctx.set_line_width(4); ctx.stroke()

    def _arms(self, ctx, t, back):
        g = self.g; out = self.s.get('outfit', {}); top = out.get('top', '#c0504d')
        short = out.get('top_style') == 'tshirt'
        L1, L2 = g['arm']; w1, w2 = g['aw']
        for s in (-1, 1):
            th, ph = self.arm[s]
            behind = th < 0.0 or ph < -1.0   # arms folded across the body are drawn in front; arms going back behind
            if back != (th < -0.05 and ph > -0.5): continue
            S = (s * g['sw'] * 0.86, g['sh'] + 34)
            E = (S[0] + s * math.sin(th) * L1, S[1] + math.cos(th) * L1)
            a2 = th + ph
            Hn = (E[0] + s * math.sin(a2) * L2, E[1] + math.cos(a2) * L2)
            sleeve = top; cuff = out.get('accent', tint(top, 0.5)) if out.get('top_style') == 'uniform' else shade(top, 0.85)
            fc = self.skin if short else sleeve
            if short:
                ctx.new_path(); limb(ctx, [E, Hn], [w2 * 0.95, w2], fc)
                ctx.new_path(); limb(ctx, [S, E], [w1, w1 * 0.86], sleeve)
            else:
                ctx.new_path(); limb(ctx, [S, E, Hn], [w1, w1 * 0.84, w2], sleeve)
                d = (Hn[0] - E[0], Hn[1] - E[1]); n = math.hypot(*d) or 1; u = (d[0] / n, d[1] / n)
                cx, cy = Hn[0] - u[0] * 12, Hn[1] - u[1] * 12
                ctx.new_path(); limb(ctx, [(cx - u[0] * 8, cy - u[1] * 8), (cx + u[0] * 4, cy + u[1] * 4)], [w2 * 1.12, w2 * 1.12], cuff, lw=2.5)
            if s == -1 and getattr(self, 'prop', None): self._held(ctx, self.prop, Hn[0], Hn[1], t)
            # hand: palm + thumb, oriented along the forearm
            ang = math.atan2(Hn[1] - E[1], Hn[0] - E[0])
            ctx.save(); ctx.translate(Hn[0], Hn[1]); ctx.rotate(ang)
            hs = w2 * 1.25
            ellipse(ctx, hs * 0.55, 0, hs * 1.0, hs * 0.78); paint(ctx, self.skin, lw=3)
            ellipse(ctx, hs * 0.25, -s * hs * 0.72, hs * 0.5, hs * 0.26, -s * 0.6); paint(ctx, self.skin, lw=3)
            for k in (-1, 0, 1): ctx.move_to(hs * 1.2, k * hs * 0.32); ctx.line_to(hs * 1.45, k * hs * 0.32); src(ctx, shade(self.skin, 0.65)); ctx.set_line_width(2.5); ctx.stroke()
            ctx.restore()

    # ------------------------------------------------------------------------------------------ head + face
    def _held(self, ctx, prop, x, y, t):
        """something carried in one hand (a line's "props": {"id": "receipt" | "cup" | "phone" | "tickets" | "monkey"}); no lettering"""
        ctx.save(); ctx.translate(x - 12, y); ctx.rotate(0.03 * math.sin(t * 2.1))
        if prop == 'receipt':      # a very long paper receipt that hangs down and curls
            n = 24; L = 430; w = 44
            off = lambda i: 9 * math.sin(i * 0.42 - t * 1.8) * i / n
            ctx.new_path(); ctx.move_to(-w + off(0), -34)
            for i in range(n + 1): ctx.line_to(-w + off(i), -34 + L * i / n)
            for i in range(n, -1, -1): ctx.line_to(w + off(i), -34 + L * i / n)
            ctx.close_path(); paint(ctx, '#fbf9f2', lw=3)
            for i in range(2, n - 1):
                yy = -34 + L * i / n; o = off(i)
                ctx.set_line_width(3.2); src(ctx, '#8d8f96')
                ctx.move_to(-w + 10 + o, yy); ctx.line_to(-w + 34 + (i * 7) % 20 + o, yy); ctx.stroke()
                ctx.move_to(w - 24 + o, yy); ctx.line_to(w - 10 + o, yy); ctx.stroke()
        elif prop == 'cup':        # a paper cup of hot chocolate with steam
            ctx.new_path(); ctx.move_to(-27, -62); ctx.line_to(27, -62); ctx.line_to(20, 30); ctx.line_to(-20, 30); ctx.close_path(); paint(ctx, '#c0392b', lw=3)
            rrect(ctx, -31, -74, 62, 16, 6); paint(ctx, '#f7f3ea', lw=3)
            ctx.new_path(); ctx.move_to(-25, -32); ctx.line_to(25, -32); ctx.line_to(22, -2); ctx.line_to(-22, -2); ctx.close_path(); paint(ctx, '#d9b48a', lw=2.5)
            for k in (-1, 1):
                ctx.new_path(); ctx.move_to(k * 9, -84); ctx.curve_to(k * 9 + 12 * math.sin(t * 2 + k), -104, k * 9 - 12 * math.sin(t * 2 + k), -120, k * 9, -140)
                src(ctx, '#ffffff', 0.45); ctx.set_line_width(5); ctx.stroke()
        elif prop == 'phone':
            rrect(ctx, -30, -84, 60, 112, 10); paint(ctx, '#20262e', lw=3); rrect(ctx, -24, -74, 48, 92, 5); src(ctx, '#bfe3ff'); ctx.fill()
        elif prop == 'tickets':    # three boarding passes in a fan
            for a in (-0.42, 0.0, 0.42):
                ctx.save(); ctx.rotate(a); rrect(ctx, -27, -132, 54, 128, 7); paint(ctx, '#f4f7fb', lw=3)
                rrect(ctx, -27, -132, 54, 26, 7); src(ctx, '#2f6db3'); ctx.fill()
                ctx.set_line_width(3); src(ctx, '#8d96a3')
                for yy in (-92, -78, -64): ctx.move_to(-17, yy); ctx.line_to(17, yy); ctx.stroke()
                ctx.restore()
        elif prop == 'monkey':     # a small plush toy monkey held by its middle, tail curling, arms flopping
            fur, face = '#7a4a2a', '#e8c39a'
            ctx.new_path(); ctx.move_to(14, 30); ctx.curve_to(52, 40, 58, 4, 40, -6)
            src(ctx, fur); ctx.set_line_width(8); ctx.stroke()
            for s in (-1, 1):      # floppy arms and legs
                sw = 6 * math.sin(t * 3 + s)
                ctx.new_path(); ctx.move_to(s * 16, -30); ctx.line_to(s * 40, -6 + sw); src(ctx, fur); ctx.set_line_width(10); ctx.stroke()
                ctx.new_path(); ctx.move_to(s * 10, 22); ctx.line_to(s * 18, 54 - sw); ctx.stroke()
            ellipse(ctx, 0, -6, 24, 32, 0); paint(ctx, fur, lw=3)
            ellipse(ctx, 0, 0, 13, 18, 0); src(ctx, face); ctx.fill()
            for s in (-1, 1): ellipse(ctx, s * 27, -66, 11, 11, 0); paint(ctx, fur, lw=3); ellipse(ctx, s * 27, -66, 6, 6, 0); src(ctx, face); ctx.fill()
            ellipse(ctx, 0, -62, 25, 23, 0); paint(ctx, fur, lw=3)
            ellipse(ctx, 0, -55, 16, 13, 0); src(ctx, face); ctx.fill()
            for s in (-1, 1): ellipse(ctx, s * 8, -68, 3.5, 3.5, 0); src(ctx, '#1b1b1b'); ctx.fill()
            ctx.new_path(); ctx.arc(0, -55, 6, 0.3, math.pi - 0.3); src(ctx, '#3a2414'); ctx.set_line_width(2.5); ctx.stroke()
        ctx.restore()

    def _head_path(self, ctx, cx, cy, rx, ry):
        jaw = self.s.get('jaw', 'soft'); age = self.s.get('age', 'adult')
        cw = 0.86 if jaw == 'soft' else 0.92 if jaw == 'square' else 0.8
        chin = 0.34 if jaw != 'square' else 0.5
        if age == 'kid': cw, chin = 0.93, 0.5
        ctx.move_to(cx, cy - ry)
        ctx.curve_to(cx + rx * 0.62, cy - ry, cx + rx, cy - ry * 0.62, cx + rx, cy - ry * 0.05)
        ctx.curve_to(cx + rx, cy + ry * 0.35, cx + rx * cw, cy + ry * 0.62, cx + rx * chin, cy + ry * 0.92)
        ctx.curve_to(cx + rx * 0.18, cy + ry * 1.02, cx - rx * 0.18, cy + ry * 1.02, cx - rx * chin, cy + ry * 0.92)
        ctx.curve_to(cx - rx * cw, cy + ry * 0.62, cx - rx, cy + ry * 0.35, cx - rx, cy - ry * 0.05)
        ctx.curve_to(cx - rx, cy - ry * 0.62, cx - rx * 0.62, cy - ry, cx, cy - ry); ctx.close_path()

    def _head(self, ctx, t, talk, st):
        g = self.g; cx, cy, rx, ry = 0, g['hc'], g['rx'], g['ry']; skin = self.skin
        for s in (-1, 1):   # ears
            ellipse(ctx, s * rx * 0.97, cy + ry * 0.08, rx * 0.2, ry * 0.24, s * 0.2); paint(ctx, skin)
            ellipse(ctx, s * rx * 0.99, cy + ry * 0.08, rx * 0.09, ry * 0.13, s * 0.2); src(ctx, shade(skin, 0.8)); ctx.fill()
            if self.s.get('earrings'):
                ellipse(ctx, s * rx * 0.98, cy + ry * 0.36, 7, 7); src(ctx, self.s['earrings']); ctx.fill()
        shape(ctx, lambda: self._head_path(ctx, cx, cy, rx, ry), skin, dx=24, dy=6, k=0.84)
        self._face(ctx, t, talk, st, cx, cy, rx, ry)
        self._hair(ctx, back=False)
        self._headwear(ctx)

    def _eye(self, ctx, x, y, ew, eh, s, look, blink, emo, t, iris):
        # almond eye with lids. emo changes lid shapes.
        if blink or emo in ('laugh',) or (emo == 'happy' and self.s.get('eye_smile')):
            ctx.move_to(x - ew, y + 2); ctx.curve_to(x - ew * 0.4, y - eh * 0.9, x + ew * 0.4, y - eh * 0.9, x + ew, y + 2)
            src(ctx, '#2a1a16'); ctx.set_line_width(5); ctx.stroke(); return
        top_lift = {'surprised': 1.25, 'angry': 0.55, 'sad': 0.72, 'cry': 0.7, 'worried': 0.85, 'love': 0.9}.get(emo, 1.0)
        ctx.new_path()
        ctx.move_to(x - ew, y)
        ctx.curve_to(x - ew * 0.6, y - eh * 1.15 * top_lift, x + ew * 0.55, y - eh * 1.2 * top_lift, x + ew, y - eh * 0.1)
        ctx.curve_to(x + ew * 0.6, y + eh * 1.0, x - ew * 0.6, y + eh * 1.0, x - ew, y); ctx.close_path()
        p = ctx.copy_path(); src(ctx, '#fbf8f4'); ctx.fill()
        ctx.save(); ctx.new_path(); ctx.append_path(p); ctx.clip()
        px, py = x + look * ew * 0.32, y + eh * 0.08
        ir = eh * 0.82
        g = cairo.RadialGradient(px, py - ir * 0.3, ir * 0.1, px, py, ir)
        g.add_color_stop_rgba(0, *hexc(tint(iris, 0.35))[:3], 1); g.add_color_stop_rgba(0.7, *hexc(iris)[:3], 1); g.add_color_stop_rgba(1, *hexc(shade(iris, 0.5))[:3], 1)
        ctx.arc(px, py, ir, 0, 6.3); ctx.set_source(g); ctx.fill()
        pr = ir * (0.5 if emo != 'surprised' else 0.36) * (1.15 if emo == 'love' else 1)
        ctx.arc(px, py, pr, 0, 6.3); src(ctx, '#140c0a'); ctx.fill()
        ctx.arc(px - ir * 0.36, py - ir * 0.38, ir * 0.27, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
        ctx.arc(px + ir * 0.32, py + ir * 0.3, ir * 0.12, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
        if emo in ('cry', 'sad', 'love'):   # glassy, wet eyes
            ellipse(ctx, x, y + eh * 0.55, ew * 0.8, eh * 0.22); ctx.set_source_rgba(0.75, 0.9, 1, 0.55); ctx.fill()
            ctx.arc(px + ir * 0.05, py - ir * 0.55, ir * 0.12, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
        # lid shadow
        ctx.new_path(); ctx.move_to(x - ew * 1.2, y - eh * 2); ctx.line_to(x + ew * 1.2, y - eh * 2); ctx.line_to(x + ew * 1.2, y - eh * 0.55 * top_lift); ctx.line_to(x - ew * 1.2, y - eh * 0.55 * top_lift)
        ctx.close_path(); ctx.set_source_rgba(0.35, 0.18, 0.15, 0.13); ctx.fill()
        ctx.restore()
        # upper lid line + lashes
        ctx.move_to(x - ew * 1.02, y + 1); ctx.curve_to(x - ew * 0.6, y - eh * 1.15 * top_lift, x + ew * 0.55, y - eh * 1.2 * top_lift, x + ew * 1.04, y - eh * 0.1)
        src(ctx, '#2a1a16'); ctx.set_line_width(6 if self.s.get('lashes') else 4.5); ctx.stroke()
        if self.s.get('lashes'):
            for k in (0.55, 0.8, 1.0):
                bx = x + s * ew * k; by = y - eh * (0.9 - 0.75 * (k - 0.55)) * top_lift
                ctx.move_to(bx, by); ctx.line_to(bx + s * 14, by - 12); ctx.set_line_width(4); ctx.stroke()
        ctx.move_to(x - ew * 0.6, y + eh * 0.86); ctx.curve_to(x - ew * 0.2, y + eh * 1.02, x + ew * 0.3, y + eh * 1.0, x + ew * 0.7, y + eh * 0.7)
        src(ctx, shade(self.skin, 0.62), 0.7); ctx.set_line_width(2.5); ctx.stroke()

    def _face(self, ctx, t, talk, st, cx, cy, rx, ry):
        emo = st.get('emotion') or self.s.get('mood', 'neutral'); look = st.get('look', 0.0)
        age = self.s.get('age', 'adult')
        big = 1.1 if age == 'kid' else 1.0
        ey = cy + ry * 0.04; ex = rx * 0.4
        ew, eh = rx * 0.21 * big, ry * 0.12 * big
        blink = ((t + self.seed) % 3.7 < 0.11) and emo != 'surprised'
        iris = self.s.get('eyes', '#6b4a2b')
        for s in (-1, 1): self._eye(ctx, s * ex, ey, ew, eh, s, look, blink, emo, t, iris)
        # brows
        hc = (self.s.get('hair') or {}).get('color', '#3b2618')
        if (self.s.get('hair') or {}).get('style') in ('bald', 'bald_fringe') and age == 'elder': hc = (self.s.get('hair') or {}).get('color', '#cfcac4')
        lift = 9 * talk + (14 if emo == 'surprised' else 0)
        for s in (-1, 1):
            x0, x1 = s * ex - s * ew * 0.95, s * ex + s * ew * 1.1
            by = ey - eh * 1.9 - lift
            inner, outer = {'angry': (16, -10), 'sad': (-14, 10), 'cry': (-16, 12), 'worried': (-12, 6), 'surprised': (-6, -4), 'love': (-6, 4), 'happy': (-4, 0), 'laugh': (-6, 0)}.get(emo, (0, -3))
            ctx.new_path(); ctx.move_to(x0, by + inner); ctx.curve_to(lerp(x0, x1, 0.4), by - 12 + inner * 0.5, lerp(x0, x1, 0.75), by - 12 + outer * 0.5, x1, by + outer + 4)
            ctx.curve_to(lerp(x0, x1, 0.7), by - 2 + outer * 0.5, lerp(x0, x1, 0.35), by + 4 + inner * 0.5, x0, by + inner + 8); ctx.close_path()
            src(ctx, shade(hc, 0.9)); ctx.fill_preserve(); ctx.set_line_width(5); ctx.stroke()
        # nose
        ny = cy + ry * 0.36; nw = rx * (0.13 if age != 'elder' else 0.17)
        ctx.move_to(-nw * 0.2, cy + ry * 0.12); ctx.curve_to(nw * 0.6, ny - 6, nw * 1.1, ny + 4, nw * 0.2, ny + 8)
        src(ctx, shade(self.skin, 0.68)); ctx.set_line_width(3.5); ctx.stroke()
        ellipse(ctx, -nw * 0.4, ny - 4, nw * 0.5, nw * 0.3); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill()
        # cheeks
        bl = 0.2 if emo in ('love', 'laugh', 'cry') else 0.08
        for s in (-1, 1):
            g = cairo.RadialGradient(s * rx * 0.55, cy + ry * 0.38, 0, s * rx * 0.55, cy + ry * 0.38, rx * 0.26)
            g.add_color_stop_rgba(0, 1, 0.45, 0.45, bl); g.add_color_stop_rgba(1, 1, 0.45, 0.45, 0)
            ctx.arc(s * rx * 0.55, cy + ry * 0.38, rx * 0.26, 0, 6.3); ctx.set_source(g); ctx.fill()
        if age == 'elder':
            for s in (-1, 1):
                for k in range(2):
                    ctx.move_to(s * (ex + ew * 1.15), ey - 4 + k * 10); ctx.line_to(s * (ex + ew * 1.15 + 16), ey - 8 + k * 14); src(ctx, shade(self.skin, 0.7)); ctx.set_line_width(2.5); ctx.stroke()
                ctx.move_to(s * rx * 0.3, cy + ry * 0.4); ctx.curve_to(s * rx * 0.42, cy + ry * 0.5, s * rx * 0.42, cy + ry * 0.6, s * rx * 0.36, cy + ry * 0.66)
                src(ctx, shade(self.skin, 0.72)); ctx.set_line_width(2.5); ctx.stroke()
        if self.s.get('freckles'):
            for s in (-1, 1):
                for k in range(5): ctx.arc(s * (rx * 0.4 + (k % 3) * 12), cy + ry * 0.3 + (k // 3) * 12, 3, 0, 6.3); src(ctx, shade(self.skin, 0.7)); ctx.fill()
        # beard / moustache behind the mouth
        fh = self.s.get('facial_hair'); fhc = self.s.get('facial_hair_color', hc)
        if fh == 'beard':
            ctx.new_path(); ctx.move_to(-rx * 0.98, cy + ry * 0.05)
            ctx.curve_to(-rx * 0.95, cy + ry * 0.85, -rx * 0.4, cy + ry * 1.28, 0, cy + ry * 1.3)
            ctx.curve_to(rx * 0.4, cy + ry * 1.28, rx * 0.95, cy + ry * 0.85, rx * 0.98, cy + ry * 0.05)
            ctx.curve_to(rx * 0.85, cy + ry * 0.5, rx * 0.5, cy + ry * 0.45, 0, cy + ry * 0.46)
            ctx.curve_to(-rx * 0.5, cy + ry * 0.45, -rx * 0.85, cy + ry * 0.5, -rx * 0.98, cy + ry * 0.05); ctx.close_path()
            p = ctx.copy_path(); src(ctx, fhc); ctx.fill(); cel(ctx, p, fhc, 18, 6, 0.85)
        # mouth
        my = cy + ry * 0.62; mw = rx * 0.34
        open_ = clamp(talk * 1.1) + (0.55 if emo in ('surprised', 'laugh') else 0) + (0.25 if emo == 'cry' and (t * 2) % 2 < 1 else 0)
        open_ = clamp(open_)
        curve = {'happy': 1.0, 'laugh': 1.2, 'love': 0.9, 'sad': -0.7, 'cry': -0.9, 'angry': -0.5, 'worried': -0.4, 'surprised': 0.0, 'neutral': 0.45}.get(emo, 0.45)
        if open_ > 0.08:
            h = ry * (0.07 + 0.3 * open_); w = mw * (0.85 + 0.2 * open_)
            if emo in ('surprised',): w = mw * 0.6
            ctx.new_path()
            ctx.move_to(-w, my - curve * 6)
            ctx.curve_to(-w * 0.5, my - 4 + curve * 2, w * 0.5, my - 4 + curve * 2, w, my - curve * 6)
            ctx.curve_to(w * 0.8, my + h * (1 + 0.3 * curve), -w * 0.8, my + h * (1 + 0.3 * curve), -w, my - curve * 6); ctx.close_path()
            p = ctx.copy_path(); src(ctx, '#5c1f22'); ctx.fill()
            ctx.save(); ctx.new_path(); ctx.append_path(p); ctx.clip()
            ctx.rectangle(-w, my - 12, 2 * w, h * 0.32 + 6); src(ctx, '#fbf6ee'); ctx.fill()
            ellipse(ctx, 0, my + h * 1.0, w * 0.6, h * 0.42); src(ctx, '#d4626b'); ctx.fill()
            ctx.restore()
            ctx.new_path(); ctx.append_path(p); src(ctx, shade(self.skin, 0.45)); ctx.set_line_width(3.5); ctx.stroke()
        else:
            ctx.new_path(); ctx.move_to(-mw, my - curve * 10)
            ctx.curve_to(-mw * 0.4, my + curve * 12, mw * 0.4, my + curve * 12, mw, my - curve * 10)
            src(ctx, shade(self.skin, 0.42)); ctx.set_line_width(5); ctx.stroke()
            if curve > 0.5:
                for s in (-1, 1): ctx.move_to(s * mw * 1.02, my - curve * 12); ctx.line_to(s * mw * 1.12, my - curve * 4); ctx.set_line_width(3); ctx.stroke()
        if self.s.get('lipstick') and open_ <= 0.08:
            ctx.new_path(); ctx.move_to(-mw * 0.85, my - curve * 9); ctx.curve_to(-mw * 0.4, my + curve * 12 + 8, mw * 0.4, my + curve * 12 + 8, mw * 0.85, my - curve * 9)
            src(ctx, self.s['lipstick'], 0.8); ctx.set_line_width(6); ctx.stroke()
        if fh in ('moustache', 'beard'):
            for s in (-1, 1):
                ctx.new_path(); ctx.move_to(0, my - ry * 0.13); ctx.curve_to(s * mw * 0.6, my - ry * 0.2, s * mw * 1.25, my - ry * 0.1, s * mw * 1.3, my + 6)
                ctx.curve_to(s * mw * 0.9, my - ry * 0.02, s * mw * 0.4, my - ry * 0.04, 0, my - ry * 0.05); ctx.close_path(); src(ctx, fhc); ctx.fill_preserve(); src(ctx, shade(fhc, 0.7)); ctx.set_line_width(2); ctx.stroke()
        # tears
        if emo == 'cry':
            for s in (-1, 1):
                x = s * ex + s * ew * 0.25; y0 = ey + eh * 1.0
                ctx.move_to(x, y0); ctx.curve_to(x + s * 4, y0 + 40, x + s * 10, y0 + 80, x + s * 14, y0 + 120)
                ctx.set_source_rgba(0.7, 0.88, 1, 0.7); ctx.set_line_width(7); ctx.stroke()
                for k in range(2):
                    u = ((t * 0.9 + k * 0.5 + (0.25 if s > 0 else 0)) % 1.0)
                    yy = y0 + u * 170; xx = x + s * (4 + u * 16)
                    ctx.move_to(xx, yy - 18); ctx.curve_to(xx + 9, yy - 2, xx + 9, yy + 10, xx, yy + 10); ctx.curve_to(xx - 9, yy + 10, xx - 9, yy - 2, xx, yy - 18)
                    ctx.set_source_rgba(0.72, 0.9, 1, 0.9 * (1 - u * 0.6)); ctx.fill()
                    ctx.arc(xx - 2, yy + 1, 2.5, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
        if self.s.get('glasses'):
            c = self.s['glasses']
            for s in (-1, 1):
                ellipse(ctx, s * ex, ey, ew * 1.45, eh * 1.85); ctx.set_source_rgba(0.85, 0.95, 1, 0.12); ctx.fill_preserve(); src(ctx, c); ctx.set_line_width(5); ctx.stroke()
                ctx.move_to(s * (ex - ew * 0.9), ey - eh * 1.2); ctx.line_to(s * (ex - ew * 0.4), ey - eh * 0.8); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3); ctx.stroke()
            ctx.move_to(-ex + ew * 1.45, ey - 4); ctx.curve_to(-10, ey - 14, 10, ey - 14, ex - ew * 1.45, ey - 4); src(ctx, c); ctx.set_line_width(5); ctx.stroke()

    # ------------------------------------------------------------------------------------------ hair + hats
    def _hair(self, ctx, back):
        hd = self.s.get('hair') or {}
        st = hd.get('style', 'short'); c = hd.get('color', '#3b2618')
        if self.kind != 'person': return
        g = self.g; cx, cy, rx, ry = 0, g['hc'], g['rx'], g['ry']
        hl = tint(c, 0.35)
        def sheen(y, w):
            ctx.save(); ctx.new_path(); ctx.move_to(-w, y + 10); ctx.curve_to(-w * 0.4, y - 16, w * 0.3, y - 16, w * 0.8, y + 6)
            ctx.set_source_rgba(*hexc(hl)[:3], 0.55); ctx.set_line_width(10); ctx.stroke(); ctx.restore()
        if back:
            if st in ('long', 'wavy_long'):
                L = ry * 2.25
                ctx.new_path(); ctx.move_to(-rx * 1.05, cy - ry * 0.3)
                ctx.curve_to(-rx * 1.35, cy + L * 0.4, -rx * 1.25, cy + L * 0.8, -rx * 0.95, cy + L)
                if st == 'wavy_long':
                    for k in range(5): ctx.curve_to(-rx * 0.95 + (k + 0.5) * rx * 0.38, cy + L + 22, -rx * 0.95 + (k + 0.5) * rx * 0.38, cy + L - 10, -rx * 0.95 + (k + 1) * rx * 0.38, cy + L)
                else: ctx.line_to(rx * 0.95, cy + L)
                ctx.curve_to(rx * 1.25, cy + L * 0.8, rx * 1.35, cy + L * 0.4, rx * 1.05, cy - ry * 0.3); ctx.close_path()
                p = ctx.copy_path(); src(ctx, shade(c, 0.85)); ctx.fill(); ctx.new_path(); ctx.append_path(p); src(ctx, shade(c, 0.55)); ctx.set_line_width(3); ctx.stroke()
            elif st == 'bob':
                ctx.new_path(); ctx.move_to(-rx * 1.12, cy - ry * 0.2); ctx.curve_to(-rx * 1.25, cy + ry * 0.6, -rx * 1.1, cy + ry * 0.95, -rx * 0.7, cy + ry * 0.98)
                ctx.line_to(rx * 0.7, cy + ry * 0.98); ctx.curve_to(rx * 1.1, cy + ry * 0.95, rx * 1.25, cy + ry * 0.6, rx * 1.12, cy - ry * 0.2); ctx.close_path(); paint(ctx, shade(c, 0.85))
            elif st == 'ponytail':
                sw = 0.25 * math.sin(self.seed + (self._t if hasattr(self, '_t') else 0) * 3)
                ctx.save(); ctx.translate(rx * 0.55, cy - ry * 0.75); ctx.rotate(0.5 + sw)
                ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(60, 40, 70, 160, 20, 250); ctx.curve_to(0, 170, -30, 60, 0, 0); paint(ctx, c); ctx.restore()
            elif st in ('bun', 'silver_bun'):
                ctx.arc(0, cy - ry * 1.02, rx * 0.42, 0, 6.3); paint(ctx, c); sheen(cy - ry * 1.15, rx * 0.25)
            elif st == 'braids':
                for s in (-1, 1):
                    for k in range(6):
                        ellipse(ctx, s * rx * 0.92, cy + ry * 0.2 + k * 38, 22 - k, 26); paint(ctx, c if k % 2 else shade(c, 0.9))
            elif st == 'curls':
                for i in range(16):
                    a = math.pi * (0.95 + i / 15 * 1.1)
                    ctx.arc(math.cos(a) * rx * 1.08, cy - ry * 0.05 + math.sin(a) * ry * 1.05, rx * 0.32, 0, 6.3); paint(ctx, shade(c, 0.9))
                for s in (-1, 1):
                    for k in range(3): ctx.arc(s * rx * 1.05, cy + ry * 0.1 + k * ry * 0.28, rx * 0.26, 0, 6.3); paint(ctx, shade(c, 0.85))
            return
        if st in ('bald',):
            ellipse(ctx, -rx * 0.35, cy - ry * 0.7, rx * 0.3, ry * 0.12, -0.4); ctx.set_source_rgba(1, 1, 1, 0.3); ctx.fill(); return
        if st == 'bald_fringe':
            for s in (-1, 1):
                ctx.new_path(); ctx.move_to(s * rx * 0.98, cy - ry * 0.45); ctx.curve_to(s * rx * 1.15, cy - ry * 0.2, s * rx * 1.1, cy + ry * 0.2, s * rx * 0.95, cy + ry * 0.28)
                ctx.curve_to(s * rx * 0.9, cy, s * rx * 0.9, cy - ry * 0.3, s * rx * 0.98, cy - ry * 0.45); paint(ctx, c)
            ellipse(ctx, -rx * 0.35, cy - ry * 0.72, rx * 0.3, ry * 0.12, -0.4); ctx.set_source_rgba(1, 1, 1, 0.3); ctx.fill(); return
        if st == 'curls':
            for i in range(13):
                a = math.pi * (1.05 + i / 12 * 0.9)
                ctx.arc(math.cos(a) * rx * 0.86, cy - ry * 0.32 + math.sin(a) * ry * 0.72, rx * 0.3, 0, 6.3); paint(ctx, c if i % 2 else tint(c, 0.12))
            for i in range(4): ctx.arc(-rx * 0.4 + i * rx * 0.27, cy - ry * 0.62, rx * 0.2, 0, 6.3); paint(ctx, tint(c, 0.08))
            sheen(cy - ry * 0.95, rx * 0.4); return
        if st == 'buzz':
            ctx.new_path(); self._head_path(ctx, 0, cy, rx, ry); ctx.save(); ctx.clip()
            ctx.rectangle(-rx * 1.2, cy - ry * 1.2, rx * 2.4, ry * 0.75); src(ctx, c, 0.9); ctx.fill()
            for i in range(60): ctx.arc(-rx + (i * 37 % 100) / 100 * rx * 2, cy - ry + (i * 53 % 100) / 100 * ry * 0.5, 2, 0, 6.3); src(ctx, shade(c, 0.7)); ctx.fill()
            ctx.restore(); return
        # cap of hair shared by most styles, with a parting and bangs per style
        ctx.new_path()
        ctx.move_to(-rx * 1.04, cy + ry * 0.05)
        ctx.curve_to(-rx * 1.16, cy - ry * 1.46, rx * 1.16, cy - ry * 1.5, rx * 1.04, cy + ry * 0.05)   # peak sits above the skull (no scalp showing)
        if st in ('swept', 'short'):
            ctx.curve_to(rx * 0.95, cy - ry * 0.35, rx * 0.6, cy - ry * 0.62, rx * 0.1, cy - ry * 0.58)
            ctx.curve_to(-rx * 0.3, cy - ry * 0.55, -rx * 0.75, cy - ry * 0.4, -rx * 0.92, cy - ry * 0.1)
        elif st in ('wavy_long', 'long', 'bob'):
            ctx.curve_to(rx * 0.9, cy - ry * 0.4, rx * 0.4, cy - ry * 0.55, rx * 0.15, cy - ry * 0.75)
            ctx.curve_to(-rx * 0.2, cy - ry * 0.35, -rx * 0.7, cy - ry * 0.3, -rx * 1.0, cy + ry * 0.4)
        else:
            ctx.curve_to(rx * 0.9, cy - ry * 0.45, rx * 0.5, cy - ry * 0.68, 0, cy - ry * 0.66)
            ctx.curve_to(-rx * 0.5, cy - ry * 0.68, -rx * 0.9, cy - ry * 0.45, -rx * 1.04, cy + ry * 0.05)
        ctx.close_path()
        p = ctx.copy_path(); src(ctx, c); ctx.fill(); cel(ctx, p, c, 22, 8, 0.78)
        ctx.new_path(); ctx.append_path(p); src(ctx, shade(c, 0.55)); ctx.set_line_width(3); ctx.stroke()
        if st == 'swept':
            ctx.new_path(); ctx.move_to(-rx * 0.6, cy - ry * 0.85); ctx.curve_to(-rx * 0.2, cy - ry * 1.4, rx * 0.7, cy - ry * 1.3, rx * 0.95, cy - ry * 0.7)
            ctx.curve_to(rx * 0.5, cy - ry * 1.0, -rx * 0.1, cy - ry * 1.0, -rx * 0.6, cy - ry * 0.85); paint(ctx, c)
        for k in range(3):
            ctx.move_to(-rx * 0.6 + k * rx * 0.4, cy - ry * 0.98); ctx.curve_to(-rx * 0.4 + k * rx * 0.4, cy - ry * 0.75, -rx * 0.35 + k * rx * 0.4, cy - ry * 0.65, -rx * 0.45 + k * rx * 0.42, cy - ry * 0.55)
            src(ctx, shade(c, 0.7), 0.7); ctx.set_line_width(3); ctx.stroke()
        sheen(cy - ry * 0.88, rx * 0.55)

    def _headwear(self, ctx):
        h = self.s.get('hat')
        if not h: return
        name, _, col = h.partition(':')
        g = self.g; cy, rx, ry = g['hc'], g['rx'], g['ry']
        if name == 'beanie':
            c = col or '#c94c4c'
            ctx.new_path(); ctx.move_to(-rx * 1.08, cy - ry * 0.35); ctx.curve_to(-rx * 1.1, cy - ry * 1.5, rx * 1.1, cy - ry * 1.5, rx * 1.08, cy - ry * 0.35); ctx.close_path()
            shape(ctx, lambda: (ctx.move_to(-rx * 1.08, cy - ry * 0.35), ctx.curve_to(-rx * 1.1, cy - ry * 1.5, rx * 1.1, cy - ry * 1.5, rx * 1.08, cy - ry * 0.35), ctx.close_path()), c)
            ctx.new_path(); ctx.rectangle(-rx * 1.12, cy - ry * 0.55, rx * 2.24, ry * 0.3); paint(ctx, shade(c, 0.88))
            for x in range(int(-rx), int(rx), 14): ctx.move_to(x, cy - ry * 0.55); ctx.line_to(x, cy - ry * 0.25); src(ctx, shade(c, 0.7)); ctx.set_line_width(2); ctx.stroke()
            ctx.arc(0, cy - ry * 1.25, rx * 0.25, 0, 6.3); paint(ctx, '#f4f0ea')
        elif name == 'pilot':
            c = col or '#1f2a44'
            ctx.new_path(); ellipse(ctx, 0, cy - ry * 0.72, rx * 1.15, ry * 0.32); paint(ctx, c)
            ctx.new_path(); ctx.rectangle(-rx * 0.95, cy - ry * 0.82, rx * 1.9, ry * 0.2); paint(ctx, '#d4a73a')
            ctx.new_path(); ctx.move_to(-rx * 0.9, cy - ry * 0.62); ctx.curve_to(-rx * 0.5, cy - ry * 0.4, rx * 0.5, cy - ry * 0.4, rx * 0.9, cy - ry * 0.62); src(ctx, '#111111'); ctx.set_line_width(12); ctx.stroke()
            ellipse(ctx, 0, cy - ry * 0.9, 18, 14); src(ctx, '#e8c547'); ctx.fill()
        elif name == 'sunhat':
            c = col or '#e9d3a2'
            ellipse(ctx, 0, cy - ry * 0.72, rx * 1.9, ry * 0.32); paint(ctx, c)
            ctx.new_path(); ctx.move_to(-rx * 0.85, cy - ry * 0.75); ctx.curve_to(-rx * 0.85, cy - ry * 1.5, rx * 0.85, cy - ry * 1.5, rx * 0.85, cy - ry * 0.75); ctx.close_path(); paint(ctx, c)
            ctx.rectangle(-rx * 0.86, cy - ry * 0.95, rx * 1.72, ry * 0.16); src(ctx, '#d46a6a'); ctx.fill()
        elif name == 'cap':
            c = col or '#2f6db3'
            ctx.new_path(); ctx.move_to(-rx * 1.05, cy - ry * 0.45); ctx.curve_to(-rx * 1.08, cy - ry * 1.45, rx * 1.08, cy - ry * 1.45, rx * 1.05, cy - ry * 0.45); ctx.close_path(); paint(ctx, c)
            ellipse(ctx, rx * 0.4, cy - ry * 0.45, rx * 0.95, ry * 0.14, 0.05); paint(ctx, shade(c, 0.8))

    # ------------------------------------------------------------------------------------------ dog
    def _dog(self, ctx, t, talk, st):
        c = self.s.get('fur', self.s.get('color', '#d9a05b')); light = tint(c, 0.45); dark = shade(c, 0.7)
        emo = st.get('emotion') or 'happy'
        wag = math.sin(t * (14 if emo in ('happy', 'laugh', 'love') or talk > 0.1 else 4)) * 0.5
        ctx.save(); ctx.translate(-170, -150); ctx.rotate(-0.9 + wag)
        ctx.new_path(); limb(ctx, [(0, 0), (-60, -60), (-90, -150)], [30, 24, 12], c)
        ctx.restore()
        fat = 1.32 if self.s.get('build') == 'chubby' else 1.0                         # "build": "chubby" for a round dog
        shape(ctx, lambda: ellipse(ctx, -50 - 18 * (fat - 1), -150 - 8 * (fat - 1), 150 * fat, 140 * (1 + (fat - 1) * 0.35)), c)   # haunch
        shape(ctx, lambda: ellipse(ctx, 50, -270, 115 * fat, 175 * (1 + (fat - 1) * 0.15)), c)                                   # chest
        ellipse(ctx, 70, -250, 62 * fat, 120); src(ctx, light); ctx.fill()
        for x in (10, 110):                                                             # front legs + paws
            ctx.new_path(); limb(ctx, [(x, -260), (x + 2, -60)], [30, 26], c)
            ellipse(ctx, x + 6, -24, 42, 26); paint(ctx, light)
            for k in (-1, 0, 1): ctx.move_to(x + 6 + k * 13, -40); ctx.line_to(x + 6 + k * 13, -16); src(ctx, dark); ctx.set_line_width(2.5); ctx.stroke()
        ellipse(ctx, -150, -50, 60, 34); paint(ctx, c)
        if self.s.get('collar'):
            ctx.new_path(); ctx.move_to(-35, -395); ctx.curve_to(10, -360, 110, -360, 150, -395); src(ctx, self.s['collar']); ctx.set_line_width(22); ctx.stroke()
            ellipse(ctx, 60, -360, 16, 18); src(ctx, '#e8c547'); ctx.fill()
        hx, hy, r = 55, -470, 120
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(0.12 * st.get('look', 0.0) + (0.15 if emo in ('sad', 'cry', 'worried') else 0)); ctx.translate(-hx, -hy)
        for s in (-1, 1):   # floppy ears
            ctx.save(); ctx.translate(hx + s * r * 0.85, hy - r * 0.45); ctx.rotate(s * (0.25 + 0.08 * math.sin(t * 5 + s)))
            ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(s * 50, 20, s * 60, 140, s * 20, 170); ctx.curve_to(-s * 10, 150, -s * 20, 60, 0, 0); paint(ctx, dark); ctx.restore()
        shape(ctx, lambda: ellipse(ctx, hx, hy, r, r * 0.92), c)
        ellipse(ctx, hx, hy + 50, r * 0.6, r * 0.42); paint(ctx, light)                 # muzzle
        ellipse(ctx, hx, hy + 18, 26, 18); src(ctx, '#231815'); ctx.fill()             # nose
        ellipse(ctx, hx - 8, hy + 12, 8, 5); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
        look = st.get('look', 0.0); blink = ((t + self.seed) % 4.3 < 0.11)
        for s in (-1, 1):
            self._eye(ctx, hx + s * 46, hy - 30, 19, 14, s, look, blink, emo if emo in ('happy', 'sad', 'surprised', 'neutral', 'worried') else 'neutral', t, self.s.get('eyes', '#4a2c16'))
            by = hy - 72 - 8 * talk; inner = {'sad': -10, 'cry': -12, 'worried': -8, 'angry': 10}.get(emo, 0)
            ctx.move_to(hx + s * 30, by + inner); ctx.line_to(hx + s * 60, by - inner * 0.5); src(ctx, dark, 0.5); ctx.set_line_width(6); ctx.stroke()
        op = clamp(talk * 1.4 + (0.35 if emo in ('happy', 'laugh') else 0))   # talk = barking (dogs never speak)
        my = hy + 46
        ctx.new_path(); ctx.move_to(hx, my - 8); ctx.line_to(hx, my + 4); src(ctx, '#231815'); ctx.set_line_width(4); ctx.stroke()
        if op > 0.1:
            h = 14 + 40 * op
            ctx.new_path(); ctx.move_to(hx - 40, my + 4); ctx.curve_to(hx - 30, my + 4 + h, hx + 30, my + 4 + h, hx + 40, my + 4); ctx.close_path(); paint(ctx, '#5c1f22', '#231815')
            ctx.new_path(); ellipse(ctx, hx, my + 4 + h * 0.7, 20, 10 + h * 0.35); src(ctx, '#e0727a'); ctx.fill()
        else:
            for s in (-1, 1): ctx.move_to(hx, my + 4); ctx.curve_to(hx + s * 14, my + 18, hx + s * 30, my + 14, hx + s * 38, my + 2); src(ctx, '#231815'); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
