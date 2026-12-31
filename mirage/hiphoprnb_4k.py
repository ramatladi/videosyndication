#!/usr/bin/env python3
"""American Hip Hop & R&B: 4K lyric videos and Shorts (Sello, 12 Dec 2026: "only lyrics for the music channel").

The only text on screen is the song's lyrics, the current line with its sung words turning gold, plus the
channel's official logo (ident at the start and end, a small corner mark in between). No title, act name,
style, equalizer or credits on screen; those go in the description.

    python3 mirage/hiphoprnb_4k.py --spec SPEC --base out/mtrNNN --kind video|short --photo a.jpg ... --out x.mp4

`--base` is the stem song_release.py build left behind (<base>.gen.mp3, .delivery.wav, .m4a, .meta.json).
Songs whose spec has no lyric_timing are transcribed locally with faster-whisper and aligned to the
written lyrics with mirage/lyrics_align.py (no paid service).
"""
import argparse, json, os, subprocess, sys, tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.dirname(HERE)
# The channel's own official logo (its YouTube avatar, the maroon-and-gold "HIP-HOP & R&B / AMERICAN" seal),
# downloaded at build time so the videos always carry the logo the channel actually shows.
LOGO_URL = ('https://yt3.ggpht.com/2D2H0RgZ9mN3j7xprg5xNWPaLyeSWHcY33UJD5bU6hpOgpJ3SwX-KssiM5H7G6ecOoI5HUKcw-o'
            '=s2048-no-rj')
_LOGO = None


def official_logo():
    """The seal as a circular RGBA image (YouTube avatars are shown as circles)."""
    global _LOGO
    if _LOGO is None:
        path = os.path.join(tempfile.gettempdir(), 'ahr-logo.png')
        if not os.path.exists(path):
            subprocess.run(['curl', '-sSLf', '--retry', '3', '-o', path, LOGO_URL], check=True)
        im = Image.open(path).convert('RGBA')
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
        im.putalpha(mask)
        _LOGO = im
    return _LOGO
FONT = os.path.join(REPO, 'assets', 'fonts', 'ArchivoBlack-Regular.ttf')
SIZE = {'video': (3840, 2160), 'short': (2160, 3840)}
INK = (12, 12, 16)
GOLD = (212, 168, 67, 255)
WHITE = (246, 244, 238, 255)
FPS = 25
IDENT_IN, IDENT_OUT = 3.0, 4.0


def seconds_of(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                          'csv=p=0', path]).decode())


def timed_lyrics(spec_path, base):
    """Lyric lines on the delivered (cut) timeline: [{s, e, words: [[text, s, e], ...]}]."""
    spec = json.load(open(spec_path))
    if not spec.get('lyric_timing'):
        from faster_whisper import WhisperModel
        model = WhisperModel('small', device='cpu', compute_type='int8')
        # Decode with ffmpeg (16 kHz mono float) so faster-whisper never calls PyAV, whose versions drift apart.
        import numpy as np
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', base + '.gen.mp3', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                             check=True, capture_output=True).stdout
        audio = np.frombuffer(pcm, dtype=np.float32)
        segments, _ = model.transcribe(audio, language='en', word_timestamps=True, vad_filter=False)
        words = [{'text': w.word.strip(), 'start': w.start, 'end': w.end, 'type': 'word'}
                 for seg in segments for w in (seg.words or []) if w.word.strip()]
        wpath = base + '.words.json'
        json.dump(words, open(wpath, 'w'))
        subprocess.run([sys.executable, os.path.join(HERE, 'lyrics_align.py'), '--spec', spec_path, '--words', wpath],
                       check=True)
        spec = json.load(open(spec_path))
    meta = json.load(open(base + '.meta.json'))
    c = float(meta.get('cut_start_s') or 0)
    length = float(meta.get('length_s') or 1e9)
    return [{'s': x['s'] - c, 'e': x['e'] - c, 'words': [[t, s0 - c, e0 - c] for t, s0, e0 in x['words']]}
            for x in spec.get('lyric_timing') or [] if x['e'] - c > 0 and x['s'] - c < length - 1]


# The photo lives in its own band and the lyrics in another, so they never overlap.
PHOTO_BAND = {'video': (0.04, 0.68), 'short': (0.08, 0.60)}
LYRIC_BAND = {'video': (0.70, 0.86), 'short': (0.62, 0.79)}


def faces_box(photo):
    """Every face in the photo as one box (photo pixels), or None. Same checks as the brand channels' shot planner
    (daily-brand-videos scripts/v3/shots.py): two OpenCV face detectors, then skin tone and facial detail so walls
    and window frames do not count. None when OpenCV is missing."""
    try:
        import cv2
        import numpy
    except ImportError:
        return None
    scale = min(1.0, 900 / max(photo.size))
    size = (max(1, round(photo.width * scale)), max(1, round(photo.height * scale)))
    rgb = numpy.asarray(photo.convert('RGB').resize(size), dtype=numpy.uint8)
    gray = cv2.equalizeHist(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    skin = cv2.inRange(cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb), (0, 133, 77), (255, 180, 135))
    found = []
    for name, flip in (('haarcascade_frontalface_alt2.xml', False), ('haarcascade_profileface.xml', False),
                       ('haarcascade_profileface.xml', True)):
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        if cascade.empty():
            continue
        image = cv2.flip(gray, 1) if flip else gray
        for (x, y, w, h) in cascade.detectMultiScale(image, 1.08, 6, minSize=(max(24, min(gray.shape) // 14),) * 2):
            x = image.shape[1] - x - w if flip else x
            inner = (slice(y + h // 5, y + h - h // 5), slice(x + w // 5, x + w - w // 5))
            core = (slice(y + h // 4, y + 3 * h // 4), slice(x + w // 4, x + 3 * w // 4))
            if skin[inner].mean() / 255 >= 0.3 and float(gray[core].std()) >= 22:
                found.append((x, y, w, h))
    if not found:
        return None
    big = max(w * h for (_x, _y, w, h) in found)
    found = [f for f in found if f[2] * f[3] >= big * 0.12]
    x0 = min(x - 0.15 * w for (x, y, w, h) in found)
    y0 = min(y - 0.3 * h for (x, y, w, h) in found)
    x1 = max(x + 1.15 * w for (x, y, w, h) in found)
    y1 = max(y + 1.05 * h for (x, y, w, h) in found)
    return tuple(max(0, v / scale) for v in (x0, y0)) + (min(photo.width, x1 / scale), min(photo.height, y1 / scale))


def fitted(photo, size, kind, scale=1.08):
    """The photo fills the whole frame (Sello, 15 Dec 2026: the landscape video showed a small photo in the middle
    of the 4K frame), cropped so every face stays on screen through the pan and above the lyric band. When no crop
    of the frame's shape can hold the faces (Sello, same evening: faces were cut off), the whole photo is shown over
    a soft blur of itself instead. The lower part is gently darkened so the lyric line stays easy to read."""
    w, h = (round(v * scale) for v in size)
    ratio = w / h
    if photo.width / photo.height > ratio:
        cw, ch = photo.height * ratio, photo.height
    else:
        cw, ch = photo.width, photo.width / ratio
    faces = faces_box(photo)
    frame = None
    if faces:
        pan = cw * (1 - 1 / scale) * 1.05          # the visible window slides across this much of the crop
        lyric_top = LYRIC_BAND[kind][0] + 0.02     # faces stay above the lyric line
        fx0, fy0, fx1, fy1 = faces
        lo_x, hi_x = max(0.0, fx1 + pan - cw), min(photo.width - cw, fx0 - pan)
        lo_y, hi_y = max(0.0, fy1 - ch * lyric_top), min(photo.height - ch, fy0 - ch * 0.02)
        if fx0 - pan < 0:
            hi_x = max(hi_x, 0.0)
        if fx1 + pan > photo.width:
            lo_x = min(lo_x, photo.width - cw)
        if lo_x <= hi_x + 0.5 and lo_y <= hi_y + 0.5:
            x = min(hi_x, max(lo_x, (fx0 + fx1) / 2 - cw / 2))
            y = min(hi_y, max(lo_y, fy0 - ch * 0.18))
            box = tuple(round(v) for v in (x, y, x + cw, y + ch))
            frame = photo.crop(box).resize((w, h), Image.LANCZOS)
        else:
            back = ImageOps.fit(photo, (max(1, w // 8), max(1, h // 8)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
            frame = Image.blend(back.resize((w, h), Image.LANCZOS), Image.new('RGB', (w, h), INK), 0.35)
            room = (w / scale * 0.9, h / scale * (LYRIC_BAND[kind][0] - 0.06))
            front = ImageOps.contain(photo, tuple(round(v) for v in room), Image.LANCZOS)
            frame.paste(front, ((w - front.width) // 2, round(h * 0.04)))
    if frame is None:
        portrait_in_wide = photo.width / photo.height < ratio * 0.8
        frame = ImageOps.fit(photo, (w, h), Image.LANCZOS, centering=(0.5, 0.3 if portrait_in_wide else 0.45))
    if frame.width / max(1, min(photo.width, photo.height * ratio)) > 1.6:
        frame = frame.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    shade = Image.new('L', (1, h))
    top = LYRIC_BAND[kind][0] - 0.12
    for y in range(h):
        t = max(0.0, (y / h - top) / (1 - top))
        shade.putpixel((0, y), round(150 * min(1.0, t * 1.6)))
    frame.paste(Image.new('RGB', (w, h), INK), (0, 0), shade.resize((w, h)))
    return frame


def wrap(draw, words, font, max_w):
    lines, cur = [], []
    for i, w in enumerate(words):
        test = ' '.join(t for t, _ in cur + [(w, i)])
        if cur and draw.textlength(test, font=font) > max_w:
            lines.append(cur); cur = []
        cur.append((w, i))
    if cur:
        lines.append(cur)
    return lines


def lyric_strip(kind, words, sung, out):
    """Transparent full-frame PNG with one lyric line: words[:sung] gold, the rest white."""
    W, H = SIZE[kind]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if words:
        d = ImageDraw.Draw(img)
        size = 120 if kind == 'video' else 118
        font = ImageFont.truetype(FONT, size)
        max_w = W * (0.78 if kind == 'video' else 0.70)
        rows = wrap(d, [w for w, _, _ in words], font, max_w)[:3]
        line_h = int(size * 1.35)
        # the lyric band sits under the photo band: above the player controls (video, bottom 12%) or the
        # Shorts caption/buttons (bottom 20%), and left of the Shorts buttons (right 15%)
        band_top, band_bottom = (v * H for v in LYRIC_BAND[kind])
        top = band_top + (band_bottom - band_top - line_h * len(rows)) / 2
        bottom = top + line_h * len(rows)
        centre = W / 2 if kind == 'video' else W * 0.46
        pad = 40
        widths = [d.textlength(' '.join(w for w, _ in r), font=font) for r in rows]
        box = (centre - max(widths) / 2 - pad, top - pad, centre + max(widths) / 2 + pad, bottom + pad * 0.6)
        shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shade).rounded_rectangle(box, radius=36, fill=(8, 8, 12, 150))
        img = Image.alpha_composite(img, shade)
        d = ImageDraw.Draw(img)
        for r, row in enumerate(rows):
            x = centre - widths[r] / 2
            y = top + r * line_h
            for w, i in row:
                d.text((x, y), w, font=font, fill=GOLD if i < sung else WHITE)
                x += d.textlength(w + ' ', font=font)
    img.save(out)


def ident_png(kind, out):
    W, H = SIZE[kind]
    card = Image.new('RGBA', (W, H), INK + (255,))
    mw = int(min(W, H) * 0.62)
    mark = official_logo().resize((mw, mw), Image.LANCZOS)
    card.alpha_composite(mark, ((W - mark.width) // 2, (H - mark.height) // 2))
    card.save(out)


def bug_png(kind, out):
    W, H = SIZE[kind]
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    size = 220 if kind == 'video' else 250
    mark = official_logo().resize((size, size), Image.LANCZOS)
    layer.alpha_composite(mark, (90, 80) if kind == 'video' else (110, 330))
    layer.save(out)


HOLD = 0.4   # seconds: the longest a single lyric image may last in the overlay's image list


def lyric_timeline(events, total, blank):
    """[(png, seconds)] covering the whole song from (start, end, png) events, with `blank` in between. No entry lasts
    longer than HOLD: ffmpeg 7 and later reads the other 4K inputs ahead until the next image starts, so one image held
    through mtr080's 25-second intro piled up 15 GB of frames and the runner was shut down (every build failed from
    20 Dec 2026). Repeating the image keeps the picture identical and the inputs in step."""
    spans, t = [], 0.0
    for start, end, png in sorted(events):
        start = max(start, t)
        if start >= total or end <= start:
            continue
        if start > t:
            spans.append((blank, start - t))
        spans.append((png, min(end, total) - start)); t = min(end, total)
    if t < total:
        spans.append((blank, total - t))
    out = []
    for png, seconds in spans:
        while seconds > HOLD * 1.5:
            out.append((png, HOLD)); seconds -= HOLD
        out.append((png, seconds))
    return out


def render(spec_path, base, kind, photos, out):
    W, H = SIZE[kind]
    work = tempfile.mkdtemp()
    audio = base + '.m4a'
    total = seconds_of(audio)
    if kind == 'short':
        total = min(total, 178.0)
    lines = timed_lyrics(spec_path, base)
    if not lines:
        raise SystemExit('REFUSED: no timed lyrics; the music channel shows lyrics only')

    # background: each photo full-frame with a slow pan, free video clips between them, cross-fades
    import slideshow
    stills = [p for p in photos if not slideshow.is_clip(p)][:6]
    clips = [p for p in photos if slideshow.is_clip(p)]
    for n, p in enumerate(stills):
        fitted(Image.open(p).convert('RGB'), (W, H), kind).save(os.path.join(work, f'bg{n}.jpg'), quality=92)
    parts = []
    for n, (what, index, dur) in enumerate(slideshow.timeline(len(stills), [slideshow.seconds_of(c) for c in clips], total, xf=1.0)):
        p = os.path.join(work, f'part{n}.mp4')
        if what == 'clip':
            slideshow.encode_clip(clips[index], W, H, FPS, dur, p, crf='18')
        else:
            x = f"(iw-ow)*t/{dur:.2f}" if n % 2 == 0 else f"(iw-ow)*(1-t/{dur:.2f})"
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}',
                            '-i', os.path.join(work, f'bg{index}.jpg'),
                            '-vf', f"crop={W}:{H}:x='{x}':y='(ih-oh)/2',setsar=1,format=yuv420p",
                            '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18', p], check=True)
        parts.append((p, dur))
    background = os.path.join(work, 'background.mp4')
    slideshow.join(parts, FPS, total, background, xf=1.0, crf='18', preset='ultrafast')   # encoded again below

    # lyric overlay: one PNG per state (line with k words sung), as a timed concat list
    blank = os.path.join(work, 'blank.png')
    lyric_strip(kind, [], 0, blank)
    events, n = [], 0
    for line in lines:
        words = line['words']
        times = [max(0.0, line['s'])] + [max(0.0, w[1]) for w in words[1:]] + [line['e'] + 0.4]
        for k in range(len(words)):
            png = os.path.join(work, f'l{n:05d}.png'); n += 1
            lyric_strip(kind, words, k + 1, png)
            events.append((times[k], times[k + 1], png))
    listing = lyric_timeline(events, total, blank)
    concat = os.path.join(work, 'lyrics.txt')
    with open(concat, 'w') as f:
        for png, d in listing:
            f.write(f"file '{png}'\nduration {d:.3f}\n")
        f.write(f"file '{listing[-1][0]}'\n")

    ident, bug = os.path.join(work, 'ident.png'), os.path.join(work, 'bug.png')
    ident_png(kind, ident); bug_png(kind, bug)
    end = total - IDENT_OUT
    graph = (f"[1:v]format=rgba,fps={FPS}[ly];[0:v][ly]overlay=0:0:eof_action=pass[a];"
             f"[a][3:v]overlay=0:0:enable='between(t,{IDENT_IN},{end:.2f})'[b];"
             f"[2:v]format=rgba,split[i1][i2];[i1]fade=t=out:st={IDENT_IN - 0.6}:d=0.6:alpha=1[ia];"
             f"[i2]fade=t=in:st={end:.2f}:d=0.6:alpha=1[ib];"
             f"[b][ia]overlay=0:0[c];[c][ib]overlay=0:0,format=yuv420p[v]")
    rate = int(86 * 8 * 1048576 / total / 1000) - 256   # moving footage is heavy: GitHub refuses a file over 100 MB
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', background, '-f', 'concat', '-safe', '0', '-i', concat,
                    '-loop', '1', '-framerate', str(FPS), '-t', f'{total:.2f}', '-i', ident,
                    '-loop', '1', '-framerate', str(FPS), '-t', f'{total:.2f}', '-i', bug, '-i', audio,
                    '-filter_complex', graph, '-map', '[v]', '-map', '4:a', '-t', f'{total:.2f}', '-r', str(FPS),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', f'{rate}k', '-bufsize', f'{rate}k', '-profile:v', 'high', '-level', '5.1',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
    sys.path.insert(0, REPO)
    from standard_guard import check
    reason = check(out, kind)
    if reason:
        raise SystemExit('REFUSED: ' + reason)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--spec', required=True); ap.add_argument('--base', required=True)
    ap.add_argument('--kind', choices=['video', 'short'], required=True)
    ap.add_argument('--photo', action='append', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    print(render(a.spec, a.base, a.kind, a.photo, a.out))


if __name__ == '__main__':
    main()
