"""Build one day of Acne Medicine Johannesburg posts from a plan and stage them for the Cloudflare uploader.

    python3 acnemedicine/day.py build acnemedicine/days/<YYYY-MM-DD>/plan.json      # renders into out/<date>/
    python3 acnemedicine/day.py stage acnemedicine/days/<YYYY-MM-DD>/plan.json      # pushes to the media branch
    python3 acnemedicine/day.py fetch                                                # downloads the photo pool

Plan: {"date": "2026-11-07", "items": [ {
    "id": "amj-20261107-s1", "slot": "10:00", "format": "short" | "video",
    "product": "breakout clearing booster", "source": "<dermalogica.co.za product URL>",
    "title": "…", "hook": "…", "facts": ["…"], "tags": ["…"],
    "thumb": {"photo": "<pexels id>", "title": "…", "kicker": "…"},
    "scenes": [ {"photo": "<pexels id>", "caption": "…", "say": "…"} ] } ]}
Photos come from acnemedicine/photos/pool.json (free Pexels photos, plus Unsplash/Pixabay entries with "src", "page"
and "img"; each credited to its own site in the description only).
Staged on the media branch under acnemedicine/<date>/: <id>.mp4, <id>.jpg, <id>.json, manifest.json.

VIDEO_STANDARD.md (binding since 11 Dec 2026): 4K only, narrator only, no on-screen narration text and NO caption
(.srt) files, official logo. `build` runs the blocking quality gate (ffprobe + frames at 10/50/90% and the first and
last second, written to out/<date>/gate/ for viewing at phone and desktop size); `stage` refuses any item whose gate
did not pass, and any item a person has not marked viewed with `day.py viewed <plan> <id>...`.
"""
import datetime as dt, hashlib, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOP = 'https://acnemedicine.co.za/'
SAST = dt.timezone(dt.timedelta(hours=2))


def pool():
    return {p['id']: p for p in json.load(open(f'{HERE}/photos/pool.json'))}


def photo_path(pid):
    return f"{HERE}/photos/pexels/{pid}.{'mp4' if pid.startswith('clip-') else 'jpg'}"   # clip-<id>: a free video clip


def metadata(plan, it, P, timing=None):
    """Title, description and tags for one post. Search-first: the product name and what it does lead the
    description's first line, the first three hashtags are the ones YouTube shows above the title, and full videos get
    chapters from the real scene timings. No caption file (VIDEO_STANDARD.md)."""
    import discover as D
    ids = [s['photo'] for s in it['scenes']] + [it['thumb']['photo']]
    SITES = {'pexels': 'Pexels', 'unsplash': 'Unsplash', 'pixabay': 'Pixabay'}
    credits = {}
    for i in ids:
        site = SITES[P[i].get('src', 'pexels')]
        credits.setdefault(site, [])
        if P[i]['by'] not in credits[site]:
            credits[site].append(P[i]['by'])
    moving = {SITES[P[i].get('src', 'pexels')] for i in ids if P[i].get('clip')}
    credit_lines = [f"{'Photos and videos' if site in moving else 'Photos'} from {site} (free license): " + ', '.join(n) for site, n in credits.items()]
    product = it['product']
    lead = it.get('lead') or f"Dermalogica {product}: {it['hook'][0].lower() + it['hook'][1:]}"
    chap = D.chapters([s['caption'] for s in it['scenes']], timing) if (timing and it['format'] == 'video') else ''
    desc = '\n'.join(x for x in [
        lead, '',
        'We earn a commission if you buy through our link.', '',
        *[f'• {f}' for f in it['facts']], '',
        *(['Chapters:', chap, ''] if chap else []),
        f'Shop: {SHOP}', '',
        'General product information, not medical advice. Acne Medicine Johannesburg, South Africa.', '',
        *credit_lines, '',
        D.hashtags(product) + ' ' + ' '.join('#' + D.camel(t) for t in it['tags'][:3] if t not in ('dermalogica', 'skincare')),
    ] if x is not None)
    h, m = map(int, it['slot'].split(':'))
    local = dt.datetime.fromisoformat(plan['date']).replace(hour=h, minute=m, tzinfo=SAST)
    title = it['title']
    assert len(title) <= 100 and '<' not in title and '>' not in title, title
    assert len(desc.encode()) <= 5000
    tg = D.tags(product, [t for t in it['tags'] if t != 'johannesburg'])
    return {'id': it['id'], 'title': title, 'description': desc, 'tags': tg,
            'publish_at': local.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'publish_at_sast': local.strftime('%Y-%m-%d %H:%M'), 'short': it['format'] == 'short',
            'privacy': 'public', 'paid_promotion': True, 'contains_synthetic_media': False,
            'made_for_kids': False, 'category_id': '26', 'language': 'en', 'audio_language': 'en',
            'product': product, 'product_source': it['source'], 'video': f"{it['id']}.mp4",
            'thumbnail': f"{it['id']}.jpg", 'captions': None,
            'standard': 'VIDEO_STANDARD 2026-12-11 (4K, narrator only, no captions)'}


SIZES = {'short': (2160, 3840), 'video': (3840, 2160)}
LIMITS = {'short': 179.0, 'video': 300.0}
MAX_BYTES = 90 * 1024 * 1024   # acne-manifest-sync skips anything larger, so the post would never go out


def gate(it, mp4, out):
    """Blocking quality gate, part 1 (automatic): ffprobe size/length/audio/codec, then frames for the visual check
    (part 2: a person or the run looks at them at phone and desktop size and records it with `day.py viewed`)."""
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                    'stream=codec_type,codec_name,profile,pix_fmt,width,height,sample_rate:format=duration',
                                    '-of', 'json', mp4], capture_output=True, text=True).stdout)
    v = [x for x in pr['streams'] if x['codec_type'] == 'video'][0]
    a = [x for x in pr['streams'] if x['codec_type'] == 'audio']
    dur = float(pr['format']['duration'])
    errs = []
    if (v['width'], v['height']) != SIZES[it['format']]:
        errs.append(f"size {v['width']}x{v['height']}")
    if dur > LIMITS[it['format']]:
        errs.append(f'length {dur:.1f}s')
    if os.path.getsize(mp4) > MAX_BYTES:
        errs.append(f'file {os.path.getsize(mp4) / 1048576:.0f} MB, over the publisher\'s 90 MB limit')
    if not a or a[0].get('sample_rate') != '48000':
        errs.append('audio missing or not 48 kHz')
    if v.get('codec_name') != 'h264' or v.get('pix_fmt') != 'yuv420p':
        errs.append('not H.264 yuv420p')
    gd = f"{out}/gate/{it['id']}"; os.makedirs(gd, exist_ok=True)
    for name, t in (('first', 0.5), ('p10', dur * 0.1), ('p50', dur * 0.5), ('p90', dur * 0.9), ('last', dur - 0.5)):
        for label, scale in (('phone', '360:-2' if it['format'] == 'short' else '640:-2'), ('desktop', '1920:-2')):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1',
                            '-vf', f'scale={scale}', f'{gd}/{name}_{label}.jpg'], check=True)
    res = {'id': it['id'], 'duration': round(dur, 2), 'size': [v['width'], v['height']], 'errors': errs,
           'probe_pass': not errs, 'viewed': False, 'video_sha256': sha(mp4)}
    json.dump(res, open(f"{out}/{it['id']}.gate.json", 'w'), indent=1)
    return res


def viewed(plan_path, *ids):
    """Record that the gate frames of these items were looked at and passed the visual check."""
    plan = json.load(open(plan_path)); out = f"{ROOT}/out/{plan['date']}"
    for i in ids:
        g = json.load(open(f'{out}/{i}.gate.json')); g['viewed'] = True
        json.dump(g, open(f'{out}/{i}.gate.json', 'w'), indent=1); print(i, 'viewed')


def build(plan_path):
    plan = json.load(open(plan_path)); P = pool()
    out = f"{ROOT}/out/{plan['date']}"; os.makedirs(out, exist_ok=True)
    for it in plan['items']:
        for s in it['scenes'] + [it['thumb']]:
            assert s['photo'] in P, f"photo {s['photo']} not in pool"
        assert not P[it['thumb']['photo']].get('clip') and not P[it['scenes'][0]['photo']].get('clip'), 'the first scene and the thumbnail are photos'
        spec = {'id': it['id'], 'format': it['format'], 'voice': 'af_heart', 'product': it['product'],
                'thumbnail': {'image': photo_path(it['thumb']['photo']), 'title': it['thumb']['title'],
                              'kicker': it['thumb'].get('kicker', '')},
                'scenes': [{'image': photo_path(s['photo']), 'say': s['say'],
                            'fit': s.get('fit', 'auto'), 'cx': P[s['photo']].get('cx', 0.5)} for s in it['scenes']]}
        sp = f"{out}/{it['id']}.spec.json"; json.dump(spec, open(sp, 'w'), indent=1)
        mp4, jpg = f"{out}/{it['id']}.mp4", f"{out}/{it['id']}.jpg"
        if not os.path.exists(mp4):
            subprocess.run([sys.executable, f'{HERE}/build_video.py', sp, mp4, jpg], check=True)
        import discover as D
        timing = D.read_timing(f"{out}/{it['id']}.timing.json")
        if timing:   # chapters start after the opening logo card
            off = json.load(open(f"{out}/{it['id']}.timing.json")).get('offset', 0)
            timing = [(0 if n == 0 else t[0] + off, t[1] + off, *t[2:]) for n, t in enumerate(timing)]
        json.dump(metadata(plan, it, P, timing), open(f"{out}/{it['id']}.json", 'w'), indent=1, ensure_ascii=False)
        g = gate(it, mp4, out)
        print(f"{it['id']}: {g['duration']:.1f}s {g['size']} probe {'PASS' if g['probe_pass'] else 'FAIL ' + str(g['errors'])}"
              f"; view frames in out/{plan['date']}/gate/{it['id']}/")


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fetch(_=None):
    """Download every pool photo that isn't here yet (photos are not kept in git)."""
    os.makedirs(f'{HERE}/photos/pexels', exist_ok=True); missing = []
    for pid in pool():
        f = photo_path(pid)
        if not os.path.exists(f):
            p = pool()[pid]
            url = p.get('img') or f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1600'
            if subprocess.run(['curl', '-sS', '-f', '-m', '240' if p.get('clip') else '60', '-o', f, url]).returncode:
                if os.path.exists(f): os.remove(f)
                missing.append(pid)  # e.g. an expired pixabay.com/get link: that photo just isn't usable this run
    print('photos ready:', len(pool()) - len(missing), 'missing:', ' '.join(missing) or 'none')


def stage(plan_path):
    plan = json.load(open(plan_path)); d = plan['date']; out = f"{ROOT}/out/{d}"
    tmp = '/tmp/acne-mediahost'; shutil.rmtree(tmp, ignore_errors=True)
    subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', 'media', 'https://github.com/ramatladi/videosyndication', tmp], check=True)
    dest = f'{tmp}/acnemedicine/{d}'; os.makedirs(dest, exist_ok=True)
    man = {'date': d, 'channel_id': open(f'{HERE}/CHANNEL_ID').read().strip(), 'items': []}
    for it in plan['items']:
        g = json.load(open(f"{out}/{it['id']}.gate.json"))
        if not (g['probe_pass'] and g['viewed'] and g['video_sha256'] == sha(f"{out}/{it['id']}.mp4")):
            sys.exit(f"{it['id']}: quality gate not passed (probe {g['probe_pass']}, viewed {g['viewed']}); not staging anything")
    for it in plan['items']:
        meta = json.load(open(f"{out}/{it['id']}.json"))
        for f in (meta['video'], meta['thumbnail'], f"{it['id']}.json", *([meta['captions']] if meta.get('captions') else [])):
            shutil.copy(f'{out}/{f}', f'{dest}/{f}')
        man['items'].append({'id': it['id'], 'format': it['format'], 'publish_at': meta['publish_at'],
                             'publish_at_sast': meta['publish_at_sast'], 'title': meta['title'],
                             'video': f"acnemedicine/{d}/{meta['video']}", 'video_sha256': sha(f"{out}/{meta['video']}"),
                             'thumbnail': f"acnemedicine/{d}/{meta['thumbnail']}", 'thumbnail_sha256': sha(f"{out}/{meta['thumbnail']}"),
                             'metadata': f"acnemedicine/{d}/{it['id']}.json",
                             **({'captions': f"acnemedicine/{d}/{meta['captions']}"} if meta.get('captions') else {})})
    json.dump(man, open(f'{dest}/manifest.json', 'w'), indent=1, ensure_ascii=False)
    g = lambda *a: subprocess.run(['git', '-C', tmp, *a], check=True)
    g('add', f'acnemedicine/{d}')
    g('-c', 'user.name=ramatladi', '-c', 'user.email=rsmphela@gmail.com', 'commit', '-q', '-m',
      f'Acne Medicine Johannesburg: stage {d} ({len(plan["items"])} posts)\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>')
    for i in range(3):
        if subprocess.run(['git', '-C', tmp, 'push', '-q', 'origin', 'HEAD:media']).returncode == 0:
            break
        g('pull', '-q', '--rebase', 'origin', 'media')
    else:
        sys.exit('push to media failed')
    print(json.dumps(man, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    {'build': build, 'stage': stage, 'fetch': fetch, 'viewed': viewed}[sys.argv[1]](*sys.argv[2:])
