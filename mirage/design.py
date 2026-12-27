"""Unique on-screen design for every Mirage upload (Sello, 10 Dec 2026: "each video must be unique, including art work,
where artist name and song are placed in the video, including text type, color, etc.").

A design is a dict: layout (where the act, title, style line and equalizer sit), badge (how the act's name is drawn),
title font + label font, palette, equalizer style, text case, stroke. `choose()` picks one deterministically from the
release id and never repeats a full design already used (ledger + specs), and also avoids the layout, title font and
palette of the last 3 releases. song_release.py build stores it in the spec ("design") and passes it to video.py /
video_short.py, which call `render()` for the still overlay and `draw_eq()` for every equalizer frame.

Fonts are open-licence Google Fonts fetched from GitHub on first use (gitignored, like the old two).
"""
import json, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(os.path.dirname(HERE), 'djvelvetgrey', 'fonts')
GF = 'https://raw.githubusercontent.com/google/fonts/main/'
FONT_URLS = {
    'IBMPlexSans-SemiBold.ttf': 'https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-SemiBold.ttf',
    'SourceSerif4-Bold.ttf': 'https://raw.githubusercontent.com/adobe-fonts/source-serif/release/TTF/SourceSerif4-Bold.ttf',
    'Anton-Regular.ttf': GF + 'ofl/anton/Anton-Regular.ttf', 'BebasNeue-Regular.ttf': GF + 'ofl/bebasneue/BebasNeue-Regular.ttf',
    'ArchivoBlack-Regular.ttf': GF + 'ofl/archivoblack/ArchivoBlack-Regular.ttf', 'AbrilFatface-Regular.ttf': GF + 'ofl/abrilfatface/AbrilFatface-Regular.ttf',
    'Pacifico-Regular.ttf': GF + 'ofl/pacifico/Pacifico-Regular.ttf', 'Righteous-Regular.ttf': GF + 'ofl/righteous/Righteous-Regular.ttf',
    'Lobster-Regular.ttf': GF + 'ofl/lobster/Lobster-Regular.ttf', 'DMSerifDisplay-Regular.ttf': GF + 'ofl/dmserifdisplay/DMSerifDisplay-Regular.ttf',
    'Bungee-Regular.ttf': GF + 'ofl/bungee/Bungee-Regular.ttf', 'PermanentMarker-Regular.ttf': GF + 'apache/permanentmarker/PermanentMarker-Regular.ttf',
    'Poppins-Bold.ttf': GF + 'ofl/poppins/Poppins-Bold.ttf', 'Poppins-SemiBold.ttf': GF + 'ofl/poppins/Poppins-SemiBold.ttf',
    'Poppins-ExtraBold.ttf': GF + 'ofl/poppins/Poppins-ExtraBold.ttf', 'Shrikhand-Regular.ttf': GF + 'ofl/shrikhand/Shrikhand-Regular.ttf',
    'YesevaOne-Regular.ttf': GF + 'ofl/yesevaone/YesevaOne-Regular.ttf', 'AlfaSlabOne-Regular.ttf': GF + 'ofl/alfaslabone/AlfaSlabOne-Regular.ttf',
    'RussoOne-Regular.ttf': GF + 'ofl/russoone/RussoOne-Regular.ttf', 'KaushanScript-Regular.ttf': GF + 'ofl/kaushanscript/KaushanScript-Regular.ttf',
    'Barlow-SemiBold.ttf': GF + 'ofl/barlow/Barlow-SemiBold.ttf', 'BarlowCondensed-SemiBold.ttf': GF + 'ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf',
    'PlayfairDisplaySC-Bold.ttf': GF + 'ofl/playfairdisplaysc/PlayfairDisplaySC-Bold.ttf', 'CaveatBrush-Regular.ttf': GF + 'ofl/caveatbrush/CaveatBrush-Regular.ttf',
    'BowlbyOne-Regular.ttf': GF + 'ofl/bowlbyone/BowlbyOne-Regular.ttf', 'Staatliches-Regular.ttf': GF + 'ofl/staatliches/Staatliches-Regular.ttf',
    'FjallaOne-Regular.ttf': GF + 'ofl/fjallaone/FjallaOne-Regular.ttf',
}
TITLE_FONTS = ['SourceSerif4-Bold.ttf', 'Anton-Regular.ttf', 'BebasNeue-Regular.ttf', 'ArchivoBlack-Regular.ttf', 'AbrilFatface-Regular.ttf',
               'Pacifico-Regular.ttf', 'Righteous-Regular.ttf', 'Lobster-Regular.ttf', 'DMSerifDisplay-Regular.ttf', 'Bungee-Regular.ttf',
               'PermanentMarker-Regular.ttf', 'Poppins-ExtraBold.ttf', 'Shrikhand-Regular.ttf', 'YesevaOne-Regular.ttf', 'AlfaSlabOne-Regular.ttf',
               'RussoOne-Regular.ttf', 'KaushanScript-Regular.ttf', 'PlayfairDisplaySC-Bold.ttf', 'CaveatBrush-Regular.ttf',
               'BowlbyOne-Regular.ttf', 'Staatliches-Regular.ttf', 'FjallaOne-Regular.ttf']
LABEL_FONTS = ['IBMPlexSans-SemiBold.ttf', 'Poppins-SemiBold.ttf', 'Poppins-Bold.ttf', 'Barlow-SemiBold.ttf', 'BarlowCondensed-SemiBold.ttf']
# name: (title, accent, panel RGBA, label)
PALETTES = {
    'lavender': ((255, 255, 255), (190, 140, 255), (18, 8, 32, 165), (235, 225, 255)),
    'ivory_gold': ((255, 248, 235), (232, 178, 58), (20, 14, 6, 170), (245, 230, 200)),
    'coral': ((255, 255, 255), (255, 111, 97), (40, 12, 10, 160), (255, 220, 210)),
    'aqua': ((240, 255, 255), (0, 212, 200), (4, 30, 36, 165), (190, 245, 240)),
    'magenta': ((255, 240, 250), (255, 60, 172), (36, 4, 28, 165), (255, 200, 235)),
    'lime': ((250, 255, 235), (190, 255, 60), (16, 26, 4, 165), (225, 255, 190)),
    'sunset': ((255, 236, 210), (255, 140, 40), (40, 16, 4, 165), (255, 210, 170)),
    'mint': ((235, 255, 245), (80, 230, 160), (4, 30, 20, 165), (200, 245, 225)),
    'scarlet': ((255, 245, 240), (235, 40, 60), (30, 4, 8, 170), (255, 205, 205)),
    'sky': ((245, 250, 255), (90, 170, 255), (6, 16, 36, 165), (205, 225, 255)),
    'rose_gold': ((255, 236, 230), (230, 150, 130), (36, 16, 14, 165), (250, 215, 205)),
    'electric': ((255, 255, 255), (120, 90, 255), (10, 6, 40, 170), (210, 200, 255)),
    'teal_peach': ((255, 250, 240), (0, 175, 175), (4, 26, 26, 165), (255, 200, 150)),
    'gold_black': ((255, 210, 90), (255, 255, 255), (0, 0, 0, 175), (255, 235, 180)),
    'candy': ((255, 185, 220), (80, 230, 255), (30, 6, 30, 165), (255, 225, 240)),
    'sand': ((250, 240, 220), (210, 160, 100), (36, 26, 14, 165), (240, 225, 200)),
}
LAYOUTS = {'video': ['classic', 'left', 'right', 'top', 'split', 'card'], 'short': ['classic', 'left', 'right', 'card']}
BADGES = ['pill', 'bar', 'outline', 'plain']
EQS = ['bars', 'mirror', 'thin', 'dots']
CASES = ['title', 'upper']
LEGACY = {'layout': 'classic', 'badge': 'pill', 'title_font': 'SourceSerif4-Bold.ttf', 'label_font': 'IBMPlexSans-SemiBold.ttf',
          'palette': 'lavender', 'eq': 'bars', 'case': 'title', 'stroke': False, 'title_accent': False}
LABEL = 'Mirage Tropical Records'


def font(name, size):
    p = os.path.join(FONT_DIR, name)
    if not os.path.exists(p):
        os.makedirs(FONT_DIR, exist_ok=True)
        subprocess.run(['curl', '-sSLf', '--retry', '5', '-o', p, FONT_URLS[name]], check=True)
    return ImageFont.truetype(p, size)


def sig(d):
    return '|'.join(str(d.get(k)) for k in ('layout', 'badge', 'title_font', 'palette', 'eq', 'case'))


def used_designs():
    out = []
    try:
        for r in json.load(open(os.path.join(HERE, 'ledger.json')))['releases']:
            if r.get('design'): out.append((r['release'], r['design']))
    except Exception: pass
    d = os.path.join(HERE, 'songs')
    for f in sorted(os.listdir(d)):
        try: s = json.load(open(os.path.join(d, f)))
        except Exception: continue
        if s.get('design') and s.get('status') != 'dropped': out.append((s['id'], s['design']))
    seen, res = set(), []
    for rid, x in sorted(out):
        if rid not in seen: seen.add(rid); res.append(x)
    return res


def choose(rid, fmt):
    used = used_designs(); sigs = {sig(x) for x in used}; recent = used[-3:]
    rng = random.Random(f'{rid}:{fmt}')
    for attempt in range(2000):
        d = {'layout': rng.choice(LAYOUTS[fmt]), 'badge': rng.choice(BADGES), 'title_font': rng.choice(TITLE_FONTS),
             'label_font': rng.choice(LABEL_FONTS), 'palette': rng.choice(list(PALETTES)), 'eq': rng.choice(EQS),
             'case': rng.choice(CASES), 'stroke': rng.random() < .4, 'title_accent': rng.random() < .3, 'format': fmt}
        if sig(d) in sigs: continue
        if attempt < 1500 and any(d[k] == r.get(k) for r in recent for k in ('layout', 'title_font', 'palette')): continue
        return d
    raise SystemExit('design: no unused design left')


# ---------------------------------------------------------------- drawing helpers
def _text(ov, xy, s, f, fill, anchor, stroke=0, stroke_fill=(0, 0, 0, 200), shadow=True):
    if shadow:
        sh = Image.new('RGBA', ov.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, 175), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 175))
        ov = Image.alpha_composite(ov, sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(ov).text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)
    return ov


def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur)
    if len(lines) == 2 and len(words) > 2:   # balance two lines (no lone last word)
        best = min(range(1, len(words)), key=lambda k: max(d.textlength(' '.join(words[:k]), font=f), d.textlength(' '.join(words[k:]), font=f)))
        lines = [' '.join(words[:best]), ' '.join(words[best:])]
    return lines


def _grad(W, H, top=0.0, bottom=0.0, left=0.0, right=0.0):
    y = np.arange(H)[:, None].astype(float); x = np.arange(W)[None, :].astype(float)
    a = np.zeros((H, W))
    if bottom: a += np.clip((y - H * (1 - bottom)) / (H * bottom), 0, 1) ** 1.2 * 200
    if top: a += np.clip((H * top - y) / (H * top), 0, 1) * 130
    if left: a += np.clip((W * left - x) / (W * left), 0, 1) ** 1.3 * 150
    if right: a += np.clip((x - W * (1 - right)) / (W * right), 0, 1) ** 1.3 * 150
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = np.clip(a, 0, 215).astype(np.uint8)
    return Image.fromarray(g, 'RGBA')


def badge(ov, d, artist, x, y, align, scale):
    """The act's name + 'Mirage Tropical Records'. align: 'c' (x = centre), 'l' (x = left edge), 'r' (x = right edge)."""
    tc, ac, pc, lc = PALETTES[d['palette']]
    up = artist.upper()
    name = '  '.join(up) if d['case'] == 'upper' or d['badge'] == 'pill' else up
    fb = font(d['label_font'], int((40 if len(artist) <= 16 else 34) * scale)); fr = font(d['label_font'], int(25 * scale))
    tmp = ImageDraw.Draw(ov)
    bw, rw = tmp.textlength(name, font=fb), tmp.textlength(LABEL, font=fr)
    pw, ph = int(max(bw, rw) + 90 * scale), int(146 * scale)
    x0 = int(x - pw / 2 if align == 'c' else (x if align == 'l' else x - pw)); y0 = int(y); cx = x0 + pw / 2
    if d['badge'] in ('pill', 'outline', 'bar'):
        layer = Image.new('RGBA', ov.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
        if d['badge'] == 'pill':
            dl.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=int(30 * scale), fill=pc, outline=ac + (110,), width=2)
        elif d['badge'] == 'outline':
            dl.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=int(8 * scale), fill=(0, 0, 0, 70), outline=ac + (235,), width=max(3, int(4 * scale)))
        else:   # bar: a solid accent block behind the name, label underneath on a dark strip
            dl.rectangle([x0, y0, x0 + pw, y0 + int(ph * .58)], fill=ac + (235,))
            dl.rectangle([x0, y0 + int(ph * .58), x0 + pw, y0 + ph], fill=pc)
        ov = Image.alpha_composite(ov, layer)
    yb, yl, yr = y0 + ph * .33, y0 + ph * .58, y0 + ph * .79
    dark = sum(ac) > 560   # bar text colour on a light accent
    namefill = ((20, 20, 20, 255) if dark else (255, 255, 255, 255)) if d['badge'] == 'bar' else tc + (255,)
    ov = _text(ov, (cx, yb), name, fb, namefill, 'mm', shadow=d['badge'] != 'bar')
    if d['badge'] in ('pill', 'plain'):
        ImageDraw.Draw(ov).line([(cx - 70 * scale, yl), (cx + 70 * scale, yl)], fill=ac + (235,), width=max(2, int(3 * scale)))
    ov = _text(ov, (cx, yr), LABEL, fr, lc + (240,), 'mm')
    return ov, (x0, y0, pw, ph)


def _title_lines(d, ov, title, maxw, size0, smin, maxlines):
    t = title.upper() if d['case'] == 'upper' else title
    dd = ImageDraw.Draw(ov); size = size0
    while True:
        ft = font(d['title_font'], size); lines = _wrap(dd, t, ft, maxw)
        if (len(lines) <= maxlines and max(dd.textlength(l, font=ft) for l in lines) <= maxw) or size <= smin: break
        size -= 4
    return ft, lines, int(size * 1.15)


def render(fmt, W, H, d, title, artist, label):
    """Still overlay. Returns (overlay RGBA, eq box (x, y, w, h), title_top)."""
    d = dict(LEGACY, **(d or {}))
    tc, ac, pc, lc = PALETTES[d['palette']]
    tfill = (ac if d['title_accent'] else tc) + (255,)
    stroke = 3 if d['stroke'] else 0
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L = d['layout']
    short = fmt == 'short'
    fl = font(d['label_font'], 36 if short else 32)
    if short:
        ov = Image.alpha_composite(ov, _grad(W, H, top=.16, bottom=.48))
        margin = 90; tsize, maxw = 104, W - 160
        align = {'classic': 'c', 'card': 'c', 'left': 'l', 'right': 'r'}[L]
        bx = {'c': W / 2, 'l': margin, 'r': W - margin}[align]
        ov, _ = badge(ov, d, artist, bx, 110, align, 1.05)
        ft, lines, lh = _title_lines(d, ov, title, maxw if align == 'c' else W - 2 * margin, tsize, 66, 2)
        base = 1430
    else:
        sides = {'left': dict(left=.55, bottom=.5), 'right': dict(right=.55, bottom=.5), 'top': dict(top=.3, bottom=.3), 'split': dict(top=.2, bottom=.45)}
        ov = Image.alpha_composite(ov, _grad(W, H, **sides.get(L, dict(top=.18, bottom=.55))))
        margin = 100
        align = {'classic': 'c', 'card': 'c', 'top': 'c', 'left': 'l', 'right': 'r', 'split': 'r'}[L]
        if L == 'top': ov, _ = badge(ov, d, artist, W / 2, H - 190, 'c', .95)
        elif L == 'split': ov, _ = badge(ov, d, artist, margin, 50, 'l', .95)
        elif L in ('left', 'right'): ov, _ = badge(ov, d, artist, margin if L == 'left' else W - margin, 50, L[0], .95)
        else: ov, _ = badge(ov, d, artist, W / 2, 26, 'c', 1.0)
        maxw = (W - 400) if align == 'c' else 1100
        ft, lines, lh = _title_lines(d, ov, title, maxw, 100 if L != 'top' else 92, 60, 1 if L in ('classic', 'top', 'card') else 2)
        base = 150 if L == 'top' else 875
    tx = {'c': W / 2, 'l': margin, 'r': W - margin}[align]; anc = {'c': 'mm', 'l': 'lm', 'r': 'rm'}[align]
    y0 = base if (not short and L == 'top') else base - lh * (len(lines) - 1)
    if L == 'card':   # frosted card behind title + style line
        dd = ImageDraw.Draw(ov); tw = max(dd.textlength(l, font=ft) for l in lines)
        cw, chh = tw + 140, lh * len(lines) + 120
        cx0, cy0 = W / 2 - cw / 2, y0 - lh / 2 - 40
        layer = Image.new('RGBA', ov.size, (0, 0, 0, 0)); ImageDraw.Draw(layer).rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + chh], radius=28, fill=pc, outline=ac + (160,), width=3)
        ov = Image.alpha_composite(ov, layer)
    for i, ln in enumerate(lines):
        ov = _text(ov, (tx, y0 + i * lh), ln, ft, tfill, anc, stroke=stroke)
    ly = y0 + (len(lines) - 1) * lh + lh * .5 + (40 if short else 34)
    ov = _text(ov, (tx, ly), label, fl, lc + (215,), anc)
    title_top = y0 - lh // 2
    # equalizer box
    style = d['eq']
    BH = 110 if short else 120
    if short:
        BW = 860; ex = (W - BW) // 2; ey = title_top - 40 - BH
    elif L == 'top':
        BW = 1000; ex = (W - BW) // 2; ey = H - 190 - 40 - BH
    elif L == 'split':
        BW = 560; ex = margin; ey = H - 70 - BH
    elif L in ('left', 'right'):
        BW = 860; ex = margin if L == 'left' else W - margin - BW; ey = title_top - 40 - BH
    else:
        BW = 1000; ex = (W - BW) // 2; ey = title_top - 40 - BH
    if style == 'mirror': BH = int(BH * .8)
    return ov, (int(ex), int(ey), int(BW), int(BH)), title_top


def eq_bands(style, BW):
    """Number of bands, bar width and gap for an equalizer of width BW."""
    if style == 'thin': nb, bw = 64, 5
    elif style == 'dots': nb, bw = 32, 14
    else: nb, bw = 40, 16
    gap = max(2, (BW - nb * bw) // max(1, nb - 1))
    return nb, bw, gap


def draw_eq(vals, BW, BH, d):
    d = dict(LEGACY, **(d or {}))
    style = d['eq']; tc, ac, pc, lc = PALETTES[d['palette']]
    col = (ac if style in ('mirror', 'dots') else tc) + (215,)
    nb, bw, gap = eq_bands(style, BW)
    im = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i in range(nb):
        v = float(vals[i * len(vals) // nb]) if len(vals) != nb else float(vals[i])
        x = i * (bw + gap)
        if style == 'mirror':      # bars rising from a baseline
            h = 5 + v * (BH - 8); dr.rounded_rectangle([x, BH - h, x + bw - 1, BH - 1], radius=4, fill=col)
        elif style == 'dots':      # stacked dots
            n = 1 + int(v * (BH // (bw + 3) - 1))
            for k in range(n):
                cy = BH / 2 + (k - (n - 1) / 2) * (bw + 3)
                dr.ellipse([x, cy - bw / 2, x + bw - 1, cy + bw / 2 - 1], fill=col)
        else:                       # centred bars (thin or normal)
            h = 6 + v * (BH - 14); dr.rounded_rectangle([x, BH / 2 - h / 2, x + bw - 1, BH / 2 + h / 2], radius=min(7, bw // 2), fill=col)
    return im


if __name__ == '__main__':   # preview: python3 mirage/design.py mtr071 video out.png "Song Title" "Act Name" "Deep House"
    import sys
    rid, fmt, outp, t, a, lab = sys.argv[1:7]
    W, H = (1920, 1080) if fmt == 'video' else (1080, 1920)
    d = choose(rid, fmt); print(json.dumps(d))
    ov, (ex, ey, bw, bh), _ = render(fmt, W, H, d, t, a, lab)
    bg = Image.new('RGBA', (W, H), (70, 110, 140, 255)); bg.alpha_composite(ov)
    bg.alpha_composite(draw_eq(np.random.default_rng(0).random(64), bw, bh, d), (ex, ey))
    bg.convert('RGB').save(outp)
