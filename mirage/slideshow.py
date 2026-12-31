"""Rotating background for a Mirage video or Short (Sello, 29 Nov 2026; free clips and quicker changes 31 Dec 2026).

    from slideshow import make_bg
    make_bg(['a.jpg', 'b.jpg', 'sea.mp4', 'c.jpg'], 1920, 1080, 24, 179.0, 'bg.mp4', seed='Title')

Photos and video clips (.mp4) in one list. The picture changes about every HOLD seconds: every clip plays once, the
photos come round again with another camera move, all joined by soft cross-fades. The first photo is the lead: it opens
the video, so it is the frame YouTube shows first.
"""
import os
import subprocess

from PIL import Image, ImageFilter

XF = 1.6      # cross-fade seconds
HOLD = 15.0   # about how long a photo stays
CLIP = 14.0   # longest a clip plays


def is_clip(path):
    return str(path).lower().endswith(('.mp4', '.mov', '.webm'))


def seconds_of(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                check=True, capture_output=True, text=True).stdout)


def timeline(photos, clip_seconds, dur, xf=XF, hold=HOLD, clip=CLIP):
    """[(kind, index, seconds)] covering `dur` with overlaps of `xf`: 'photo' or 'clip'. Starts and ends on a photo."""
    plays = [min(clip, s - .1) for s in clip_seconds]
    while True:
        moving = sum(plays)
        slots = max(photos, len(plays) + 1, round((dur - moving) / hold)) if photos > 1 or plays else 1
        n = slots + len(plays)
        each = (dur + (n - 1) * xf - moving) / slots
        if each >= xf * 2.5 or not plays:
            break
        plays.pop()                                    # too short a video for this many clips
    after = {}
    for j in range(len(plays)):
        after.setdefault(max(1, round((j + 1) * slots / (len(plays) + 1))), []).append(j)
    out = []
    for k in range(slots):
        out.append(('photo', k % photos, each))
        out += [('clip', j, plays[j]) for j in after.get(k + 1, [])]
    return out


def clip_filter(W, H, FPS):
    return f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p'


def encode_clip(src, W, H, FPS, seconds, out, crf='14'):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-an', '-vf', clip_filter(W, H, FPS), '-t', f'{seconds:.3f}',
                    '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', crf, out], check=True)


def join(parts, FPS, dur, out, xf=XF, crf='14', preset='veryfast'):
    """Cross-fade [(file, seconds)] into one silent clip."""
    cmd, graph, last, at = ['ffmpeg', '-y', '-v', 'error'], [], '0:v', 0.0
    for p, _ in parts:
        cmd += ['-i', p]
    for k in range(1, len(parts)):
        at += parts[k - 1][1] - xf
        graph.append(f'[{last}][{k}:v]xfade=transition=fade:duration={xf}:offset={at:.3f}[x{k}]'); last = f'x{k}'
    cmd += ['-filter_complex', ';'.join(graph), '-map', f'[{last}]'] if graph else []
    subprocess.run(cmd + ['-t', f'{dur:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', preset, '-crf', crf,
                          '-pix_fmt', 'yuv420p', out], check=True)
    return out


def _cover(path, w, h):
    img = Image.open(path).convert('RGB')
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + .5), int(img.height * s + .5)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(radius=3, percent=35, threshold=3))


def make_bg(images, W, H, FPS, dur, out, seed=''):
    photos = [p for p in images if not is_clip(p)]
    clips = [p for p in images if is_clip(p)]
    pngs = []
    for i, p in enumerate(photos):
        q = f'{out}.{i}.png'; _cover(p, W * 2, H * 2).save(q); pngs.append(q)
    s0, parts = sum(map(ord, seed)), []
    for i, (kind, index, sec) in enumerate(timeline(len(photos), [seconds_of(c) for c in clips], dur)):
        part = f'{out}.part{i}.mp4'
        if kind == 'clip':
            encode_clip(clips[index], W, H, FPS, sec, part)
        else:
            nf = int(round(sec * FPS))
            mode = (s0 + i) % 3                       # alternate the camera move per picture
            if mode == 0:   z, x, y = f"(1+0.10*on/{nf})", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
            elif mode == 1: z, x, y = f"(1.10-0.08*on/{nf})", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
            else:           z, x, y = "1.08", f"(iw-iw/zoom)*(0.15+0.7*on/{nf})", "(ih-ih/zoom)/2"
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', str(FPS), '-t', f'{sec:.3f}', '-i', pngs[index],
                            '-vf', f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p",
                            '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '14', part], check=True)
        parts.append((part, sec))
    join(parts, FPS, dur, out)
    for q in pngs + [p for p, _ in parts]:
        try: os.remove(q)
        except OSError: pass
    return out
