"""DJ Velvet Purple / Mirage Tropical Records Short (9:16): one photo (credit in the description only), slow zoom, title, live equalizer.

    python3 video.py --image photo.jpg --audio track.wav --title "Name" --style chill|deep \
                     --credit "Photo: Jane Doe / Unsplash" --out out.mp4

1080x1920 (9:16) at 24 fps, same length as the audio, sized to stay under ~27 MB.
"""
import argparse, json, subprocess, os, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile

W, H, FPS = 1080, 1920, 24
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), 'djvelvetgrey', 'fonts')
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'djvelvetgrey', 'v2'))
try:
    import styles as _S
    STYLE_LABEL = {k: v['label'] for k, v in list(_S.STYLES.items()) + list(getattr(_S, 'EXTRA_STYLES', {}).items())}
    STYLE_LABEL.update({a: _S.STYLES[b]['label'] for a, b in _S.ALIASES.items()})
except Exception:
    STYLE_LABEL = {}
STYLE_LABEL.setdefault('chill', 'Melodic House')
STYLE_LABEL.update({'amapiano': 'Amapiano', 'rnb': 'R&B', 'hiphop': 'Hip Hop'})   # 10 Dec 2026 (Sello)


FONT_URLS = {'IBMPlexSans-SemiBold.ttf': 'https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-SemiBold.ttf',
             'IBMPlexSans-Bold.ttf': 'https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-Bold.ttf',
             'SourceSerif4-Bold.ttf': 'https://raw.githubusercontent.com/adobe-fonts/source-serif/release/TTF/SourceSerif4-Bold.ttf'}


def font(name, size):
    p = os.path.join(FONTS, name)
    if not os.path.exists(p) and name in FONT_URLS:      # fonts are gitignored: fetch on a fresh clone
        import subprocess; os.makedirs(FONTS, exist_ok=True)
        subprocess.run(['curl', '-sSLf', '--retry', '5', '-o', p, FONT_URLS[name]], check=True)
    return ImageFont.truetype(p, size)


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur)
    return lines


VOCALS = False
ARTIST = 'DJ Velvet Purple'          # set from --artist (the act song_release.py next picks from mirage/artists.json)


def brand_badge(ov, cx, top, scale=1.0):
    """'DJ VELVET PURPLE' + 'Mirage Tropical Records' on a dark frosted pill with a purple rule and soft text shadow,
    so the brand stays legible on bright skies and white sand (Sello, 23 Oct)."""
    fb = font('IBMPlexSans-SemiBold.ttf', int((40 if len(ARTIST) <= 16 else 34) * scale)); fr = font('IBMPlexSans-SemiBold.ttf', int(26 * scale))
    brand = '  '.join(ARTIST.upper())
    tmp = ImageDraw.Draw(ov)
    bw = tmp.textlength(brand, font=fb); rw = tmp.textlength('Mirage Tropical Records', font=fr)
    pw, ph = int(max(bw, rw) + 90 * scale), int(150 * scale)
    x0, y0 = int(cx - pw / 2), int(top)
    pill = Image.new('RGBA', ov.size, (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle([x0 - 6, y0 - 6, x0 + pw + 6, y0 + ph + 6], radius=int(36 * scale), fill=(0, 0, 0, 90))
    pill = pill.filter(ImageFilter.GaussianBlur(10 * scale))
    dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=int(30 * scale), fill=(18, 8, 32, 165), outline=(190, 140, 255, 110), width=2)
    ov = Image.alpha_composite(ov, pill)
    yb, yl, yr = y0 + ph * .33, y0 + ph * .58, y0 + ph * .78
    sh = Image.new('RGBA', ov.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((cx, yb + 2), brand, font=fb, fill=(0, 0, 0, 200), anchor='mm')
    ds.text((cx, yr + 2), 'Mirage Tropical Records', font=fr, fill=(0, 0, 0, 200), anchor='mm')
    ov = Image.alpha_composite(ov, sh.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(ov)
    d.text((cx, yb), brand, font=fb, fill=(255, 255, 255, 255), anchor='mm')
    d.line([(cx - 70 * scale, yl), (cx + 70 * scale, yl)], fill=(190, 140, 255, 235), width=max(2, int(3 * scale)))
    d.text((cx, yr), 'Mirage Tropical Records', font=fr, fill=(235, 225, 255, 240), anchor='mm')
    return ov


def overlay(title, style, credit):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # soft dark gradients top and bottom for legibility
    grad = np.zeros((H, W, 4), np.uint8)
    y = np.arange(H)[:, None]
    a = np.clip((y - H * .52) / (H * .48), 0, 1) ** 1.3 * 190 + np.clip((H * .16 - y) / (H * .16), 0, 1) * 120
    grad[..., 3] = a.astype(np.uint8)
    ov = Image.alpha_composite(ov, Image.fromarray(grad, 'RGBA'))
    ov = brand_badge(ov, W / 2, 110, 1.05)
    d = ImageDraw.Draw(ov)
    # title
    size = 104
    while True:
        ft = font('SourceSerif4-Bold.ttf', size)
        lines = wrap(d, title, ft, W - 160)
        if len(lines) <= 2 or size <= 70: break
        size -= 6
    lh = int(size * 1.12)
    y0 = 1430 - lh * (len(lines) - 1)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    for i, ln in enumerate(lines):
        ds.text((W / 2, y0 + i * lh + 4), ln, font=ft, fill=(0, 0, 0, 170), anchor='mm')
    ov = Image.alpha_composite(ov, shadow.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(ov)
    for i, ln in enumerate(lines):
        d.text((W / 2, y0 + i * lh), ln, font=ft, fill=(255, 255, 255, 255), anchor='mm')
    fl = font('IBMPlexSans-SemiBold.ttf', 36)
    d.text((W / 2, 1430 + lh * .5 + 40), STYLE_LABEL.get(style, style.replace('_', ' ').title()).replace(' (Instrumental)', '') + ('' if VOCALS else '  ·  Instrumental'), font=fl, fill=(255, 255, 255, 200), anchor='mm')
    fc = font('IBMPlexSans-SemiBold.ttf', 28)
    pass  # photo credit lives in the description only (Sello, 23 Oct)
    # d.text((W / 2, H - 70), credit, font=fc, fill=(255, 255, 255, 190), anchor='mm')
    return ov, y0 - lh // 2


def bands(audio_path, nframes, nb=40):
    sr, x = wavfile.read(audio_path)
    m = x.astype(np.float32).mean(1) / 32768
    hop = sr / FPS; win = 2048
    edges = np.geomspace(40, 12000, nb + 1)
    freqs = np.fft.rfftfreq(win, 1 / sr)
    idx = [(np.searchsorted(freqs, edges[i]), max(np.searchsorted(freqs, edges[i + 1]), np.searchsorted(freqs, edges[i]) + 1)) for i in range(nb)]
    hann = np.hanning(win)
    out = np.zeros((nframes, nb))
    for f in range(nframes):
        c = int(f * hop)
        seg = m[max(0, c - win // 2):c + win // 2]
        if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
        sp = np.abs(np.fft.rfft(seg * hann))
        out[f] = [sp[a:b].mean() for a, b in idx]
    out = np.log10(out + 1e-4)
    lo, hi = np.percentile(out, 25, axis=0), np.percentile(out, 99.5, axis=0)
    out = np.clip((out - lo) / (hi - lo + 1e-9), 0, 1) ** 1.7
    for f in range(1, nframes):  # fast attack, slow release
        out[f] = np.maximum(out[f], out[f - 1] * 0.82)
    return out


class Karaoke:
    """On-screen lyrics (GUIDE "Lyrics on screen"): the current line, words lighting up gold as they are sung."""
    FS, MAXW, PAD = 64, W - 150, 26
    SUNG, TODO = (255, 214, 122), (255, 255, 255)

    def __init__(self, path):
        self.lines = [x for x in json.load(open(path)) if x['words']]
        self.f = font('IBMPlexSans-Bold.ttf', self.FS); self.lh = int(self.FS * 1.22)
        self.h = self.lh * 2 + 2 * self.PAD; self.cache = {}
        for k, x in enumerate(self.lines):     # on screen from just before the line until the next one (or 1.2 s after it ends)
            nxt = self.lines[k + 1]['s'] if k + 1 < len(self.lines) else 1e9
            x['on'] = x['s'] - 0.3; x['off'] = min(nxt - 0.12, x['e'] + 1.2)

    def layout(self, x):
        d = ImageDraw.Draw(Image.new('L', (1, 1))); sp = d.textlength(' ', font=self.f)
        rows, cur, cw = [], [], 0
        for j, (t, _, _) in enumerate(x['words']):
            w = d.textlength(t, font=self.f)
            if cur and cw + sp + w > self.MAXW: rows.append((cur, cw)); cur, cw = [], 0
            cur.append((j, t, w)); cw += (sp if len(cur) > 1 else 0) + w
        if cur: rows.append((cur, cw))
        if len(rows) == 2:                     # balance the two rows (no lone word on the second)
            items = rows[0][0] + rows[1][0]; ww = lambda r: sum(w for _, _, w in r) + sp * (len(r) - 1)
            cut = min(range(1, len(items)), key=lambda c: max(ww(items[:c]), ww(items[c:])))
            if max(ww(items[:cut]), ww(items[cut:])) <= self.MAXW: rows = [(items[:cut], ww(items[:cut])), (items[cut:], ww(items[cut:]))]
        if len(rows) > 2:                      # never more than two rows: shrink this line
            return None
        return rows, sp

    def image(self, k, nsung):
        key = (k, nsung)
        if key in self.cache: return self.cache[key]
        x = self.lines[k]; lay = self.layout(x); f = self.f
        if lay is None:
            f = font('IBMPlexSans-Bold.ttf', int(self.FS * 0.8)); old = self.f; self.f = f; lay = self.layout(x); self.f = old
            if lay is None: lay = ([( [(j, t, 0) for j, (t, _, _) in enumerate(x['words'])], 0)], 0)
        rows, sp = lay
        im = Image.new('RGBA', (W, self.h), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, self.h), (0, 0, 0, 0))
        d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
        y0 = self.PAD + (self.lh * (2 - len(rows))) // 2
        for r, (row, rw) in enumerate(rows):
            xx = (W - rw) / 2; y = y0 + r * self.lh + self.lh / 2
            for j, t, w in row:
                ds.text((xx, y + 3), t, font=f, fill=(0, 0, 0, 230), anchor='lm')
                d.text((xx, y), t, font=f, fill=(self.SUNG + (255,)) if j < nsung else (self.TODO + (235,)), anchor='lm',
                       stroke_width=2, stroke_fill=(0, 0, 0, 120))
                xx += w + sp
        out = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), im)).copy()
        if len(self.cache) > 400: self.cache.clear()
        self.cache[key] = out
        return out

    def frame(self, t):
        for k, x in enumerate(self.lines):
            if x['on'] <= t < x['off']:
                nsung = sum(1 for _, s, _ in x['words'] if s <= t)
                a = min(1.0, (t - x['on']) / 0.2, (x['off'] - t) / 0.2)
                im = self.image(k, nsung)
                if a >= 0.999: return im
                im = im.copy(); im[..., 3] = (im[..., 3] * a).astype(np.uint8); return im
        return None


def main():
    ap = argparse.ArgumentParser()
    for k in ('image', 'audio', 'title', 'style', 'credit', 'out'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--artist', default='DJ Velvet Purple')
    ap.add_argument('--vocals', action='store_true', help='a sung song: the style line drops "Instrumental"')
    ap.add_argument('--design', help='JSON design from design.py (unique layout, fonts, colours, equalizer per release)')
    ap.add_argument('--aac', help='final AAC (.m4a) to copy into the MP4 unchanged (the stream QC measures)')
    ap.add_argument('--extra-image', action='append', default=[], help='more photos: the background rotates through all of them (slideshow.py)')
    ap.add_argument('--lyrics', help='timed lyric lines JSON on this audio\'s timeline: shows karaoke lyrics (lyrics_align.py)')
    a = ap.parse_args()
    global ARTIST, VOCALS; ARTIST = a.artist; VOCALS = a.vocals
    sr, x = wavfile.read(a.audio)
    dur = len(x) / sr
    nframes = int(round(dur * FPS))
    work = a.out + '.work'; os.makedirs(work, exist_ok=True)
    # 2x-resolution background keeps the slow zoom smooth (half-pixel steps)
    big = cover(Image.open(a.image).convert('RGB'), W * 2, H * 2)
    big = big.filter(ImageFilter.UnsharpMask(radius=3, percent=35, threshold=3))
    big.save(os.path.join(work, 'bg.png'))
    DES = json.loads(a.design) if a.design else None
    if DES:   # unique design per release (Sello, 10 Dec 2026)
        _sys.path.insert(0, HERE); import design as D
        label = STYLE_LABEL.get(a.style, a.style.replace('_', ' ').title()).replace(' (Instrumental)', '') + ('' if VOCALS else '  ·  Instrumental')
        ov, (EX, EY, EW, EH), title_top = D.render('short', W, H, DES, a.title, ARTIST, label)
    else:
        ov, title_top = overlay(a.title, a.style, a.credit)
    ov.save(os.path.join(work, 'ov.png'))
    bd = bands(a.audio, nframes)
    nb = bd.shape[1]; bar_w, gap, BHt = 14, 8, 110
    BWt = nb * bar_w + (nb - 1) * gap
    EQX = (W - BWt) // 2
    if DES: BWt, BHt, EQX = EW, EH, EX
    kar = Karaoke(a.lyrics) if a.lyrics else None
    bars_y = EY if DES else title_top - 40 - BHt
    # the piped layer: just the equalizer, or (with lyrics) a full-width strip with the lyric block above the equalizer
    if kar: PW, PH, PX, PY = W, kar.h + 24 + BHt, 0, bars_y - 24 - kar.h
    else: PW, PH, PX, PY = BWt, BHt, EQX, bars_y
    dx, dy = np.random.default_rng(len(a.title)).uniform(-1, 1, 2)
    # camera move varies per release (seeded by the title): slow zoom in, slow zoom out, or a sideways drift
    mode = ['zoom_in', 'zoom_out', 'drift'][sum(map(ord, a.title)) % 3]
    if mode == 'zoom_in':
        z = f"(1+0.12*(0.5-0.5*cos(PI*on/{nframes})))"
    elif mode == 'zoom_out':
        z = f"(1.12-0.10*(0.5-0.5*cos(PI*on/{nframes})))"
    else:
        z = "1.10"
    if mode == 'drift':
        sx = 1 if dx >= 0 else -1
        xs = f"(iw-iw/zoom)*(0.5+{0.42 * sx:.2f}*(on/{nframes}-0.5))"
        ys = "(ih-ih/zoom)/2"
    else:
        xs = f"(iw-iw/zoom)/2+{dx:.3f}*(iw-iw/zoom)/2*on/{nframes}"
        ys = f"(ih-ih/zoom)/2+{dy:.3f}*(ih-ih/zoom)/2*on/{nframes}"
    rotate = bool(a.extra_image)
    if rotate:
        _sys.path.insert(0, HERE); from slideshow import make_bg
        make_bg([a.image] + a.extra_image, W, H, FPS, dur, os.path.join(work, 'bg.mp4'), seed=a.title)
    fc = (("[0:v]format=rgba[bg];" if rotate else f"[0:v]zoompan=z='{z}':x='{xs}':y='{ys}':d=1:s={W}x{H}:fps={FPS},format=rgba[bg];") +
          f"[bg][1:v]overlay=0:0:format=auto[a];"
          f"[a][2:v]overlay=x={PX}:y={PY}:format=auto[b];"
          f"[b]fade=t=in:st=0:d=1,fade=t=out:st={dur - 2:.3f}:d=2,format=yuv420p[v]")
    cmd = ['ffmpeg', '-y', '-v', 'error',
           ] + (['-i', os.path.join(work, 'bg.mp4')] if rotate else ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', os.path.join(work, 'bg.png')]) + [
           '-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', os.path.join(work, 'ov.png'),
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', 'pipe:0',
           '-i', a.audio] + (['-i', a.aac] if a.aac else []) + ['-filter_complex', fc, '-map', '[v]', '-map', ('4:a' if a.aac else '3:a'),
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-maxrate', '1000k', '-bufsize', '2000k',
           ] + (['-c:a', 'copy'] if a.aac else ['-c:a', 'aac', '-b:a', '192k']) + ['-t', f'{dur:.3f}', '-movflags', '+faststart', a.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        if DES: im = D.draw_eq(bd[f], BWt, BHt, DES)
        else:
            im = Image.new('RGBA', (BWt, BHt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for i in range(nb):
                h = 6 + bd[f, i] * (BHt - 14)
                xx = i * (bar_w + gap)
                d.rounded_rectangle([xx, BHt / 2 - h / 2, xx + bar_w - 1, BHt / 2 + h / 2], radius=7, fill=(255, 255, 255, 205))
        if kar:
            st = np.zeros((PH, PW, 4), np.uint8); st[PH - BHt:, EQX:EQX + BWt] = np.asarray(im)
            ly = kar.frame(f / FPS)
            if ly is not None: st[:kar.h] = ly
            buf = st.tobytes()
        else: buf = im.tobytes()
        try: enc.stdin.write(buf)
        except BrokenPipeError: break
    enc.stdin.close()
    if enc.wait() != 0: raise SystemExit('ffmpeg failed')
    shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
