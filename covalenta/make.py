#!/usr/bin/env python3
"""Make one Covalenta video or Short in 4K from a plan (GUIDE.md): animated scenes, a natural American female voice, soft music.

    python3 covalenta/make.py PLAN.json OUT_DIR            PREVIEW=1 renders at 1080p size; SHEET=1 only draws stills
Output: video.mp4, thumbnail.jpg, meta.json. The voice is Kokoro's af_heart (free, Apache licence) and the music is made here in code.
"""
import base64, functools, http.server, json, math, os, re, subprocess, sys, threading, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
KOKORO = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))
VOICE, SR, FPS = os.environ.get('KOKORO_VOICE', 'af_heart'), 24000, 30
LIMIT = {'short': 178.5, 'long': 299.5}
HANDLE, SITE = '@CovalentaGlobal', 'https://covalenta.com'
ICONS = {p.stem: p.read_text() for p in (HERE / 'icons').glob('*.svg')}
TYPES = ('points', 'compare', 'doc', 'steps', 'big', 'shares', 'ask', 'hero')
GAP, LEAD, TAIL = 0.26, 0.30, 0.55
SPOKEN = {'Covalenta': 'Covah-lenta', 'covalenta.com': 'Covah-lenta dot com', 'IT ': 'I.T. ', 'VAT': 'V.A.T.'}


def cues_of(kind, p):
    """The phrase in the narration that brings each item in, in the order studio.html numbers them."""
    if kind == 'compare':
        return [c for s in ('left', 'right') for c in (p[s].get('cues') or [None] * len(p[s]['items']))]
    if kind == 'ask':
        return [p.get('good_cue'), p.get('bad_cue')]
    if kind in ('big', 'hero', 'outro'):
        return [p.get('cue')]
    return [x.get('cue') for x in p.get('lines' if kind == 'doc' else 'items', [])]


def sentences(text):
    return [s for s in re.split(r'(?<=[.?!])\s+', ' '.join(text.split())) if s]


@functools.lru_cache(None)
def voice():
    from kokoro_onnx import Kokoro
    return Kokoro(str(KOKORO / 'kokoro.onnx'), str(KOKORO / 'voices.bin'))


def speak(text):
    for a, b in SPOKEN.items():
        text = text.replace(a, b)
    s, _ = voice().create(text, voice=VOICE, speed=float(os.environ.get('SPEED', '0.98')), lang='en-us')
    s = np.asarray(s, np.float32)
    loud = np.flatnonzero(np.abs(s) > 0.006)
    return s[max(0, loud[0] - 500):loud[-1] + 1800] if len(loud) else s


def scenes_of(plan):
    out = [{'type': 'title', 'params': {'kicker': plan['kicker'], 'title': plan['title'], 'icon': plan['icon']}, 'say': plan['hook'], 'chapter': 'Intro'}]
    for s in plan['scenes']:
        if s['type'] not in TYPES:
            raise SystemExit(f"unknown scene type {s['type']}")
        out.append(dict(s))
    out.append({'type': 'outro', 'params': {'line': 'New video and Short every day'}, 'chapter': 'Covalenta',
                'say': plan.get('outro_say') or 'For more practical advice, subscribe, or visit covalenta.com.'})
    return out


def build_audio(scenes, tall):
    """Speak every sentence; its real start time places the pictures and captions."""
    t, track, caps, problems = 0.0, [], [], []
    for n, s in enumerate(scenes):
        s['start'], pos, spans, chunk = t, LEAD if n else 0.12, [], []
        chunk.append(np.zeros(int(pos * SR), np.float32))
        for sent in sentences(s['say']):
            a = speak(sent); d = len(a) / SR
            spans.append((sent, pos, d)); chunk += [a, np.zeros(int(GAP * SR), np.float32)]
            pos += d + GAP
            words, line, lines = sent.split(), '', []
            limit = 30 if tall else 52
            for w in words:
                if line and len(line) + len(w) + 1 > limit:
                    lines.append(line); line = w
                else:
                    line = (line + ' ' + w).strip()
            lines.append(line)
            if len(lines) > 1 and len(lines[-1]) < 9:      # no lonely last word
                joined = (lines[-2] + ' ' + lines[-1]).split(); lines[-2:] = [' '.join(joined[:len(joined) // 2]), ' '.join(joined[len(joined) // 2:])]
            c, size = t + pos - d - GAP, sum(len(x) + 1 for x in lines)
            for x in lines:
                e = c + d * (len(x) + 1) / size
                caps.append([round(c, 3), round(e, 3), x]); c = e
            caps[-1][1] = round(caps[-1][1] + 0.12, 3)
        s['dur'] = pos + TAIL - GAP + (1.2 if n == len(scenes) - 1 else 0)
        s['cues'] = []
        for q in cues_of(s['type'], s['params']):
            hit = None
            for sent, a, d in spans:
                i = sent.lower().find(q.lower()) if q else -1
                if i >= 0:
                    hit = max(0.2, a + d * i / len(sent) - 0.15); break
            if q and hit is None:
                problems.append(f'scene {n}: cue "{q}" is not in its narration')
            s['cues'].append(hit if hit is not None else 0.45 + 0.35 * len(s['cues']))
        block = np.concatenate(chunk); need = int(round(s['dur'] * SR)); block = block[:need] if len(block) > need else np.pad(block, (0, need - len(block)))
        track.append(block); t += need / SR; s['dur'] = need / SR
    return np.concatenate(track), t, caps, problems


def music(total):
    """A quiet, warm bed: slow chords and a few soft notes, original and made here, so there is nothing to licence."""
    n = int(total * SR); x = np.arange(n, dtype=np.float32) / SR; out = np.zeros(n, np.float32)
    chords, bar = [(130.81, 196.0, 261.63, 329.63), (110.0, 164.81, 261.63, 329.63), (87.31, 174.61, 261.63, 349.23), (98.0, 196.0, 246.94, 293.66)], 5.0
    for b in range(int(total / bar) + 1):
        a, z = int(max(0, b * bar - .8) * SR), int(min(total, (b + 1) * bar + .8) * SR)
        if a >= z:
            continue
        seg = x[a:z] - b * bar; env = np.clip((seg + .8) / 1.6, 0, 1) * np.clip((bar + .8 - seg) / 1.6, 0, 1)
        for i, f in enumerate(chords[b % 4]):
            out[a:z] += env * (np.sin(2 * np.pi * f * seg + i) + .35 * np.sin(2 * np.pi * f * 1.003 * seg) + .12 * np.sin(4 * np.pi * f * seg)) * .1
        for k, step in enumerate((0, 2, 3, 1)):
            p = int((b * bar + .625 + k * 1.25) * SR); m = min(n - p, int(1.6 * SR))
            if m > 0:
                y = x[:m]; out[p:p + m] += np.sin(2 * np.pi * chords[b % 4][step] * 2 * y) * np.exp(-3.2 * y) * np.clip(y * 60, 0, 1) * .11
    return out * np.clip(x / 1.5, 0, 1) * np.clip((total - x) / 2.0, 0, 1)


def wav(path, data):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(data, -1, 1) * 32767).astype('<i2').tobytes())


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(HERE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{srv.server_port}/studio.html'


class Page:
    def __init__(self, url, plan, scale):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome', args=['--hide-scrollbars', '--force-color-profile=srgb'])
        w, h = (1080, 1920) if plan['tall'] else (1920, 1080)
        self.page = self.browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
        # Chrome's capture ignores device_scale_factor, so the clip asks for the size: the page is drawn again at that scale, not enlarged.
        self.clip = {'x': 0, 'y': 0, 'width': w, 'height': h, 'scale': scale}
        self.page.goto(url); self.layout = self.page.evaluate('([p,i])=>load(p,i)', [plan, ICONS])
        self.cdp = self.page.context.new_cdp_session(self.page)

    def shot(self, t, quality=92):
        self.page.evaluate('t=>at(t)', t)
        return base64.b64decode(self.cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': quality, 'optimizeForSpeed': True, 'clip': self.clip})['data'])

    def close(self):
        self.browser.close(); self.pw.stop()


def film(url, plan, scale, first, last, out):
    page = Page(url, plan, scale)
    from PIL import Image; import io
    got, want = Image.open(io.BytesIO(page.shot(first / FPS))).size, (page.clip['width'] * scale, page.clip['height'] * scale)
    if got != want:      # stop at once rather than after a whole render
        raise SystemExit(f'frames come out at {got}, not {want}')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast', '-crf', '18', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    for f in range(first, last):
        enc.stdin.write(page.shot(f / FPS))
    enc.stdin.close(); page.close()
    if enc.wait():
        raise SystemExit('video encoding failed')


def stamp(s):
    return f'{int(s) // 60}:{int(s) % 60:02d}'


def describe(plan, fmt, scenes, total):
    keys = [k.strip() for k in plan['keywords']]
    parts = [plan['summary']]
    if fmt == 'long':
        ch = [(s['start'], s['chapter']) for s in scenes if s.get('chapter')]
        ch = [c for i, c in enumerate(ch) if i == 0 or c[0] - ch[i - 1][0] >= 10]
        if len(ch) >= 3:
            parts.append('Chapters\n' + '\n'.join(f'{stamp(a)} {b}' for a, b in ch))
    parts.append(f'More advice, and licensed professionals: {SITE}')
    parts.append('Full narration\n' + '\n\n'.join(s['say'] for s in scenes))
    parts.append('This is general guidance, not professional advice. Rules and requirements vary by area.')
    parts.append(f'Covalenta: one request, one fixed price, one licensed professional. Subscribe: https://www.youtube.com/{HANDLE}')
    tags = ['#' + ''.join(w[0].upper() + w[1:] for w in re.findall(r'\w+', k)) for k in keys[:3]] + ['#Covalenta'] + (['#Shorts'] if fmt == 'short' else [])
    parts.append(' '.join(tags))
    text = '\n\n'.join(parts)
    if len(text.encode()) > 4950:      # the narration is never cut (Sello, 24 Dec 2026)
        text = '\n\n'.join(p for p in parts if not p.startswith('Chapters\n'))
    if len(text.encode()) > 5000:
        raise SystemExit(f'DESCRIPTION TOO LONG ({len(text.encode())} bytes): shorten the narration')
    return {'title': plan['seo_title'] + (' #shorts' if fmt == 'short' else ''), 'description': text, 'tags': keys + ['Covalenta', 'hiring tips', 'home improvement tips'][:max(1, 12 - len(keys))]}


def main():
    plan_path, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(plan_path.read_text()); fmt = plan['format']; tall = fmt == 'short'
    scenes = scenes_of(plan)
    speech, total, caps, qc = build_audio(scenes, tall)
    if total > LIMIT[fmt]:
        raise SystemExit(f'{fmt} runs {total:.0f} s, over {LIMIT[fmt]:.0f} s')
    total = math.ceil(total * FPS) / FPS
    payload = {'tall': tall, 'total': total, 'captions': caps, 'scenes': [{k: s[k] for k in ('type', 'params', 'start', 'dur', 'cues')} for s in scenes]}
    url, scale = serve(), 1 if os.environ.get('PREVIEW') else 2
    page = Page(url, payload, 1)
    for x in page.layout:
        if x['scale'] < (0.62 if tall else 0.66):
            qc.append(f"scene {x['n']} ({x['type']}) is too full: text shrank to {x['scale']:.0%}")
        if x['over']:
            qc.append(f"scene {x['n']} ({x['type']}) has text wider than its box")
    for i, s in enumerate(scenes):
        for k, c in enumerate(s['cues']):
            if c > s['dur'] - 0.8:
                qc.append(f'scene {i}: item {k + 1} appears only as the scene ends')
    stills = [page.shot(s['start'] + s['dur'] - 0.45, 85) for s in scenes]
    page.close()
    from PIL import Image; import io
    ims = [Image.open(io.BytesIO(b)) for b in stills]; w = 300 if tall else 640; h = round(ims[0].height * w / ims[0].width); cols = 5 if tall else 3
    sheet = Image.new('RGB', (cols * w, -(-len(ims) // cols) * h), 'white')
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), (i % cols * w, i // cols * h))
    sheet.save(out / 'scenes.jpg', quality=88)
    thumb = Page(url, {'tall': tall, 'still': True, 'total': 10, 'captions': [], 'scenes': [{'type': 'title', 'start': 0, 'dur': 10, 'cues': [], 'params': {'kicker': plan['kicker'], 'title': plan.get('thumb') or plan['title'], 'icon': plan['icon']}}]}, 1)
    Image.open(io.BytesIO(thumb.shot(5))).resize((720, 1280) if tall else (1280, 720)).save(out / 'thumbnail.jpg', quality=92); thumb.close()
    meta = {**describe(plan, fmt, scenes, total), 'format': fmt, 'seconds': round(total, 1), 'transcript': [s['say'] for s in scenes], 'qc': qc,
            'scenes': [{k: s[k] for k in ('type', 'params', 'say', 'start', 'dur')} for s in scenes]}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(f'{fmt} {total:.1f}s, {len(scenes)} scenes;', '; '.join(qc) or 'layout OK')
    wav(out / 'voice.wav', speech); wav(out / 'music.wav', music(total))
    # Voice: rumble out, gentle compression, a little presence. Music sits far below and ducks under speech.
    mix = ("[0]highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=2,equalizer=f=3200:t=q:w=1.1:g=1.8,asplit[v][k];"
           "[1]volume=0.16[m];[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=500[d];[v][d]amix=2:normalize=0,aresample=48000,loudnorm=I=-14:TP=-1.8:LRA=9,aresample=48000[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'voice.wav'), '-i', str(out / 'music.wav'), '-filter_complex', mix, '-map', '[a]', '-ac', '2', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total:.3f}', str(out / 'audio.m4a')], check=True)
    if os.environ.get('SHEET'):
        return
    frames, jobs = round(total * FPS), int(os.environ.get('JOBS', str(max(2, os.cpu_count() - 1))))
    cuts = [round(frames * i / jobs / 60) * 60 for i in range(jobs)] + [frames]
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(lambda i: film(url, payload, scale, cuts[i], cuts[i + 1], out / f'part{i}.mp4'), range(jobs)))
    (out / 'parts.txt').write_text(''.join(f"file 'part{i}.mp4'\n" for i in range(jobs)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(out / 'parts.txt'), '-i', str(out / 'audio.m4a'), '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', str(out / 'video.mp4')], check=True)
    for p in [*out.glob('part*'), out / 'voice.wav', out / 'music.wav', out / 'audio.m4a']:
        p.unlink()


if __name__ == '__main__':
    main()
