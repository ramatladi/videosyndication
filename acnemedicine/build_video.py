"""Build an Acne Medicine Johannesburg video from a spec, to VIDEO_STANDARD.md (binding since 11 Dec 2026):
native 4K, narrator only (female voice, Kokoro af_heart), NO text on screen that repeats the narration (no captions,
title cards, bullets or credits), the channel's official logo opening and closing the item plus a small corner mark
inside the safe area, and every photo shown whole (fitted over a soft, darkened blur of itself when its shape
differs from the frame). Also writes a 1280x720 thumbnail.

    python3 acnemedicine/build_video.py <spec.json> out/<id>.mp4 out/<id>.jpg

Spec:
{
  "id": "amj002", "format": "short" | "video",
  "voice": "af_heart",                                  # always a female voice
  "product": "breakout clearing foaming wash",
  "thumbnail": {"image": "<photo path>", "title": "…"},
  "scenes": [ {"image": "<path>", "fit": "auto"|"contain"|"cover", "say": "…"}, … ]
}
Scene "caption" fields are NOT drawn (they only name chapters in the description).
Short = 2160x3840 (at most 2 min 59 s); video = 3840x2160 (at most 5 min).

The official logo must be at acnemedicine/brand/logo.png (a transparent export of the logo on acnemedicine.co.za /
the YouTube avatar). If it is missing the build stops: an improvised logo is never allowed.
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, 'brand', 'logo.png')
SIZES = {'short': (2160, 3840), 'video': (3840, 2160)}
LIMITS = {'short': 179.0, 'video': 300.0}
BG = (244, 239, 234); INK = (30, 30, 30); ACCENT = (46, 125, 110)
FPS = 30
PAN = 1.06          # base frames are 6% wider than the frame; a slow crop pan gives gentle motion
LOGO_SECS = 1.6     # opening and closing logo cards


def font(size, bold=False):
    p = f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf'
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return '\n'.join(lines)


def logo_image(logo_path=LOGO):
    if not os.path.exists(logo_path):
        sys.exit(f'official channel logo missing: {logo_path} (VIDEO_STANDARD.md forbids an improvised logo)')
    return Image.open(logo_path).convert('RGBA')


def safe_box(W, H):
    """Area clear of YouTube's UI: Shorts lose the top 8%, right 15% and bottom 20%; videos the bottom 12%."""
    if H > W:
        return (0.04 * W, 0.09 * H, 0.83 * W, 0.78 * H)
    return (0.03 * W, 0.04 * H, 0.97 * W, 0.86 * H)


def blur_bg(im, w, h):
    bg = ImageOps.fit(im, (w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(w, h) // 40))
    return Image.blend(bg, Image.new('RGB', (w, h), (0, 0, 0)), 0.35)


def base_frame(img_path, fit, W, H, cx=0.5):
    """Frame (W*PAN x H) to pan across. 'cover' fills it (only when the photo's shape is close to the frame's, so
    little is cut); 'contain' shows the photo whole over a soft, darkened blur of itself."""
    pan = PAN if W > H else 1.0   # Shorts stay still so the photo never drifts into the Shorts buttons
    w, h = int(W * pan), H
    im = ImageOps.exif_transpose(Image.open(img_path)).convert('RGB')
    if fit == 'auto':
        r = (im.width / im.height) / (W / H)
        fit = 'cover' if 0.88 <= r <= 1.14 else 'contain'
    if fit == 'cover':
        return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(cx, 0.4))
    bg = blur_bg(im, w, h)
    # Whole photo inside the visible window at every pan position (window = W wide, pan travel = (PAN-1)*W).
    s = min((W * (2 - pan) * 0.94) / im.width, (H * 0.94) / im.height)
    if H > W:   # keep it inside the Short's safe area vertically, below the corner mark (nothing overlaps)
        sb = safe_box(W, H); top = sb[1] + mark_height(W, H) * 1.3
        s = min(s, (sb[3] - top) / im.height, (sb[2] - sb[0]) / im.width)
    if W > H:   # videos: clear of the corner mark on the left (and the same margin on the right) and the player controls
        s = min(s, (W * 0.70) / im.width, (H * 0.80) / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    y = (h - im.height) // 2 if H > W else int(H * 0.45 - im.height / 2)
    if H > W:
        y = int((top + sb[3]) / 2 - im.height / 2)
    x = (w - im.width) // 2
    if H > W:
        x = int((sb[0] + sb[2]) / 2 - im.width / 2)
    bg.paste(im, (x, y))
    return bg


def mark_height(W, H):
    lg = logo_image(); tw = int(W * (0.17 if H > W else 0.09))
    return lg.height * tw / lg.width + 2 * int(tw * 0.08)


def corner_mark(W, H):
    """Small official logo in the top-left of the safe area, on a transparent full-frame layer."""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = logo_image()
    tw = int(W * (0.17 if H > W else 0.09))
    lg = lg.resize((tw, max(1, int(lg.height * tw / lg.width))), Image.LANCZOS)
    pad = int(tw * 0.08)
    card = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], pad, fill=(255, 255, 255, 200))
    card.alpha_composite(lg, (pad, pad))
    sb = safe_box(W, H)
    ov.alpha_composite(card, (int(sb[0]), int(sb[1])))
    return ov


def logo_card(W, H, photo):
    """Opening/closing card: the official logo, large, centred in the safe area over a blur of the first photo."""
    im = ImageOps.exif_transpose(Image.open(photo)).convert('RGB')
    bg = blur_bg(im, W, H).convert('RGBA')
    lg = logo_image()
    tw = int(W * (0.62 if H > W else 0.36))
    lg = lg.resize((tw, max(1, int(lg.height * tw / lg.width))), Image.LANCZOS)
    pad = int(tw * 0.08)
    card = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], pad * 2, fill=(255, 255, 255, 235))
    card.alpha_composite(lg, (pad, pad))
    sb = safe_box(W, H)
    cx, cy = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2
    bg.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))
    return bg.convert('RGB')


def thumbnail(spec, out, path=lambda p: p):
    """1280x720: photo filling the right side, product name on the left (thumbnails are not part of the video)."""
    t = spec['thumbnail']; W, H = 1280, 720
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    p = ImageOps.fit(ImageOps.exif_transpose(Image.open(path(t['image']))).convert('RGB'), (600, H), Image.LANCZOS,
                     centering=(0.5, 0.35))
    im.paste(p, (W - 600, 0))
    f = font(70, True); txt = wrap(d, t['title'], f, 600)
    d.multiline_text((56, H // 2), txt, font=f, fill=INK, anchor='lm', spacing=12)
    if t.get('kicker'):
        d.text((56, 70), t['kicker'], font=font(34, True), fill=ACCENT)
    d.rectangle([0, 0, W, 14], fill=ACCENT)
    im.save(out, quality=90)


def is_clip(path):
    return path.lower().endswith('.mp4')


def clip_args(src, mark, wav, dur, W, H):
    """A free video clip as a scene (Sello, 31 Dec 2026): fills the frame, silent under the narrator, played slower when the
    sentence is longer than the clip (at most 1.6 times), so it never freezes or jumps."""
    have = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                check=True, capture_output=True, text=True).stdout) - 0.1
    slow = max(1.0, dur / have)
    if slow > 1.6:
        sys.exit(f'{os.path.basename(src)} lasts {have:.0f}s and its sentence {dur:.0f}s: shorten the sentence or use a photo')
    vf = (f'[0:v]setpts={slow:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS}[bg];'
          '[bg][1:v]overlay=0:0,format=yuv420p[v]')
    return ['-i', src, '-loop', '1', '-framerate', str(FPS), '-i', mark, '-i', wav, '-filter_complex', vf, '-map', '[v]', '-map', '2:a',
            '-maxrate', '10M', '-bufsize', '20M', '-t', f'{dur:.3f}']   # keeps the item under the publisher's 90 MB


def enc(args, out):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *args, '-c:v', 'libx264', '-profile:v', 'high',
                    '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', out], check=True)


def main(spec_path, out, thumb_out):
    s = json.load(open(spec_path)); W, H = SIZES[s['format']]
    root = os.path.dirname(os.path.abspath(spec_path))
    path = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(root, p))
    logo_image()   # fail fast before any rendering
    sys.path.append(os.path.dirname(HERE))
    from speech import Kokoro   # says years, money, acronyms and names as people do
    m = os.path.expanduser('~/.cache/kokoro'); k = Kokoro(f'{m}/kokoro.onnx', f'{m}/voices.bin')
    voice = s.get('voice', 'af_heart')
    assert voice.startswith(('af_', 'bf_')), 'female voices only'
    with tempfile.TemporaryDirectory() as td:
        corner_mark(W, H).save(f'{td}/mark.png')
        parts, durs = [], []
        first = path(s['scenes'][0]['image'])
        for tag in ('open', 'close'):
            logo_card(W, H, first).save(f'{td}/{tag}.png')
            enc(['-loop', '1', '-framerate', str(FPS), '-i', f'{td}/{tag}.png', '-f', 'lavfi', '-i',
                 'anullsrc=r=48000:cl=stereo', '-t', f'{LOGO_SECS}'], f'{td}/{tag}.mp4')
        parts.append(f"file '{td}/open.mp4'")
        for i, sc in enumerate(s['scenes']):
            a, sr = k.create(sc['say'], voice=voice, speed=1.0, lang='en-us' if voice[0] == 'a' else 'en-gb')
            pad = np.zeros(int(sr * 0.35), dtype=a.dtype)
            audio = np.concatenate([pad, a, pad]); sf.write(f'{td}/{i}.wav', audio, sr)
            dur = len(audio) / sr; durs.append(round(dur, 3))
            if is_clip(sc['image']):
                enc(clip_args(path(sc['image']), f'{td}/mark.png', f'{td}/{i}.wav', dur, W, H), f'{td}/{i}.mp4')
                parts.append(f"file '{td}/{i}.mp4'")
                continue
            base_frame(path(sc['image']), sc.get('fit', 'auto'), W, H, cx=sc.get('cx', 0.5)).save(f'{td}/{i}.png')
            travel = max(0, int(W * (PAN - 1)) - 2) if W > H else 0
            x = f"{travel}*t/{dur:.3f}" if i % 2 == 0 else f"{travel}-{travel}*t/{dur:.3f}"
            vf = f"[0:v]crop={W}:{H}:'{x}':0[bg];[bg][1:v]overlay=0:0,format=yuv420p[v]"
            enc(['-loop', '1', '-framerate', str(FPS), '-i', f'{td}/{i}.png', '-loop', '1', '-framerate', str(FPS),
                 '-i', f'{td}/mark.png', '-i', f'{td}/{i}.wav', '-filter_complex', vf, '-map', '[v]', '-map', '2:a',
                 '-t', f'{dur:.3f}'], f'{td}/{i}.mp4')
            parts.append(f"file '{td}/{i}.mp4'")
        parts.append(f"file '{td}/close.mp4'")
        open(f'{td}/l.txt', 'w').write('\n'.join(parts))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{td}/l.txt', '-c:v', 'copy',
                        '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                        '-movflags', '+faststart', out], check=True)
    thumbnail(s, thumb_out, path)
    # scene timings (after the opening logo card) for chapters in the description
    json.dump({'scenes': durs, 'pad': 0.35, 'offset': LOGO_SECS}, open(os.path.splitext(out)[0] + '.timing.json', 'w'))
    print(out, thumb_out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
