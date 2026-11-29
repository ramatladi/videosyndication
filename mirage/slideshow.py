"""Rotating photo background for a Mirage video or Short (Sello, 29 Nov 2026): 2-5 photos, each with its own slow
camera move, joined by soft cross-fades, rendered once to a silent clip that video.py / video_short.py use as their
background instead of the single still.

    from slideshow import make_bg
    make_bg(['a.jpg', 'b.jpg', 'c.jpg'], 1920, 1080, 24, 179.0, 'bg.mp4', seed='Title')

The first photo is the lead (it opens the video, so it is the frame YouTube shows first).
"""
import subprocess
from PIL import Image, ImageFilter

XF = 1.6   # cross-fade seconds


def _cover(path, w, h):
    img = Image.open(path).convert('RGB')
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(radius=3, percent=35, threshold=3))


def make_bg(images, W, H, FPS, dur, out, seed=''):
    n = len(images)
    seg = (dur + (n - 1) * XF) / n                    # n segments overlap by XF and add up to dur
    nf = int(round(seg * FPS))
    pngs = []
    for i, p in enumerate(images):
        q = f'{out}.{i}.png'; _cover(p, W * 2, H * 2).save(q); pngs.append(q)
    s0 = sum(map(ord, seed))
    inputs, parts = [], []
    for i, q in enumerate(pngs):
        inputs += ['-loop', '1', '-framerate', str(FPS), '-t', f'{seg:.3f}', '-i', q]
        mode = (s0 + i) % 3                           # alternate the camera move per photo
        if mode == 0:   z, x, y = f"(1+0.10*on/{nf})", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
        elif mode == 1: z, x, y = f"(1.10-0.08*on/{nf})", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
        else:           z, x, y = "1.08", f"(iw-iw/zoom)*(0.15+0.7*on/{nf})", "(ih-ih/zoom)/2"
        parts.append(f"[{i}:v]zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[s{i}]")
    last = 's0'
    for k in range(1, n):
        parts.append(f"[{last}][s{k}]xfade=transition=fade:duration={XF}:offset={k * (seg - XF):.3f}[x{k}]")
        last = f'x{k}'
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(parts), '-map', f'[{last}]',
           '-t', f'{dur:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', out]
    subprocess.run(cmd, check=True)
    for q in pngs:
        try: __import__('os').remove(q)
        except OSError: pass
    return out
