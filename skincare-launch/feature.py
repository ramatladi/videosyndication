"""Product-feature renderer for the six skincare channels (launch rebuild and daily use).

    python3 skincare-launch/feature.py <features.json> [slug ...]   -> skincare-launch/out/feature/<slug>.{mp4,jpg,srt,json}

The 4K video contains only reviewed product images and the official site wordmark.
Title and product copy belong on the separate thumbnail and in the description.
Local timing files are for QA only.
Commission disclosure lives in the YouTube description only and is refused anywhere on screen or in narration.
American English; American female voices (af_*).
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, f'{REPO}/acnemedicine')
FPS = 30
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
BANNED = re.compile(r'commission|affiliate|moisturis|colour|licence|millilitre', re.I)


def F(size, w='SemiBold'):
    return ImageFont.truetype(INTER.format(w), size)


def img(path):
    p = path if os.path.isabs(path) else (f'{HERE}/store/{path}' if os.path.exists(f'{HERE}/store/{path}') else f'{HERE}/photos/{path}')
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')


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
    ch = v['channel']; acc = tuple(ch['accent']); lay = v['thumb'].get('layout') or ch.get('thumb_layout', 'right'); W, H = 1280, 720
    pack = img(v['packshot']); tint = tuple(int(c + (255 - c) * 0.88) for c in acc)
    im = Image.new('RGB', (W, H), tint); d = ImageDraw.Draw(im)
    words = v['thumb']['text']; kicker = v['thumb']['kicker']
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
        bg = ImageOps.fit(img(v['thumb']['photo']), (W, H), Image.LANCZOS, centering=tuple(v['thumb'].get('centering') or (0.5, 0.4)))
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
        for nm in (v['product_name'], v.get('spoken_name', '')):  # exact official product names keep their own spelling
            if nm: blob = re.sub(re.escape(nm), '', blob, flags=re.I)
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


def scene_frame(v, index):
    """Compose at delivery size. Only the backdrop may be cropped."""
    short = v['format'] == 'short'
    W, H = (2160, 3840) if short else (3840, 2160)
    sc = v['scenes'][index]
    bookend = index in (0, len(v['scenes']) - 1)
    photo = img(v['packshot'] if bookend else sc.get('image') or v['packshot'])
    back = ImageOps.fit(photo, (W // 8, H // 8), Image.Resampling.LANCZOS)
    back = back.filter(ImageFilter.GaussianBlur(10))
    accent = tuple(v['channel']['accent'])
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
    align = v.get('product_alignment') if not (bookend or short) else None
    x = cx - logo.width // 2 if bookend else x0 + 34
    if align == 'left':
        x = x1 - 34 - logo.width
    y = y0 + 28
    ImageDraw.Draw(frame).rounded_rectangle((x-34, y0, x+logo.width+34, y+logo.height+28),
                                           radius=36, fill='white')
    frame.paste(logo, (x, y), logo)
    top = y + logo.height + 28 + (110 if short else 55)
    if align in ('left', 'right'):
        # The product and mark occupy disjoint halves. Preserve every edge of the original photo.
        subject = ImageOps.contain(photo, (cx-x0-64, y1-y0), Image.Resampling.LANCZOS)
        center = (x0+cx)//2 if align == 'left' else (cx+x1)//2
        frame.paste(subject, (center-subject.width//2, y0+(y1-y0-subject.height)//2))
    else:
        subject = ImageOps.contain(photo, (x1-x0, y1-top), Image.Resampling.LANCZOS)
        frame.paste(subject, (cx - subject.width//2, top + (y1-top-subject.height)//2))
    return frame


def build(v, k, outdir):
    """Encode one full-resolution composition per spoken scene and a single narrator track."""
    import wave
    check_text(v)
    o = f'{outdir}/{v["slug"]}'
    with tempfile.TemporaryDirectory() as td:
        durs, frames, samples = [], [], []
        for i, sc in enumerate(v['scenes']):
            a, sr = k.create(sc['say'], voice=v['voice'], speed=v.get('speed', 1.0), lang='en-us')
            if sr != 24000 or a.ndim != 1 or not a.size or not np.isfinite(a).all() or np.max(np.abs(a)) < .001:
                raise ValueError(f'Invalid narration in scene {i}')
            audio = np.pad(a, int(sr * .3))
            samples.append(audio)
            durs.append(len(audio) / sr)
            scene_frame(v, i).save(f'{td}/{i}.png', compress_level=2)
            frames.extend([f"file '{i}.png'", f'duration {durs[-1]:.6f}'])
        total = sum(durs)
        if not 0 < total <= (179 if v['format'] == 'short' else 300):
            raise ValueError(f'Out-of-range duration: {total}')
        frames.append(f"file '{len(durs)-1}.png'")
        with open(f'{td}/frames.txt', 'w') as f:
            f.write('\n'.join(frames) + '\n')
        with wave.open(f'{td}/n.wav', 'wb') as f:
            f.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            f.writeframes((np.clip(np.concatenate(samples), -1, 1) * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', f'{td}/frames.txt',
                        '-i', f'{td}/n.wav', '-map', '0:v:0', '-map', '1:a:0',
                        '-vf', f'fps={FPS},setsar=1,format=yuv420p', '-c:v', 'libx264', '-threads', '4',
                        '-profile:v', 'high', '-preset', 'veryfast', '-crf', '18', '-tune', 'stillimage',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k',
                        '-ar', '48000', '-movflags', '+faststart', '-t', f'{total:.6f}', o + '.mp4'], check=True)
    master(o + '.mp4')
    # Keep timing text local for script QA only. The staging manifest contains no captions.
    import discover as D
    timing = D.timing_from_audio(durs, pad=0.3)
    open(o + '.srt', 'w').write(D.srt([s['say'] for s in v['scenes']], timing))
    json.dump({'scenes': [round(x, 3) for x in durs]}, open(o + '.timing.json', 'w'))
    thumbnail(v, o + '.jpg')
    return o, durs


def description(v, durs):
    import discover as D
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
    desc = '\n'.join(lines); assert len(desc.encode()) <= 5000 and 'earn a commission' in desc
    return desc


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); want = sys.argv[2:]
    out = os.environ.get('FEATURE_OUT', f'{HERE}/out/feature'); os.makedirs(out, exist_ok=True)
    from kokoro_onnx import Kokoro
    m = os.path.expanduser('~/.cache/kokoro'); k = Kokoro(f'{m}/kokoro.onnx', f'{m}/voices.bin')
    for v in spec['videos']:
        if want and v['slug'] not in want:
            continue
        v['channel'] = spec['channels'][v['domain']]; v.update({x: v['channel'][x] for x in ('locality', 'desk', 'credential_line', 'voice')})
        v['checked'] = spec['checked']
        o, durs = build(v, k, out)
        json.dump({'title': v['title'], 'description': description(v, durs), 'tags': v['tags'], 'duration': round(sum(durs), 2)},
                  open(o + '.json', 'w'), indent=1, ensure_ascii=False)
        print(o, round(sum(durs), 1))
