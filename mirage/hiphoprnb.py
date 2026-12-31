"""American Hip Hop and R&B (@AmericanHipHopAndRandB): re-release Mirage Tropical Records' Hip Hop and R&B/pop songs
on their own YouTube channel, published with the YouTube Data API (no Metricool).

Sello, 11 Dec 2026: "create a channel called American Hip Hop and R&B ... get videos from Mirage Tropical Records,
only hip hop and R&B/pop" and "just have unique description and title" and "do not use metricool".

Every Mirage release with style `hiphop` or `rnb` (mirage/ledger.json) gets one full video on the channel:
- rebuilt from its spec with `song_release.py build`, so it gets its own design (layout, fonts, colours) and starts
  on a different photo of the release's set than the Mirage upload;
- its own title and description (different wording from Mirage's; never the same text twice on the channel);
- staged on the media branch as hiphoprnb/<DATE>/<slug>.mp4 + manifest.json + receipt-ledger.json, which
  .github/workflows/skincare-upload.yml publishes through skincare-daily/yt_publish.py (channel key HIPHOPRNB).

    python3 mirage/hiphoprnb.py MEDIA_CHECKOUT [--only mtr069,mtr070] [--prebuilt DIR] [--max 3] [--slot "YYYY-MM-DD HH:MM"]
    python3 mirage/hiphoprnb.py MEDIA_CHECKOUT --rebuild ahr-mtr069[,ahr-mtr070-short]

--rebuild re-renders already-staged items in place (same day, slug, title and description; new file and checksum), so
.github/workflows/skincare-upload.yml --replace can swap the upload (Sello, 15 Dec 2026: the photo now fills the frame).

Nothing here may mention AI. No AI label is set on the upload (Sello's standing rule).
"""
import argparse, datetime as dt, hashlib, json, os, random, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
HANDLE = '@AmericanHipHopAndRandB'
SERIES = 'hiphoprnb'
RAW = 'https://raw.githubusercontent.com/ramatladi/videosyndication/media/'
SAST = dt.timezone(dt.timedelta(hours=2))
def key_text(k):
    return (k[:-1] + ' minor') if k.endswith('m') else (k + ' major')


STYLES = {'hiphop': 'Hip Hop', 'rnb': 'R&B'}
FIRST = 69   # mtr069 is the first Mirage Hip Hop / R&B release
OWED_FROM = 82   # from here a version held back by the daily cap is made on a later day (older gaps stay empty)

TITLE_FORMS = {
    'hiphop': ['{t} - {a} (Lyrics) | Feel-Good Hip Hop Love Song',
               '{a} - "{t}" | New Hip Hop Love Song with Lyrics',
               '{t} | {a} | Smooth Hip Hop & Rap Love Song (Lyrics)',
               '"{t}" by {a} | Melodic Hip Hop Love Story (Lyric Video)',
               '{a} - {t} | American Hip Hop Love Song 2026 (Lyrics)'],
    'rnb': ['{t} - {a} (Lyrics) | Smooth R&B Pop Love Song',
            '{a} - "{t}" | New R&B Love Song with Lyrics',
            '{t} | {a} | Late-Night R&B & Pop Slow Jam (Lyrics)',
            '"{t}" by {a} | Soulful R&B Love Story (Lyric Video)',
            '{a} - {t} | American R&B Love Song 2026 (Lyrics)'],
}
OPENERS = {
    'hiphop': ['{a} tells the story of {th} in "{t}": warm rap verses, a hook you will hum all day.',
               '"{t}" is {a} at their most honest: a hip hop love song about {th}, built for replays.',
               'New from {a}: "{t}", a laid-back hip hop record about {th}, with a melodic hook and real-life lines.',
               'Turn it up for "{t}" by {a}, a feel-good hip hop love song about {th}.'],
    'rnb': ['{a} sings about {th} in "{t}": silky vocals, lush harmonies and a chorus made for slow dancing.',
            '"{t}" by {a} is a smooth R&B/pop love song about {th}, made for late nights and long drives.',
            'New from {a}: "{t}", an R&B slow jam about {th} with a big, singable hook.',
            'Press play on "{t}" by {a}, a warm R&B/pop love song about {th}.'],
}
MOODS = {'hiphop': ['night drives', 'workouts', 'good-mood mornings', 'summer road trips', 'chilling with friends'],
         'rnb': ['late nights', 'slow dances', 'date nights', 'quiet drives', 'Sunday mornings']}
TAGS = {'hiphop': ['hip hop', 'hip hop love song', 'rap love song', 'melodic hip hop', 'new hip hop 2026', 'american hip hop',
                   'hip hop with lyrics', 'chill rap'],
        'rnb': ['r&b', 'r&b love song', 'rnb music', 'r&b pop', 'slow jams', 'new r&b 2026', 'american r&b', 'r&b with lyrics']}


def lyrics_text(spec):
    raw = (spec.get('source') or {}).get('lyrics') or ''
    out = [re.sub(r'^\[(.+)\]$', r'\1', l.strip()) for l in raw.splitlines()]
    return '\n'.join(out).strip()


def photos(spec):
    p = spec.get('photo') or {}
    allp = [p] + list(p.get('extra') or [])
    allp = [x for x in allp if x.get('url') and x.get('kind') != 'clip']   # this channel picks its own clips (clips_for)
    # start on a different photo than Mirage did (a couple photo when there is one)
    rest = allp[1:]
    first = next((x for x in rest if x.get('kind') == 'couple'), rest[0] if rest else allp[0])
    return [first] + [x for x in allp if x is not first]


def clips_for(spec, rid, kind):
    """Free clips for this channel's version (31 Dec 2026): never the ones in the Mirage upload when others are left."""
    import clips
    shown = [x.get('page') for x in (spec.get('photo') or {}).get('extra') or [] if x.get('kind') == 'clip']
    return clips.pick(f'ahr-{rid}-{kind}', kind, spec.get('theme'), shown)


def used_titles(root):
    seen = set()
    base = os.path.join(root, SERIES)
    if os.path.isdir(base):
        for d in os.listdir(base):
            f = os.path.join(base, d, 'manifest.json')
            if os.path.exists(f):
                seen |= {it['title'].lower() for it in json.load(open(f)).get('items', [])}
    return seen


def staged(root):
    """{release: {'video', 'short'}}: which versions of each release are on the media branch."""
    done = {}
    base = os.path.join(root, SERIES)
    if os.path.isdir(base):
        for d in os.listdir(base):
            f = os.path.join(base, d, 'manifest.json')
            if os.path.exists(f):
                # Only 4K builds count (Sello's standard, 12 Dec 2026); older copies are rebuilt and the upload guard
                # withdraws them.
                for it in json.load(open(f)).get('items', []):
                    if it.get('standard') == '4k':
                        done.setdefault(it['release'], set()).add(it['format'])
    return done


def owed(release, done):
    """The versions still to make. mtr082's Short went out on a day whose one video was already used, and the release then
    counted as finished, so its video would never have been made (22 Dec 2026)."""
    have = done.get(release, set())
    if have and int(release[3:]) < OWED_FROM:
        return []
    return [kind for kind in ('video', 'short') if kind not in have]


def texts(spec, rid, root, ph):
    st = spec['style']; rnd = random.Random(rid + 'hiphoprnb')
    t, a = spec['title'], spec['artist']
    th = (spec.get('theme') or 'love').split('(')[0].strip().rstrip(',')
    taken = used_titles(root)
    forms = TITLE_FORMS[st][:]; rnd.shuffle(forms)
    title = next((f.format(t=t, a=a) for f in forms if f.format(t=t, a=a).lower() not in taken and len(f.format(t=t, a=a)) <= 100),
                 f'{t} - {a} | {STYLES[st]} ({rid})')
    mood = ', '.join(rnd.sample(MOODS[st], 3))
    lines = [rnd.choice(OPENERS[st]).format(t=t, a=a, th=th), '',
             f'Perfect for {mood}.', '',
             f'🔔 Subscribe to American Hip Hop and R&B for new {STYLES[st]} love songs, and turn on notifications.',
             '💬 Tell us in the comments which line hit you hardest.', '',
             f'Song: {t}', f'Artist: {a}', f'Genre: {STYLES[st]}' + (' / Pop' if st == 'rnb' else ''),
             f'Key & tempo: {key_text(spec["key"])} · {spec["bpm"]} BPM' if spec.get('key') and spec.get('bpm') else '',
             'Released by Mirage Tropical Records', '']
    lyr = lyrics_text(spec)
    if lyr:
        lines += [f'LYRICS - "{t}"', lyr, '']
    for x in ph:
        what, page = ('Video' if x.get('kind') == 'clip' else 'Photo'), x.get('page') or ''
        site = next((s for s in ('Pixabay', 'Pexels') if f'{s.lower()}.com' in page), 'Unsplash')
        lines.append(f'{what}: {x.get("photographer", "")} on {site} - {page}')
    lines += ['', f'#{"hiphop" if st == "hiphop" else "rnb"} #{"rap" if st == "hiphop" else "rnbsoul"} #lovesong '
                  f'#{re.sub(r"[^A-Za-z0-9]", "", a)} #AmericanHipHopAndRnB']
    desc = '\n'.join(lines)
    desc = desc.replace('<', '').replace('>', '')[:4900]
    tags = TAGS[st] + [a, t, f'{a} {t}', f'{t} lyrics', 'love song', 'american hip hop and r&b']
    return title, desc, tags


def build(spec_path, rid, ph, work, kinds):
    """Master the song with song_release.py, then render 4K lyric-only media (Sello, 12 Dec 2026)."""
    spec_copy = os.path.join(work, rid + '.json'); shutil.copy(spec_path, spec_copy)
    imgs = []
    for n, x in enumerate(ph):
        dst = os.path.join(work, f'{rid}_{n}.jpg')
        subprocess.run(['curl', '-sSLf', '--retry', '3', '-o', dst, x['url']], check=True); imgs.append(dst)
    cmd = [sys.executable, os.path.join(HERE, 'song_release.py'), 'build', '--spec', spec_copy, '--format', 'video',
           '--clips', '0', '--photo', imgs[0], '--photographer', ph[0].get('photographer', ''), '--photo-kind', ph[0].get('kind', 'couple')]
    for i in imgs[1:]:
        cmd += ['--extra-photo', i]
    subprocess.run(cmd, check=True)          # mastering + QC; its 1080p design video is not used
    base = os.path.join(REPO, 'out', rid)
    out = {}
    for kind in kinds:
        dst = os.path.join(work, f'{rid}-{kind}.mp4')
        import clips
        got = clips.fetch(clips_for(json.load(open(spec_path)), rid, kind), work)
        subprocess.run([sys.executable, os.path.join(HERE, 'hiphoprnb_4k.py'), '--spec', spec_copy, '--base', base,
                        '--kind', kind, '--out', dst] + sum((['--photo', i] for i in imgs + [p for _, p in got]), []), check=True)
        out[kind] = dst
    return out


def rebuild(root, slugs):
    L = {r['release']: r for r in json.load(open(os.path.join(HERE, 'ledger.json')))['releases']}
    work = tempfile.mkdtemp()
    for slug in slugs:
        found = None
        for d in sorted(os.listdir(os.path.join(root, SERIES))):
            mpath = os.path.join(root, SERIES, d, 'manifest.json')
            if os.path.exists(mpath):
                M = json.load(open(mpath))
                it = next((i for i in M['items'] if i.get('slug') == slug and i.get('standard') == '4k'), None)
                if it:
                    found = (d, mpath, M, it)
        if not found:
            print('not staged, skipped:', slug); continue
        day, mpath, M, it = found
        r = L[it['release']]; spec_path = os.path.join(REPO, r['spec'])
        mp4 = build(spec_path, it['release'], photos(json.load(open(spec_path))), work, [it['format']])[it['format']]
        dst = os.path.join(root, SERIES, day, slug + '.mp4'); shutil.copy(mp4, dst)
        it['sha256'] = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
        it['rebuilt'] = dt.datetime.now(SAST).strftime('%Y-%m-%d %H:%M') + ' full-frame photos'
        json.dump(M, open(mpath, 'w'), indent=1, ensure_ascii=False)
        lpath = os.path.join(root, SERIES, day, 'receipt-ledger.json')
        R = json.load(open(lpath))
        for x in R['items']:
            if x.get('manifest_slug') == slug:
                x['media_sha256'] = it['sha256']
        json.dump(R, open(lpath, 'w'), indent=1, ensure_ascii=False)
        print('rebuilt', slug, 'in', day)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('media')
    ap.add_argument('--rebuild', help='comma-separated staged slugs to re-render in place')
    ap.add_argument('--only'); ap.add_argument('--prebuilt'); ap.add_argument('--max', type=int, default=3)
    ap.add_argument('--slot', help='first slot "YYYY-MM-DD HH:MM" SAST (default: now; overdue items post now, an hour apart)')
    a = ap.parse_args()
    if a.rebuild:
        rebuild(a.media, [x.strip() for x in a.rebuild.split(',') if x.strip()]); return
    L = json.load(open(os.path.join(HERE, 'ledger.json')))
    done = staged(a.media)
    todo = [r for r in L['releases'] if r.get('style') in STYLES and int(r['release'][3:]) >= FIRST
            and owed(r['release'], done) and not r.get('replaced_by')]
    if a.only:
        want = set(a.only.split(',')); todo = [r for r in todo if r['release'] in want]
    todo = todo[:a.max]
    if not todo:
        print('nothing new to stage'); return
    now = dt.datetime.now(SAST)
    day = now.strftime('%Y-%m-%d'); ddir = os.path.join(a.media, SERIES, day); os.makedirs(ddir, exist_ok=True)
    mpath, lpath = os.path.join(ddir, 'manifest.json'), os.path.join(ddir, 'receipt-ledger.json')
    M = json.load(open(mpath)) if os.path.exists(mpath) else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
    R = json.load(open(lpath)) if os.path.exists(lpath) else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
    slot = dt.datetime.strptime(a.slot, '%Y-%m-%d %H:%M').replace(tzinfo=SAST) if a.slot else now
    work = tempfile.mkdtemp()
    # Sello's standard: per day at most 1 video and 2 Shorts on the channel
    left = {'video': 1, 'short': 2}
    for it in M['items']:
        if it.get('format') in left and it.get('standard') == '4k':
            left[it['format']] -= 1
    n = 0
    for r in todo:
        rid = r['release']; want = owed(rid, done)
        kinds = [k for k in want if left[k] > 0]
        for k in want:
            if k not in kinds:
                print(f'{rid} {k} waits for another day: daily cap reached (1 video + 2 Shorts)')
        if not kinds:
            continue
        spec_path = os.path.join(REPO, r['spec']); spec = json.load(open(spec_path))
        ph = photos(spec)
        media = build(spec_path, rid, ph, work, kinds)
        for kind, mp4 in media.items():
            title, desc, tags = texts(spec, rid, a.media, ph + clips_for(spec, rid, kind))
            slug = f'ahr-{rid}' + ('-short' if kind == 'short' else '')
            dst = os.path.join(ddir, slug + '.mp4'); shutil.copy(mp4, dst)
            sha = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
            ktitle = (title[:91].rstrip() + ' #shorts') if kind == 'short' else title
            s = (slot + dt.timedelta(hours=n)).strftime('%Y-%m-%d %H:%M'); n += 1
            M['items'].append({'handle': HANDLE, 'release': rid, 'slot_sast': s, 'format': kind, 'slug': slug,
                               'title': ktitle, 'description': desc, 'tags': tags, 'category_id': '10',
                               'default_language': 'en', 'audio_language': 'en', 'made_for_kids': False,
                               'paid_promotion': False, 'altered_or_synthetic_content': False,
                               'media_url': RAW + f'{SERIES}/{day}/{slug}.mp4', 'sha256': sha, 'status': 'ready', 'standard': '4k'})
            R['items'].append({'channel': HANDLE, 'time': s[11:], 'format': kind, 'status': 'staged', 'title': ktitle,
                               'manifest_slug': slug, 'media_sha256': sha})
            left[kind] -= 1
            json.dump(M, open(mpath, 'w'), indent=1, ensure_ascii=False); json.dump(R, open(lpath, 'w'), indent=1, ensure_ascii=False)
            print('staged', rid, kind, '->', ktitle)

if __name__ == '__main__':
    main()
