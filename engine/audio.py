#!/usr/bin/env python3
"""Audio for a cast-engine episode: per-character natural human voices (Kokoro), timeline, lip-sync envelopes, music mood, SFX.
usage: python3 engine/audio.py episodes/epNNN.json WORKDIR"""
import subprocess, json, math, os, sys, wave
import numpy as np

EP = json.load(open(sys.argv[1])); WD = sys.argv[2]
os.makedirs(f'{WD}/lines', exist_ok=True)
SR = 44100; FPS = 30; CINE_SHORT = EP.get('format') == 'short' and EP.get('style') == 'cinema'
# Sello, 25 Dec 2026: cartoon Shorts run 35-50 s and open on the first spoken line (no hook card, no fade from black).
INTRO = 0.0 if CINE_SHORT else float(EP.get('intro_seconds', 3.0)); OUTRO = 0.9 if CINE_SHORT else float(EP.get('outro_seconds', 3.0))
SHORT_MIN, SHORT_MAX = 35.0, 50.0
POST = 0.22 if CINE_SHORT else 0.45   # default silence after a line
# Natural human voices (Kokoro). `voice.id` picks one; old Festival `base` names map to a default.
HUMAN = ['af_heart', 'af_bella', 'af_nicole', 'af_sarah', 'af_jessica', 'af_river', 'af_nova', 'af_kore', 'af_aoede',
         'am_michael', 'am_adam', 'am_eric', 'am_liam', 'am_onyx', 'am_echo', 'am_puck', 'am_fenrir',
         'bf_emma', 'bf_isabella', 'bf_alice', 'bf_lily', 'bm_george', 'bm_lewis', 'bm_daniel', 'bm_fable']
OLD = {'slt': 'af_heart', 'us1': 'af_sarah', 'kal': 'am_michael', 'us2': 'am_onyx', 'us3': 'am_eric', 'en1': 'bm_george'}
CAST = {c['id']: c for c in EP['cast']}
# Sello, 10 Dec 2026: only people speak. Animals and objects never talk; a dog can bark ("bark": "<dog id>" on a line).
if EP.get('style') == 'cinema':
    for _i, _ln in enumerate(EP['lines']):
        for _c in (list(CAST) if _ln['spk'] == 'all' else (_ln['spk'] if isinstance(_ln['spk'], list) else [_ln['spk']])):
            if CAST[_c].get('kind', 'person') != 'person':
                sys.exit(f'NON-HUMAN SPEAKER: line {_i + 1} gives dialogue to "{_c}" ({CAST[_c].get("kind")}). Only people speak; '
                         f'give the line to a person, and use "bark": "{_c}" for a dog.')
# Sello, 10 Dec 2026: in the cinema style only people speak. Animals and objects may be in the scene but never talk.
if EP.get('style') == 'cinema':
    for _i, _ln in enumerate(EP['lines']):
        for _c in (list(CAST) if _ln['spk'] == 'all' else (_ln['spk'] if isinstance(_ln['spk'], list) else [_ln['spk']])):
            if CAST[_c].get('kind', 'person') != 'person':
                sys.exit(f"ONLY PEOPLE SPEAK: line {_i} is spoken by '{_c}' ({CAST[_c].get('kind')}). Animals and objects stay silent: "
                         f"give the line to a person, and show the animal with 'react' (an emotion) or a sound such as 'after': 'bark'.")
rg = np.random.default_rng(EP.get('id', 1))
_K = None
def kokoro():
    global _K
    if _K is None:
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from speech import Kokoro   # says years, money, acronyms and names as people do
        m = os.path.expanduser('~/.cache/kokoro')
        _K = Kokoro(f'{m}/kokoro.onnx', f'{m}/voices.bin')
    return _K

def synth(cid, text, path):
    v = CAST[cid].get('voice', {})
    vid = v.get('id') or OLD.get(v.get('base', 'slt'), 'af_heart')
    if vid not in HUMAN: vid = 'af_heart'
    # small pitch nudges only (+-2 semitones) so voices stay human, never cartoonish
    semi = max(-2.0, min(2.0, float(v.get('pitch', 0)))); speed = max(0.85, min(1.15, float(v.get('tempo', 1.0))))
    import soundfile as sf
    a, sr = kokoro().create(text, voice=vid, speed=speed, lang='en-gb' if vid[0] == 'b' else 'en-us')
    sf.write(f'{WD}/lines/raw.wav', a, sr)
    r = 2 ** (semi / 12)
    af = (f'aresample={SR},asetrate={SR}*{r:.5f},aresample={SR},atempo={1 / r:.5f},'
          f'highpass=f=70,acompressor=threshold=0.15:ratio=2.5:attack=5:release=80,silenceremove=start_periods=1:start_threshold=-50dB,'
          f'areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{WD}/lines/raw.wav', '-af', af, '-ac', '1', '-ar', str(SR), path], check=True)
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x / (np.max(np.abs(x)) + 1e-9) * 0.8

def spk_list(s):
    if s == 'all': return list(CAST)
    return s if isinstance(s, list) else [s]

# ---------------------------------------------------------------- timeline
# Every episode is stretched to exactly TARGET seconds (episode 'target_seconds', 175 = 2:55 to 1795 = 29:55) by adding small pauses
# between lines and a longer outro. Scripts that run long or far too short fail with a clear message.
# 'min_seconds' lets a series with short formats (Best Earthly Memes: 60 s videos, 30 s Shorts) go below 2:55.
TARGET = min(1795.0, max(float(EP.get('min_seconds', 175)), float(EP.get('target_seconds', 175))))  # 2:55 minimum, 29:55 maximum
synth_all = []
if EP.get('style') == 'cinema':   # Sello, 10 Dec 2026: like real life, only people talk; animals and objects never speak (dogs may bark)
    for ln in EP['lines']:
        for c in spk_list(ln['spk']):
            if CAST[c].get('kind', 'person') != 'person':
                sys.exit(f'ONLY PEOPLE SPEAK: line "{ln["text"][:40]}" is spoken by {c} ({CAST[c].get("kind")}). Give it to a person; use "bark" for a dog.')
for i, ln in enumerate(EP['lines']):
    ids = spk_list(ln['spk'])
    clips = {c: synth(c, ln['text'], f'{WD}/lines/{i:02d}_{c}.wav') for c in ids}
    synth_all.append((ln, ids, clips, max(len(c) for c in clips.values()) / SR))
natural = INTRO + OUTRO + sum(ln.get('pre', 0.0) + d + ln.get('post', POST) + float(ln.get('dance', 0)) + (0.7 if ln.get('bark') else 0) for ln, _, _, d in synth_all)
nl = len(synth_all)
if CINE_SHORT:
    if natural > SHORT_MAX:
        sys.exit(f'SCRIPT TOO LONG: this Short runs {natural:.1f}s; Shorts are {SHORT_MIN:.0f}-{SHORT_MAX:.0f}s (Sello, 25 Dec 2026, whatever a task prompt says) - cut {natural - SHORT_MAX:.1f}s of lines.')
    if natural + 0.15 * nl < SHORT_MIN:
        sys.exit(f'SCRIPT TOO SHORT: this Short runs {natural:.1f}s; Shorts are {SHORT_MIN:.0f}-{SHORT_MAX:.0f}s - add about {SHORT_MIN - natural - 0.15 * nl:.1f}s of lines.')
    TARGET = max(SHORT_MIN, math.ceil(natural * FPS) / FPS)   # as long as the lines need, no padding
extra = TARGET - natural
if extra < 0:
    sys.exit(f'SCRIPT TOO LONG: natural length {natural:.1f}s exceeds the {TARGET:.0f}s target by {-extra:.1f}s - cut lines or shorten them.')
per_gap = min(0.7, extra / nl)
outro_add = extra - per_gap * nl
if outro_add > 4.0:
    sys.exit(f'SCRIPT TOO SHORT: natural length {natural:.1f}s; needs about {outro_add - 4.0 + 0.1:.1f}s more dialogue to reach {TARGET:.0f}s - add lines.')
OUTRO += outro_add
t = INTRO; barks = []; lines = []; tracks = {}; sfx = []; dances = []; scene = EP.get('scene', 'studio')
for i, (ln, ids, clips, dur) in enumerate(synth_all):
    t += ln.get('pre', 0.0)
    if ln.get('scene') and ln['scene'] != scene and i > 0:
        sfx.append((t - 0.55, 'whoosh'))
    scene = ln.get('scene', scene)
    lines.append(dict(i=i, spk=ids, text=ln['text'], shot=ln.get('shot', 'CU'), gesture=ln.get('gesture'),
                      jump=bool(ln.get('jump')), start=round(t, 3), end=round(t + dur, 3), scene=scene,
                      emotion=ln.get('emotion'), react=ln.get('react'), cast=ln.get('cast'), bark=ln.get('bark')))
    for c, x in clips.items(): tracks.setdefault(c, []).append((t, x))
    for dog in ([ln['bark']] if isinstance(ln.get('bark'), str) else ln.get('bark') or []):
        barks.append((lines[-1]['end'] + 0.15, dog))
    t += dur + ln.get('post', POST) + per_gap + (0.7 if ln.get('bark') else 0)
    if ln.get('after'):
        sfx.append((lines[-1]['end'] + 0.2, ln['after']))
    if ln.get('bark'):
        sfx.append((lines[-1]['end'] + 0.15, 'bark:' + ln['bark']))
    if float(ln.get('dance', 0)) > 0:   # a dance (and sing-along) break right after this line, to the episode's song
        dances.append((round(t, 3), round(t + float(ln['dance']), 3), ln.get('dance_who') or list(CAST)))
        t += float(ln['dance'])
END = t; TOTAL = TARGET
N = int(TOTAL * SR); dry = np.zeros((2, N)); wet = np.zeros((2, N)); t_all = np.arange(N) / SR

def add(t0, sig, g=1.0, pan=0.0, send=0.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); a = (pan + 1) * math.pi / 4; seg = sig[:j - i] * g
    dry[0, i:j] += seg * math.cos(a); dry[1, i:j] += seg * math.sin(a)
    if send: wet[0, i:j] += seg * send * math.cos(a); wet[1, i:j] += seg * send * math.sin(a)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo=None, hi=None):
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, n)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(freq, d=1.2, bright=1.0):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * freq * k * t) * (bright ** (k - 1)) / k * np.exp(-t * (3 + 2 * k)) for k in range(1, 6))
    return s * np.minimum(1, t / 0.003)
def mbox(freq, d=1.8):
    t = tt(d)
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 5)) * np.minimum(1, t / 0.002) * np.exp(-t * 2.6)
def pad(freqs, d, att=0.4):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * t + k) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t) for k, f in enumerate(freqs))
    env = np.minimum(1, t / att) * np.minimum(1, (d - t) / 0.4); return s * env / len(freqs)
def organ(freq, d=2.0, dec=1.2):
    t = tt(d); s = sum(np.sin(2 * np.pi * freq * k * t * (1 + 0.0015 * k)) / k ** 1.3 for k in range(1, 9))
    return s * np.minimum(1, t / 0.03) * np.exp(-t * dec)
def kick():
    t = tt(0.35); return np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)
def snare(d=0.2):
    t = tt(d); return bp(rg.standard_normal(len(t)), 800, 7000) * np.exp(-t * 22) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
def hat():
    t = tt(0.06); return bp(rg.standard_normal(len(t)), 6000, None) * np.exp(-t * 70)

# ---------------------------------------------------------------- voices + envelopes
nfr = int(TOTAL * FPS) + 1; env = {}
ids = list(CAST)
for k, (c, clips) in enumerate(tracks.items()):
    tr = np.zeros(N)
    for t0, x in clips:
        i = int(t0 * SR); tr[i:i + len(x)] += x[:max(0, N - i)]
    pan = (ids.index(c) / max(1, len(ids) - 1) - 0.5) * 0.5 if len(ids) > 1 else 0
    add(0, tr, 0.85, pan, 0.15)
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(tr[q * hop:(q + 1) * hop] ** 2)) if q * hop < N else 0 for q in range(nfr)])
    ref = np.percentile(rms[rms > 0.01], 90) if np.any(rms > 0.01) else 1
    env[c] = np.clip(np.convolve(np.clip(rms / ref, 0, 1.2), [0.25, 0.5, 0.25], mode='same'), 0, 1)
if EP.get('style') == 'cinema':   # a dog's (or cat's) mouth opens with each bark or meow
    def _present(k):
        for j in range(k, -1, -1):
            if EP['lines'][j].get('cast'): return EP['lines'][j]['cast']
        return list(CAST)
    for k, ln in enumerate(EP['lines']):
        if ln.get('after') not in ('bark', 'meow'): continue
        want = 'dog' if ln['after'] == 'bark' else 'cat'
        tb = lines[k]['end'] + 0.2
        for c in _present(k):
            if CAST.get(c, {}).get('kind') != want: continue
            e = env.setdefault(c, np.zeros(nfr))
            for off in (0.0, 0.3, 0.6):
                f0 = int((tb + off) * FPS)
                for q, v in enumerate((0.6, 1.0, 0.85, 0.5, 0.2)):
                    if 0 <= f0 + q < nfr: e[f0 + q] = max(e[f0 + q], v)
for tb, dog in barks:
    e = env.setdefault(dog, np.zeros(nfr))
    for k in range(2):
        f0 = int((tb + k * 0.28) * FPS); e[f0:f0 + 5] = np.maximum(e[f0:f0 + 5], [0.6, 1.0, 0.9, 0.5, 0.2][:len(e[f0:f0 + 5])])
np.savez(f'{WD}/env.npz', **env)

# ---------------------------------------------------------------- music
duck = np.ones(N)
for ln in lines: duck[int(ln['start'] * SR):int(ln['end'] * SR)] = 0.5
duck = np.convolve(duck, np.ones(4410) / 4410, mode='same')
mood = EP.get('music', 'upbeat')
music = np.zeros(N)
song = None
if EP.get('music_file'):   # a finished track (e.g. a Mirage Tropical Records song): quiet bed, full level in dance breaks
    import soundfile as _sf
    _a, _sr = _sf.read(EP['music_file'], always_2d=True)
    if _sr != SR:
        _idx = np.arange(0, len(_a), _sr / SR); _a = np.stack([np.interp(_idx, np.arange(len(_a)), _a[:, c]) for c in range(2)], 1)
    o = int(float(EP.get('music_offset', 0)) * SR); _a = _a[o:o + N]
    song = np.zeros((2, N)); song[:, :len(_a)] = _a.T[:2]
    lvl = np.full(N, float(EP.get('music_bed', 0.22)))
    for a0, a1, _ in dances: lvl[int(a0 * SR):int(a1 * SR)] = 0.95
    for ln in lines: lvl[int(ln['start'] * SR):int(ln['end'] * SR)] = np.minimum(lvl[int(ln['start'] * SR):int(ln['end'] * SR)], 0.12)
    lvl = np.convolve(lvl, np.ones(8820) / 8820, mode='same')
    fade = np.minimum(1, t_all / 0.5) * np.clip((TOTAL - t_all) / 1.5, 0, 1)
    song *= lvl * fade
    # dancers "sing along": their mouths follow the song's loudness during dance breaks
    mono = np.abs(song).mean(0); hop = SR // FPS
    mr = np.array([mono[q * hop:(q + 1) * hop].mean() if q * hop < N else 0 for q in range(nfr)])
    mr = np.clip(mr / (np.percentile(mr[mr > 0], 95) + 1e-9), 0, 1) if np.any(mr > 0) else mr
    for a0, a1, who in dances:
        for c in who:
            if c in env: e = env[c]
            else: e = env[c] = np.zeros(nfr)
            f0, f1 = int(a0 * FPS), min(nfr, int(a1 * FPS)); e[f0:f1] = np.maximum(e[f0:f1], 0.7 * mr[f0:f1] * (0.6 + 0.4 * np.abs(np.sin(np.arange(f1 - f0) * 0.9))))
    np.savez(f'{WD}/env.npz', **env)
    mood = 'file'
def mput(t0, sig, g):
    i = int(t0 * SR)
    if 0 <= i < N: j = min(N, i + len(sig)); music[i:j] += sig[:j - i] * g
if mood == 'spooky':
    seq = [74, 69, 77, 69, 76, 69, 73, 69, 74, 69, 77, 69, 79, 77, 76, 73]
    for j, tn in enumerate(np.arange(0.2, END, 0.5)): mput(tn, mbox(mf(seq[j % len(seq)])), 0.06)
    music += 0.03 * (np.sin(2 * np.pi * 73.42 * t_all) + 0.5 * np.sin(2 * np.pi * 110 * t_all)) * np.minimum(1, t_all / 2)
elif mood == 'dramatic':
    chords = [[50, 53, 57, 62], [46, 50, 53, 58], [53, 57, 60, 65], [48, 52, 55, 60]]
    for j, tn in enumerate(np.arange(0.0, END, 4.0)):
        mput(tn, pad([mf(m) for m in chords[j % 4]], 4.3, 1.2), 0.05)
        mput(tn, kick(), 0.18)
    for j, tn in enumerate(np.arange(0.0, END, 1.0)): mput(tn, pluck(mf(74 + [0, 3, 7, 3][j % 4]), 1.0, 0.5), 0.025)
elif mood == 'lofi':
    chords = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    beat = 60 / 80
    for j, tn in enumerate(np.arange(0.0, END, beat * 4)):
        for m in chords[j % 4]: mput(tn, pluck(mf(m), 3.0, 0.4), 0.035)
        for b in range(4):
            if b in (0, 2): mput(tn + b * beat, kick(), 0.16)
            if b in (1, 3): mput(tn + b * beat, snare(), 0.07)
            mput(tn + b * beat + beat / 2, hat(), 0.04)
    music += bp(rg.standard_normal(N), 1000, 6000) * 0.004 * (rg.random(N) > 0.9995) * 30 + bp(rg.standard_normal(N), 200, 3000) * 0.003
elif mood == 'file':
    pass
elif mood in ('cinematic', 'tender', 'adventure'):   # feature-film score: piano arpeggios over warm strings, a celesta on top
    bpm = {'cinematic': 76, 'tender': 66, 'adventure': 104}[mood]; beat = 60 / bpm
    prog = [[48, 55, 64, 67], [43, 55, 62, 67], [45, 57, 60, 64], [41, 53, 60, 65]]   # C G Am F
    if mood == 'tender': prog = [[41, 57, 60, 65], [43, 55, 62, 67], [45, 57, 60, 64], [48, 55, 64, 67]]
    def piano(f, d=2.5):
        x = tt(d); return sum(np.sin(2 * np.pi * f * k * x) * np.exp(-x * (1.6 + 1.3 * k)) / k ** 1.6 for k in range(1, 7)) * np.minimum(1, x / 0.004)
    def strings(fs_, d):
        x = tt(d); s_ = sum(np.sin(2 * np.pi * f * x + 0.3 * np.sin(2 * np.pi * 5.2 * x)) + 0.4 * np.sin(2 * np.pi * f * 2.002 * x) for f in fs_)
        return bp(s_, 120, 3500) * np.minimum(1, x / 1.2) * np.clip((d - x) / 1.0, 0, 1) / len(fs_)
    bar = beat * 4
    for j, tn in enumerate(np.arange(0.0, END + bar, bar)):
        ch = prog[j % 4]
        mput(tn, strings([mf(m) for m in ch[1:]] + [mf(ch[0] - 12)], bar + 1.0), 0.07)
        pat = [0, 2, 3, 1, 2, 3, 1, 2] if mood != 'adventure' else [0, 2, 3, 2, 1, 2, 3, 2]
        for b_ in range(8): mput(tn + b_ * beat / 2, piano(mf(ch[pat[b_]] + 12), 2.2), 0.05)
        mput(tn, piano(mf(ch[0]), 3.5), 0.07)
        if j % 2 == 1: mput(tn + beat * 2, mbox(mf(ch[3] + 24), 2.0), 0.025)
        if mood == 'adventure':
            for b_ in range(4): mput(tn + b_ * beat, kick(), 0.07 if b_ % 2 == 0 else 0.0); mput(tn + b_ * beat + beat / 2, hat(), 0.02)
else:  # upbeat
    beat = 60 / 112; prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    for j, tn in enumerate(np.arange(0.0, END, beat * 4)):
        ch = prog[j % 4]
        for b in range(8):
            mput(tn + b * beat / 2, pluck(mf(ch[[0, 1, 2, 1, 0, 2, 1, 2][b]] + 12), 0.6, 0.7), 0.04)
        mput(tn, pluck(mf(ch[0] - 12), 1.5, 0.3), 0.09); mput(tn + 2 * beat, pluck(mf(ch[0] - 12), 1.5, 0.3), 0.07)
        for b in range(4):
            mput(tn + b * beat, kick(), 0.10 if b % 2 == 0 else 0)
            if b % 2: mput(tn + b * beat, snare(0.12), 0.045)
cut = int(END * SR); music[cut:] *= np.exp(-(t_all[cut:] - END) * 3)
add(0, music * duck * np.minimum(1, t_all / 0.8), 1.0, 0, 0.3)
if song is not None: dry += song * 0.9

# ---------------------------------------------------------------- SFX
for t0, kind in sfx:
    if kind == 'sting':
        for k, m in enumerate((50, 49, 46)):
            add(t0 + k * 0.32, organ(mf(m), 1.6 if k == 2 else 0.4, 1.0 if k == 2 else 5), 0.07 if k < 2 else 0.1, 0, 0.6)
    elif kind == 'boing':
        x = tt(0.5); add(t0, np.sin(2 * np.pi * np.cumsum(180 + 220 * np.sin(x * 14) * np.exp(-x * 4)) / SR) * np.exp(-x * 5), 0.35)
    elif kind == 'whoosh':
        x = tt(0.45); add(t0, bp(rg.standard_normal(len(x)), 400, 3000) * np.sin(np.pi * x / 0.45) ** 2, 0.4)
    elif kind == 'applause':
        x = tt(2.2); s = bp(rg.standard_normal(len(x)), 800, 6000) * (0.5 + 0.5 * (rg.random(len(x)) > 0.7))
        add(t0, s * np.minimum(1, x / 0.2) * np.clip((2.2 - x) / 0.8, 0, 1), 0.25, 0, 0.4)
    elif kind == 'rimshot':
        add(t0, snare(), 0.5); add(t0 + 0.25, snare(), 0.5); add(t0 + 0.5, bp(rg.standard_normal(SR), 5000, None) * np.exp(-tt(1.0) * 3), 0.2)
    elif kind == 'record_scratch':
        x = tt(0.4); f = 300 + 1200 * np.abs(np.sin(x * 20))
        add(t0, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * bp(rg.standard_normal(len(x)), 500, 4000) * 0.5 * np.exp(-x * 4), 0.3)
    elif kind == 'ding':
        x = tt(1.5); add(t0, (np.sin(2 * np.pi * 1568 * x) + 0.4 * np.sin(2 * np.pi * 3920 * x)) * np.exp(-x * 3), 0.2, 0, 0.5)
    elif kind == 'bark':
        for k in range(2):
            x = tt(0.22); f = 420 * np.exp(-x * 4)
            add(t0 + k * 0.3, bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + rg.standard_normal(len(x)) * 0.4, 250, 2500) * np.sin(np.pi * x / 0.22) ** 0.5, 0.3, 0.2, 0.3)
    elif kind == 'meow':
        x = tt(0.6); f = 700 + 300 * np.sin(np.pi * x / 0.6)
        add(t0, bp(np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR), 300, 3000) * np.sin(np.pi * x / 0.6), 0.15, 0.2, 0.3)
    elif kind.startswith('bark'):   # a real-sounding dog bark (two woofs); the dog's mouth opens with it
        dog = kind.partition(':')[2]
        for k in range(2):
            x = tt(0.22); f0 = 520 - 260 * x / 0.22
            tone = np.sin(2 * np.pi * np.cumsum(f0) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f0) / SR) + 0.3 * np.sin(6 * np.pi * np.cumsum(f0) / SR)
            b_ = (tone * 0.7 + bp(rg.standard_normal(len(x)), 300, 3000) * 0.6) * np.minimum(1, x / 0.01) * np.exp(-x * 14)
            add(t0 + k * 0.32, b_, 0.32, 0.2, 0.3)
            if dog:
                e = env.setdefault(dog, np.zeros(nfr)); f0_, f1_ = int((t0 + k * 0.32) * FPS), int((t0 + k * 0.32 + 0.2) * FPS)
                e[max(0, f0_):min(nfr, f1_)] = 1.0
        np.savez(f'{WD}/env.npz', **env)
    elif kind == 'doorbell':
        for k, m in enumerate((76, 72)): x = tt(1.4); add(t0 + k * 0.45, (np.sin(2 * np.pi * mf(m) * x) + 0.3 * np.sin(2 * np.pi * mf(m) * 2.76 * x)) * np.exp(-x * 2.5), 0.22, 0, 0.4)
    elif kind == 'plane':
        x = tt(6.0); add(t0, bp(rg.standard_normal(len(x)), 80, 1800) * np.sin(np.pi * x / 6.0) ** 2, 0.16, 0.3, 0.3)
    elif kind == 'train_horn':
        x = tt(1.6); add(t0, sum(np.sign(np.sin(2 * np.pi * f * x)) * 0.3 for f in (311, 370, 440)) * np.minimum(1, x / 0.05) * np.clip((1.6 - x) / 0.3, 0, 1), 0.06, -0.3, 0.5)
    elif kind == 'car_horn':
        x = tt(0.5); add(t0, np.sign(np.sin(2 * np.pi * 420 * x)) * np.sign(np.sin(2 * np.pi * 530 * x)) * 0.4 * np.clip((0.5 - x) / 0.1, 0, 1), 0.06, 0.4, 0.2)
    elif kind == 'chime':
        for k, m in enumerate((84, 88, 91, 96)): add(t0 + k * 0.12, mbox(mf(m), 1.8), 0.08, 0, 0.6)
    elif kind == 'crash':   # 2 Jan 2027: a stack of plates hitting the floor (noise burst plus bright clinks)
        x = tt(1.2); add(t0, bp(rg.standard_normal(len(x)), 1500, 9000) * np.exp(-x * 5), 0.35, 0, 0.5)
        for k in range(7):
            xx = tt(0.5); add(t0 + 0.05 + k * 0.09, np.sin(2 * np.pi * (2400 + 530 * k) * xx) * np.exp(-xx * 14), 0.12, 0, 0.5)
    elif kind == 'heartbeat':
        for k in range(3): add(t0 + k * 0.8, kick(), 0.25); add(t0 + k * 0.8 + 0.22, kick(), 0.18)
for tb, dog in barks:   # a real dog's bark: a short pitched yelp with breath noise, twice
    for k in range(2):
        x = tt(0.2); f = 520 * (1 - 0.35 * x / 0.2) * (0.95 + 0.1 * rg.random())
        ph = 2 * np.pi * np.cumsum(f) / SR
        v = sum(np.sin(ph * h) / h ** 0.8 for h in range(1, 9)) + bp(rg.standard_normal(len(x)), 600, 4000) * 1.2
        v = bp(v, 250, 3500) * np.minimum(1, x / 0.008) * np.exp(-x * 14)
        add(tb + k * 0.28, v / (np.max(np.abs(v)) + 1e-9), 0.5, 0.2, 0.35)
# ambience for the cinema-style places, cross-fading at each change of place
if EP.get('style') == 'cinema':
    segs = []; cur = None
    for ln in lines:
        if ln['scene'] != cur: segs.append([ln['scene'], max(0, ln['start'] - 0.45) if segs else 0.0]); cur = ln['scene']
    for i, sg in enumerate(segs): sg.append(segs[i + 1][1] if i + 1 < len(segs) else TOTAL)
    for sc, a0, a1 in segs:
        d = a1 - a0 + 0.6
        if d <= 0.2: continue
        x = tt(d); nz = rg.standard_normal(len(x)); fade = np.minimum(1, x / 0.5) * np.clip((d - x) / 0.6, 0, 1)
        if sc == 'beach':
            amb = bp(nz, 150, 2500) * (0.55 + 0.45 * np.sin(2 * np.pi * x / 6.5) ** 2) * 0.9
            for k in range(int(d / 4)):   # gulls
                gx = tt(0.35); add(a0 + 1.5 + k * 4 + rg.random(), np.sin(2 * np.pi * np.cumsum(1400 - 600 * gx / 0.35) / SR) * np.sin(np.pi * gx / 0.35) * 0.5, 0.035, 0.5, 0.4)
        elif sc == 'airport':
            amb = bp(nz, 60, 900) * 0.5 + bp(nz, 1500, 5000) * 0.12 * (rg.random(len(x)) > 0.97)
            jet = bp(rg.standard_normal(len(x)), 80, 2200) * np.sin(np.pi * ((x % 16) / 16)) ** 6 * 1.2; amb = amb + jet
        elif sc == 'train_station':
            amb = bp(nz, 40, 600) * (0.4 + 0.8 * np.clip(np.sin(np.pi * ((x % 20) / 20) / 0.7), 0, 1)) + bp(nz, 2000, 6000) * 0.05
        elif sc == 'snowy_street':
            amb = bp(nz, 100, 1200) * (0.35 + 0.25 * np.sin(2 * np.pi * x / 9) ** 2)
            for k in range(int(d / 0.25)): add(a0 + k * 0.25, np.sin(2 * np.pi * 2600 * tt(0.08)) * np.exp(-tt(0.08) * 40), 0.006, 0.2, 0.5)   # faint bells
        elif sc == 'cozy_home':
            amb = bp(nz, 200, 3000) * 0.08 + bp(nz, 1000, 6000) * (rg.random(len(x)) > 0.9993) * 6.0
        elif sc == 'city_street':
            amb = bp(nz, 60, 1500) * (0.6 + 0.4 * np.sin(2 * np.pi * x / 5) ** 2)
        elif sc == 'park':
            amb = bp(nz, 300, 3000) * 0.15
            for k in range(int(d / 1.5)): bx_ = tt(0.18); add(a0 + 0.5 + k * 1.5 + rg.random() * 0.5, np.sin(2 * np.pi * np.cumsum(3000 + 900 * np.sin(bx_ * 60)) / SR) * np.sin(np.pi * bx_ / 0.18), 0.02, -0.4, 0.4)
        elif sc == 'plane_cabin':
            amb = bp(nz, 40, 500) * 0.9
        else:
            amb = bp(nz, 100, 2000) * 0.1
        add(a0, amb * fade, 0.05, 0, 0.2)
add(0.2, pluck(mf(72), 1.2), 0.15, 0, 0.5); add(0.2, pluck(mf(79), 1.2), 0.1, 0, 0.5)
add(END + 0.2, pluck(mf(72), 2.0), 0.15, 0, 0.6); add(END + 0.2, pluck(mf(76), 2.0), 0.12, 0, 0.6); add(END + 0.2, pluck(mf(79), 2.0), 0.12, 0, 0.6)

ir_t = tt(1.2)
for ch in range(2):
    ir = bp(rg.standard_normal(len(ir_t)), None, 5000) * np.exp(-ir_t * 4.5); ir /= np.sqrt(np.sum(ir ** 2))
    n2 = 1 << int(np.ceil(np.log2(N + len(ir))))
    dry[ch] += np.fft.irfft(np.fft.rfft(wet[ch], n2) * np.fft.rfft(ir, n2), n2)[:N] * 0.45
dry *= np.minimum(1, t_all / 0.05) * np.clip((TOTAL - t_all) / 0.8, 0, 1)
out = np.tanh(1.4 * dry / np.max(np.abs(dry))) / np.tanh(1.4) * 0.92
with wave.open(f'{WD}/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out.T * 32767).astype(np.int16).tobytes())
json.dump(dict(total=TOTAL, intro=INTRO, end=END, lines=lines, dances=dances), open(f'{WD}/timeline.json', 'w'), indent=1)
print(f'audio ok: {TOTAL:.1f}s, {len(lines)} lines, mood {mood}')
