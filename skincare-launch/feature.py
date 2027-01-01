"""Product-feature renderer for the six skincare channels (launch rebuild and daily use).

    python3 skincare-launch/feature.py <features.json> [slug ...]   -> skincare-launch/out/feature/<slug>.{mp4,jpg,srt,json}

The 4K video contains only reviewed product images and the official site wordmark. A Short also carries captions of the narrator's
words in a free strip between the wordmark and the picture (Sello, 25 Dec 2026); a landscape video has no such strip, so it has none.
Title and product copy belong on the separate thumbnail and in the description.
Local timing files are for QA only.
Commission disclosure lives in the YouTube description only and is refused anywhere on screen or in narration.
American English; American female voices (af_*).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, f'{REPO}/acnemedicine'); sys.path.append(REPO)
import captions as on_screen  # noqa: E402
STRIP = 290   # the caption strip of a Short: two lines, never over the product
FPS = 30
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
BANNED = re.compile(r'commission|affiliate|moisturis|colour|licence|millilitre', re.I)


def F(size, w='SemiBold'):
    return ImageFont.truetype(INTER.format(w), size)


def img(path):
    p = path if os.path.isabs(path) else (f'{HERE}/store/{path}' if os.path.exists(f'{HERE}/store/{path}') else f'{HERE}/photos/{path}')
    im = ImageOps.exif_transpose(Image.open(p))
    if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info:  # cut-out packshots go on white (17 Dec 2026: 111520INT opened on black)
        im = im.convert('RGBA'); flat = Image.new('RGBA', im.size, (255, 255, 255, 255)); flat.alpha_composite(im); im = flat
    return im.convert('RGB')


def trim(im, pad=0.08):
    """Crop a white-background packshot to the product, with a little air."""
    diff = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0)
    bb = diff.getbbox() or (0, 0, *im.size)
    w, h = bb[2] - bb[0], bb[3] - bb[1]; p = int(max(w, h) * pad)
    return im.crop((max(0, bb[0] - p), max(0, bb[1] - p), min(im.width, bb[2] + p), min(im.height, bb[3] + p)))


def wrap(d, text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    return '\n'.join(out + [cur])


def shadow_card(size, radius, fill=(255, 255, 255, 255), blur=28, off=10, alpha=90):
    w, h = size; m = blur * 2
    sh = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle([m, m + off, m + w, m + h + off], radius, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    ImageDraw.Draw(sh).rounded_rectangle([m, m, m + w, m + h], radius, fill=fill)
    return sh, m


def product_card(pack, w, h, radius):
    card, m = shadow_card((w, h), radius)
    p = trim(pack); p.thumbnail((int(w * 0.84), int(h * 0.84)), Image.LANCZOS)
    card.paste(p, (m + (w - p.width) // 2, m + (h - p.height) // 2))
    return card, m


def thumbnail(v, path):
    """1280x720, one composition per channel (thumb_layout), always the store's own product photo."""
    ch = v['channel']; acc = tuple(v.get('accent') or ch['accent']); lay = v['thumb'].get('layout') or ch.get('thumb_layout', 'right'); W, H = 1280, 720
    pack = img(v['packshot']); tint = tuple(int(c + (255 - c) * 0.88) for c in acc)
    im = Image.new('RGB', (W, H), tint); d = ImageDraw.Draw(im)
    words = v['thumb']['text']; kicker = v['thumb']['kicker']
    packs = [pack] + [img(c['packshot']) for c in v.get('companions', [])]
    if len(packs) > 1:  # compare / routine: every product on its own card, in a row under the headline
        n = len(packs); cw = 360 if n == 2 else 300; gap = 40; row = n * cw + (n - 1) * gap
        # four arrangements, so consecutive compare/routine thumbnails differ (18 Dec 2026: every one had the same layout)
        x = {'left': 50, 'center': (W - row) // 2}.get(lay, W - 50 - row); y = 50 if lay == 'center' else H - cw - 50
        if lay == 'split': d.rectangle([0, 0, W, H], fill=acc)
        for i, pk in enumerate(packs):  # main product first (QA template-matches it)
            card, m = product_card(pk, cw, cw, 30); im.paste(card, (x + i * (cw + gap) - m, y - m), card)
        if n == 2:
            d.ellipse((x + cw + gap // 2 - 46, y + cw // 2 - 46, x + cw + gap // 2 + 46, y + cw // 2 + 46), fill=(20, 20, 22) if lay == 'split' else acc)
            d.text((x + cw + gap // 2, y + cw // 2), 'vs', font=F(44, 'Bold'), fill=(255, 255, 255), anchor='mm')
        white = (255, 255, 255); tx, ty, an = (W // 2, y + cw + 60, 'ma') if lay == 'center' else (60, 56, 'la')
        d.text((tx, ty), kicker, font=F(34, 'Bold'), fill=white if lay == 'split' else acc, anchor=an)
        d.text((tx, ty + 48), words, font=F(78, 'Bold'), fill=white if lay == 'split' else (20, 20, 22), anchor=an)
        d.text((tx, ty + 158), v['domain'], font=F(30, 'SemiBold'), fill=white if lay == 'split' else (70, 70, 74), anchor=an)  # clear of the cards
        d.rectangle([0, 0, W, 12], fill=acc)
        im.save(path, quality=92); return
    if lay in ('right', 'left'):
        cw = 560; card, m = product_card(pack, cw, cw, 34); cx = W - cw - 50 if lay == 'right' else 50
        im.paste(card, (cx - m, (H - cw) // 2 - m), card)
        tx = 60 if lay == 'right' else cw + 110; width = W - cw - 170
    elif lay == 'split':  # solid accent half with white type, product card on the tint half
        ImageDraw.Draw(im).rectangle([0, 0, W // 2 + 40, H], fill=acc)
        cw = 520; card, m = product_card(pack, cw, cw, 34); im.paste(card, (W - cw - 70 - m, (H - cw) // 2 - m), card)
        tx, width = 60, W // 2 - 60
    elif lay == 'center':
        cw = 430; card, m = product_card(pack, cw, cw, 34); im.paste(card, ((W - cw) // 2 - m, 230 - m), card)
        tx, width = None, W - 120
    else:  # photo: store lifestyle photo behind, product card bottom-right
        bg = ImageOps.fit(img(v['thumb']['photo']), (W, H), Image.LANCZOS, bleed=v['thumb'].get('bleed', 0), centering=tuple(v['thumb'].get('centering') or (0.5, 0.4)))
        im.paste(bg); xs = np.clip((0.78 - np.arange(W) / W) / 0.33, 0, 1) ** 0.9 * 215
        a = Image.fromarray(np.tile(xs.astype(np.uint8), (H, 1)), 'L')
        im.paste(Image.new('RGB', (W, H), (10, 10, 12)), (0, 0), a)
        cw = 400; card, m = product_card(pack, cw, cw, 30); im.paste(card, (W - cw - 50 - m, (H - cw) // 2 - m), card)
        tx, width = 60, 640
    d = ImageDraw.Draw(im)
    dark = lay not in ('photo', 'split')
    if tx is None:
        f = F(78, 'Bold'); d.text((W // 2, 70), kicker, font=F(34, 'Bold'), fill=acc, anchor='mm')
        d.text((W // 2, 150), words, font=f, fill=(20, 20, 22), anchor='mm')
    else:
        d.text((tx, 120), kicker, font=F(36, 'Bold'), fill=acc if dark else (255, 255, 255))
        f = F(84, 'Bold'); body = wrap(d, words, f, width)
        d.multiline_text((tx, 190), body, font=f, fill=(20, 20, 22) if dark else (255, 255, 255), spacing=8)
        bb = d.multiline_textbbox((tx, 190), body, font=f, spacing=8)
        pn = wrap(d, 'Dermalogica ' + v['product_name'], F(38, 'SemiBold'), width)
        d.multiline_text((tx, bb[3] + 28), pn, font=F(38, 'SemiBold'), fill=acc if dark else (255, 255, 255), spacing=6)
        d.text((tx, H - 80), f"{v['locality']}  ·  {v['domain']}", font=F(30, 'SemiBold'), fill=(70, 70, 74) if dark else (235, 235, 235))
    d.rectangle([0, 0, W, 12], fill=acc)
    im.save(path, quality=92)


def check_text(v):
    for sc in v['scenes']:
        blob = ' '.join(str(sc.get(k, '')) for k in ('say', 'headline', 'sub', 'kicker', 'label', 'stat')) + ' '.join(sc.get('items', []))
        # exact official product names keep their own spelling, Cape Town companions' names included (27 Dec 2026:
        # "powerbright moisturiser spf50" as a routine step tripped the American-spelling guard)
        names = [v['product_name'], v.get('spoken_name', '')]
        for c in v.get('companions', []):
            for nm in (c.get('product_name', ''), c.get('title', '')):
                names += [nm, re.sub(r'(?i)\s*\bspf\s?\d+\s*$', '', nm)]
        for nm in sorted({n for n in names if n}, key=len, reverse=True):
            blob = re.sub(re.escape(nm), '', blob, flags=re.I)
        assert not BANNED.search(blob), (v['slug'], blob[:80])
    assert v.get('spoken_name', v['product_name']).lower() in ' '.join(s['say'].lower() for s in v['scenes']), 'product must be spoken'
    assert v['product_name'].lower() in v['title'].lower(), 'product must be in the title'
    assert len(v['title']) <= 100 and v['voice'].startswith('af_')


def _lufs(path):
    r = subprocess.run(['ffmpeg', '-i', path, '-vn', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex('{'):r.rindex('}') + 1])


def master(path):
    """Second loudness pass: linear loudnorm to -14 LUFS; if the true-peak ceiling holds it short of -14.5,
    lift with a peak limiter (ceiling about -2 dBTP). Video stream is copied."""
    def run(af):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-map', '0', '-c:v', 'copy', '-af', af, '-c:a', 'aac',
                        '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', path + '.tmp.mp4'], check=True)
        os.replace(path + '.tmp.mp4', path)
    m = _lufs(path)
    run(f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    for _ in range(3):
        m = _lufs(path); gap = -14.2 - float(m['input_i'])
        if gap <= 0.3:
            break
        run(f"aresample=192000,volume={gap + 0.2:.2f}dB,alimiter=limit=0.79:attack=2:release=60:level=false,aresample=48000")


def edge_filled(frame, photo, short, mark_right, top, below_mark=False):
    W, H = frame.size
    if short:
        box = (W, min(H - top - 560, W * 1.45))
        origin_y = top
    elif below_mark:   # landscape opening/closing: the large centred mark sits on top, the product below it
        box = (W * .8, H - top - 110)
        origin_y = top
    else:
        box = (W - 2 * (mark_right + 40), H)
        origin_y = None
    sub = ImageOps.contain(photo, (int(box[0]), int(box[1])), Image.Resampling.LANCZOS)
    a = np.asarray(photo.convert('RGB'))
    k = max(2, min(a.shape[:2]) // 100)
    border = np.concatenate([a[:k].reshape(-1, 3), a[-k:].reshape(-1, 3), a[:, :k].reshape(-1, 3), a[:, -k:].reshape(-1, 3)])
    if border.std(0).mean() < 14:   # studio background: extend it in its own colour
        bg = tuple(int(v) for v in np.median(border, 0))
        out = Image.new('RGB', (W, H), bg)
        if min(bg) > 235:            # white packshot: drop its empty margins so the product is shown large
            sub = ImageOps.contain(trim(photo.convert('RGB'), .06), (int(box[0] * .82), int(box[1] * .82)),
                                   Image.Resampling.LANCZOS)
    else:                            # photo: its own soft blur, lightly darkened
        out = ImageOps.fit(photo.convert('RGB'), (W // 8, H // 8), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(9))
        out = Image.blend(out, Image.new('RGB', out.size, (12, 15, 24)), .25).resize((W, H), Image.Resampling.BICUBIC)
    y = (origin_y + max(0, (int(box[1]) - sub.height) // 2)) if origin_y is not None else (H - sub.height) // 2
    out.paste(sub.convert('RGB'), ((W - sub.width) // 2, y))
    return out


def scene_frame(v, index):
    """Compose at delivery size. Only the backdrop may be cropped."""
    short = v['format'] == 'short'
    W, H = (2160, 3840) if short else (3840, 2160)
    sc = v['scenes'][index]
    bookend = index in (0, len(v['scenes']) - 1)
    group = [img(x) for x in sc.get('images', [])][:3]  # side-by-side products (Cape Town compare / routine)
    photo = group[0] if group else img(v['packshot'] if bookend else sc.get('image') or v['packshot'])
    accent = tuple(v.get('accent') or v['channel']['accent'])
    backdrop = v.get('backdrop', 'blur')
    if backdrop == 'paper':  # light paper, accent wash rising from the bottom
        g = np.linspace(0, 1, H // 8, dtype=np.float32)[:, None, None] ** 2.2 * .22
        base = np.array((250, 247, 242), np.float32); acc = np.array(accent, np.float32)
        back = Image.fromarray(np.broadcast_to(base * (1 - g) + acc * g, (H // 8, W // 8, 3)).astype(np.uint8))
    elif backdrop == 'duotone':  # deep accent gradient, no photo behind
        y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        t = np.clip(((x / (W // 8)) * .45 + (y / (H // 8)) * .55), 0, 1)[..., None]
        dark = np.array(accent, np.float32) * .28; deep = np.array((10, 12, 18), np.float32)
        back = Image.fromarray((dark * (1 - t) + deep * t).astype(np.uint8))
    else:
        back = ImageOps.fit(photo, (W // 8, H // 8), Image.Resampling.LANCZOS)
        back = back.filter(ImageFilter.GaussianBlur(10))
        back = Image.blend(back, Image.new('RGB', back.size, accent), .30)
        back = Image.blend(back, Image.new('RGB', back.size, (12, 15, 24)), .48)
    frame = back.resize((W, H), Image.Resampling.BICUBIC)
    # Portrait reserves space for the app's controls, title and right rail.
    x0, y0, x1, y1 = (144, 340, 1800, 3010) if short else (190, 130, 3650, 1870)
    cx = (x0 + x1) // 2
    logo_file = os.path.join(HERE, 'wordmarks', v['domain'] + '.png')
    with Image.open(logo_file) as source:
        logo = source.convert('RGBA')
    logo.thumbnail((1120, 370) if bookend else (650, 160), Image.Resampling.LANCZOS)
    # A side-by-side composition gives landscape product portraits their full safe height.
    # Keep opening marks and all portrait layouts centered on their original safe area.
    align = v.get('product_alignment') if not (bookend or short or len(group) > 1) else None
    x = cx - logo.width // 2 if bookend else x0 + 34
    if align == 'left':
        x = x1 - 34 - logo.width
    y = y0 + 28
    ImageDraw.Draw(frame).rounded_rectangle((x-34, y0, x+logo.width+34, y+logo.height+28),
                                           radius=36, fill='white')
    frame.paste(logo, (x, y), logo)
    top = y + logo.height + 28 + (110 if short else 55)
    strip = None
    if short and v.get('captions', True):
        strip = (x0, top - 70, x1, top - 70 + STRIP)
        top += STRIP - 40
    if len(group) > 1:
        # Two or three products, each whole on its own white card, never overlapping.
        n, gap = len(group), (60 if short else 80)
        if short and n == 2:  # stacked on a phone
            cw, ch = x1 - x0, (y1 - top - gap) // 2
            cells = [(x0, top + i * (ch + gap)) for i in range(n)]
        else:
            cw, ch = (x1 - x0 - gap * (n - 1)) // n, min(y1 - top, 1640 if short else y1 - top)
            top += (y1 - top - ch) // 3
            cells = [(x0 + i * (cw + gap), top) for i in range(n)]
        for (cx_, cy_), ph in zip(cells, group):
            ImageDraw.Draw(frame).rounded_rectangle((cx_, cy_, cx_ + cw, cy_ + ch), radius=48, fill='white')
            k = np.asarray(ph); edge = np.concatenate([k[:4].reshape(-1, 3), k[-4:].reshape(-1, 3), k[:, :4].reshape(-1, 3), k[:, -4:].reshape(-1, 3)])
            if np.median(edge, 0).min() > 250: ph = trim(ph, .02)  # white packshot: drop its empty margins so the product reads on a phone
            sub = ImageOps.contain(ph, (cw - 80, ch - 80), Image.Resampling.LANCZOS)
            frame.paste(sub, (cx_ + (cw - sub.width) // 2, cy_ + (ch - sub.height) // 2))
    elif True:   # bookends too (15 Dec 2026 review: the opening/closing packshot was still a small white card)
        # Sello (15 Dec 2026): no small picture on a blurred backdrop. The store image is shown as large as the
        # frame allows (clear of the site mark), and the rest of the frame continues the image's own edges: a plain
        # studio background is extended in its own colour, a photo by a soft blur of itself. Nothing is cropped.
        # product_alignment 'left' puts the mark on the right: keep the same clear width measured from that edge (18 Dec 2026)
        mark = x + logo.width + 34 if x < W // 2 else W - x + 34
        frame = edge_filled(frame, photo, short, mark, top, below_mark=bookend)
        ImageDraw.Draw(frame).rounded_rectangle((x-34, y0, x+logo.width+34, y+logo.height+28), radius=36, fill='white')
        frame.paste(logo, (x, y), logo)
    elif align in ('left', 'right'):
        # The product and mark occupy disjoint halves. Preserve every edge of the original photo.
        subject = ImageOps.contain(photo, (cx-x0-64, y1-y0), Image.Resampling.LANCZOS)
        center = (x0+cx)//2 if align == 'left' else (cx+x1)//2
        frame.paste(subject, (center-subject.width//2, y0+(y1-y0-subject.height)//2))
    else:
        subject = ImageOps.contain(photo, (x1-x0, y1-top), Image.Resampling.LANCZOS)
        frame.paste(subject, (cx - subject.width//2, top + (y1-top-subject.height)//2))
    frame.info['strip'] = strip
    return frame


def caption_script(frame, say, start, end):
    """The captions of one scene as an ASS file, or None when the frame has no free strip."""
    strip = frame.info.get('strip')
    if not strip:
        return None
    light = np.asarray(frame.crop(strip).convert('L').resize((64, 16))).mean() > 150
    return on_screen.ass(frame.size, strip, on_screen.cues(start, end, say, 48), on_light=bool(light))


def build(v, k, outdir):
    """Encode one full-resolution composition per spoken scene and a single narrator track."""
    import wave
    check_text(v)
    o = f'{outdir}/{v["slug"]}'
    with tempfile.TemporaryDirectory() as td:
        durs, samples, words = [], [], []
        for i, sc in enumerate(v['scenes']):
            a, sr = k.create(sc['say'], voice=v['voice'], speed=v.get('speed', 1.0), lang='en-us')
            if sr != 24000 or a.ndim != 1 or not a.size or not np.isfinite(a).all() or np.max(np.abs(a)) < .001:
                raise ValueError(f'Invalid narration in scene {i}')
            audio = np.pad(a, int(sr * .3))
            samples.append(audio)
            durs.append(len(audio) / sr)
            frame = scene_frame(v, i)
            frame.save(f'{td}/{i}.png', compress_level=2)
            words.append(caption_script(frame, sc['say'], .3, .3 + len(a) / sr))
            if words[-1]:
                open(f'{td}/{i}.ass', 'w').write(words[-1])
        total = sum(durs)
        if not 0 < total <= (179 if v['format'] == 'short' else 300):
            raise ValueError(f'Out-of-range duration: {total}')
        # One encode per scene (a looped still), then joined without re-encoding. The concat-of-PNGs + fps filter
        # route grew ffmpeg past 3-5 GB at ~45 s on 4K portrait (OOM-killed, 13 Dec 2026); this stays near 1 GB.
        edges = [round(sum(durs[:i]) * FPS) for i in range(len(durs) + 1)]
        parts = []
        for i in range(len(durs)):
            n = edges[i + 1] - edges[i]
            if n <= 0: continue
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-i', f'{td}/{i}.png',
                            '-frames:v', str(n), '-vf', 'setsar=1' + (f',ass={i}.ass' if words[i] else '') + ',format=yuv420p', '-c:v', 'libx264', '-threads', '4',
                            '-profile:v', 'high', '-preset', 'veryfast', '-crf', '18', '-tune', 'stillimage',
                            '-video_track_timescale', '15360', f'{td}/s{i}.mp4'], check=True, cwd=td)
            parts.append(f"file 's{i}.mp4'")
        with open(f'{td}/parts.txt', 'w') as f:
            f.write('\n'.join(parts) + '\n')
        with wave.open(f'{td}/n.wav', 'wb') as f:
            f.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            f.writeframes((np.clip(np.concatenate(samples), -1, 1) * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{td}/parts.txt',
                        '-i', f'{td}/n.wav', '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k',
                        '-ar', '48000', '-movflags', '+faststart', '-t', f'{edges[-1] / FPS:.6f}', o + '.mp4'], check=True)
    master(o + '.mp4')
    # Keep timing text local for script QA only. The staging manifest contains no captions.
    import discover as D
    timing = D.timing_from_audio(durs, pad=0.3)
    open(o + '.srt', 'w').write(D.srt([s['say'] for s in v['scenes']], timing))
    json.dump({'scenes': [round(x, 3) for x in durs]}, open(o + '.timing.json', 'w'))
    thumbnail(v, o + '.jpg')
    return o, durs


def with_narration(lines, v):
    """The full narration goes in the description, above the hashtags (Sello, 24 Dec 2026). YouTube allows 5,000 bytes: the
    chapters, then the fact bullets, give way before a word of the narration does."""
    said = ['Full narration:', '\n'.join(' '.join(s['say'].split()) for s in v['scenes'] if s.get('say')), '']
    text = lambda ls: '\n'.join(ls[:-1] + said + ls[-1:]).replace('<', '').replace('>', '')
    if len(text(lines).encode()) > 5000 and 'Chapters:' in lines:
        i = lines.index('Chapters:'); lines = lines[:i] + lines[i + 3:]
    while len(text(lines).encode()) > 5000 and any(x.startswith('• ') and x[2:] in v['facts'] for x in lines):
        lines.remove(next(x for x in lines if x.startswith('• ') and x[2:] in v['facts']))
    return text(lines)


def description(v, durs):
    import discover as D
    if v.get('store') == 'own':  # Dermatology Cape Town sells through its own checkout: no commission line (capetown.py)
        sys.path.insert(0, os.path.join(REPO, 'skincare-daily')); import capetown as CTM
        chap = D.chapters([s.get('chapter') or s.get('headline') or s.get('kicker', 'Overview').title() for s in v['scenes']],
                          D.timing_from_audio(durs, pad=0.3)) if v['format'] == 'video' else None
        desc = with_narration(CTM.description(v, chap, as_lines=True), v)
        assert len(desc.encode()) <= 5000 and not re.search(r'commission|affiliate', desc, re.I)
        return desc
    lines = [v['lead'], '', f'We earn a commission if you buy through our link at https://{v["domain"]}/.', '',
             *[f'• {f}' for f in v['facts']], '']
    if v['format'] == 'video':
        chap = D.chapters([s.get('chapter') or s.get('headline') or s.get('kicker', 'Overview').title() for s in v['scenes']],
                          D.timing_from_audio(durs, pad=0.3))
        if chap:
            lines += ['Chapters:', chap, '']
    if v['credential_line']:
        lines.append(f"{v['domain']} is not run by dermatologists or doctors.")
    lines += ['General product information, not medical advice. Product details from the official product listing '
              f"({v['product_url']}, checked {v['checked']}); check the current listing before you buy.", '',
              f"Shop: https://{v['domain']}/", '',
              'Product images: Dermalogica South Africa store listing.']
    if v.get('free_photos'):
        lines.append('Photos from Pexels (free license): ' + ', '.join(f"{p['by']}" for p in v['free_photos']) + '.')
    lines += ['Narration: Kokoro text-to-speech.', '', v['hashtags']]
    desc = with_narration(lines, v); assert len(desc.encode()) <= 5000 and 'earn a commission' in desc
    return desc


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); want = sys.argv[2:]
    out = os.environ.get('FEATURE_OUT', f'{HERE}/out/feature'); os.makedirs(out, exist_ok=True)
    from speech import Kokoro   # says years, money, acronyms and names as people do
    m = os.path.expanduser('~/.cache/kokoro'); k = Kokoro(f'{m}/kokoro.onnx', f'{m}/voices.bin')
    for v in spec['videos']:
        if want and v['slug'] not in want:
            continue
        v['channel'] = spec['channels'][v['domain']]; v.update({x: v['channel'][x] for x in ('locality', 'desk', 'credential_line', 'voice') if x not in v})
        v['checked'] = spec['checked']
        o, durs = build(v, k, out)
        json.dump({'title': v['title'], 'description': description(v, durs), 'tags': v['tags'], 'duration': round(sum(durs), 2)},
                  open(o + '.json', 'w'), indent=1, ensure_ascii=False)
        print(o, round(sum(durs), 1))
