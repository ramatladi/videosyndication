"""Mirage release from a hand-written song spec (replaces make_release.py plan/build since 26 Oct 2026).

    python3 mirage/song_release.py next                      -> next release id (mtrNNN), the style + artist this slot should use,
                                                                plus `pending`: generated songs not yet scheduled (resume those first)
    python3 mirage/song_release.py check  --spec mirage/songs/mtrNNN.json
    python3 mirage/song_release.py build  --spec mirage/songs/mtrNNN.json --format video|short --photo out/mtrNNN.jpg \
            --photographer "Name" --photo-page URL [--photo-kind bikini|fashion|couple|nature] [--extra-photo out/mtrNNN_2.jpg ...]
    python3 mirage/song_release.py record --spec mirage/songs/mtrNNN.json --date YYYY-MM-DD --slot YYYY-MM-DDTHH:MM \
            --format video|short --uuid UUID --media URL [--photo-kind ...] [--replaces mtrXXX]

build = lint + uniqueness (song.py) -> render on real recordings -> export (codec-safe peaks) -> blocking QC ->
video with the act's name on the brand pill -> machine ears (informational).
"""
import argparse, re, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
V2 = os.path.join(REPO, 'djvelvetgrey', 'v2'); OUT = os.path.join(REPO, 'out'); LEDGER = os.path.join(HERE, 'ledger.json')
sys.path.insert(0, os.path.join(HERE, 'loopkit')); sys.path.insert(0, HERE)
ROSTER = json.load(open(os.path.join(HERE, 'artists.json')))['roster']   # style -> [acts]; 1000 fictional acts (Sello, 1 Nov 2026)


def pick_act(style, releases):
    """Rotate the style's roster: the act (not retired) with the fewest releases; roster order breaks ties."""
    used = {}
    for r in releases: used[r.get('artist')] = used.get(r.get('artist'), 0) + 1
    acts = [a for a in ROSTER[style] if not a.get('retired')]
    return min(acts, key=lambda a: (used.get(a['name'], 0), ROSTER[style].index(a)))
# 27-slot style rotation (deep/melodic most often: they are most of Sello's library), no style twice in a row.
# amapiano, rnb and hiphop added 10 Dec 2026 (Sello), once each per cycle.
CYCLE = ['deep', 'melodic', 'progressive', 'afro', 'rnb', 'house', 'tropical', 'deep', 'nudisco', 'melodic', 'soulful', 'progressive',
         'amapiano', 'indiedance', 'deep', 'french', 'melodic', 'trance', 'afro', 'hiphop', 'disco', 'deep', 'futurebass', 'melodic', 'tech',
         'house', 'vocal']
# Sello, 10 Dec 2026 (second change that day): ONE song a day from 11 Dec 2026, genres in the order house -> R&B/pop ->
# amapiano -> hip hop, alternating Short (19:55) and video (23:55); see day_plan().
DAILY_START = '2026-12-11'
DAILY_GENRES = ['house', 'rnb', 'amapiano', 'hiphop']
# "any house" rotates through the house family (amapiano has its own day now)
HOUSE_CYCLE = ['deep', 'melodic', 'progressive', 'afro', 'house', 'tropical', 'deep', 'nudisco', 'melodic', 'soulful', 'progressive',
               'indiedance', 'deep', 'french', 'melodic', 'trance', 'afro', 'disco', 'deep', 'futurebass', 'melodic', 'tech',
               'house', 'vocal']
HOUSE_STYLES = set(HOUSE_CYCLE)


def slot_genre(slot):
    """'house' | 'rnb' | 'amapiano' | 'hiphop' for today's planned upload slot, else None."""
    p = day_plan(slot) if slot else None
    return p['genre'] if p and slot[11:16] == p['time'] else None


KEYNAME = {'C': 'C', 'C#': 'C#', 'Db': 'Db', 'D': 'D', 'D#': 'D#', 'Eb': 'Eb', 'E': 'E', 'F': 'F', 'F#': 'F#', 'Gb': 'Gb', 'G': 'G',
           'G#': 'G#', 'Ab': 'Ab', 'A': 'A', 'A#': 'A#', 'Bb': 'Bb', 'B': 'B'}


def ledger(): return json.load(open(LEDGER))


def key_text(k): return (k[:-1] + ' minor') if k.endswith('m') else (k + ' major')


def day_plan(date_s):
    """One song a day from 11 Dec 2026 (Sello, 10 Dec 2026): genres rotate house -> rnb (R&B/pop) -> amapiano -> hiphop, and the
    format alternates Short (19:55) / video (23:55). The format pattern flips every 4 days so each genre gets both formats
    (S V S V | V S V S | ...). Returns {'genre', 'format', 'time'} or None before the start date."""
    import datetime as dt
    d = (dt.date.fromisoformat(date_s[:10]) - dt.date.fromisoformat(DAILY_START)).days
    if d < 0: return None
    fmt = ['short', 'video'][(d + d // 4) % 2]
    return {'genre': DAILY_GENRES[d % 4], 'format': fmt, 'time': '19:55' if fmt == 'short' else '23:55'}


def slot_source(slot):
    """'mureka' if the slot (YYYY-MM-DDTHH:MM, SAST) is today's planned upload, else 'none'."""
    if not slot: return None
    cfg = json.load(open(os.path.join(HERE, 'mureka_slots.json')))
    p = day_plan(slot)
    if p and slot[11:16] == p['time']:
        return {'source': 'mureka', 'model': cfg['model'], 'credits': cfg['credits_per_song'], 'vocals': cfg['vocals'], 'format': p['format']}
    return {'source': 'none', 'why': 'no upload in this slot (one song a day: ' + (f"{p['format']} at {p['time']} today" if p else 'plan starts 2026-12-11') + ')'}


def pending_specs(L=None):
    """Specs saved with "status": "pending" (song generated, not yet scheduled) that have no ledger row, oldest first.
    A run that is cut off (paused session, missed slot) leaves its song here; the next run resumes it instead of paying for
    a new one (Sello, 10 Nov 2026)."""
    L = L if L is not None else ledger()['releases']
    done = {r['release'] for r in L}; out = []
    d = os.path.join(HERE, 'songs')
    for f in sorted(os.listdir(d)):
        if not f.endswith('.json'): continue
        try: s = json.load(open(os.path.join(d, f)))
        except Exception: continue
        if s.get('status') == 'pending' and s.get('id') not in done:
            out.append({'spec': f'mirage/songs/{f}', 'id': s['id'], 'title': s.get('title'), 'artist': s.get('artist'),
                        'style': s.get('style'), 'built': bool(s.get('bpm') and s.get('key')), 'photo': s.get('photo')})
    return out


def drop(spec_path, reason):
    """Retire a generated song that failed QC on both takes, so `next` stops offering it and the run makes an entirely new
    song instead (Sello, 14 Nov 2026). The spec is kept (with its id) as a record; it is never released."""
    import datetime as dt
    s = json.load(open(spec_path))
    if s.get('id') in {r['release'] for r in ledger()['releases']}: sys.exit('refused: this song is already released')
    s['status'] = 'dropped'; s['dropped'] = {'on': dt.date.today().isoformat(), 'reason': reason or 'failed QC on both takes'}
    json.dump(s, open(spec_path, 'w'), indent=1, ensure_ascii=False); open(spec_path, 'a').write('\n')
    print(json.dumps({'dropped': s['id'], 'title': s.get('title'), 'reason': s['dropped']['reason']}))


def nxt(slot=None):
    L = ledger()['releases']
    pend = pending_specs(L)
    used = [int(f[3:6]) for f in os.listdir(os.path.join(HERE, 'songs')) if re.fullmatch(r'mtr\d{3}\.json', f)]
    n = max([int(r['release'][3:]) for r in L] + [int(p['id'][3:]) for p in pend] + used) + 1   # dropped specs keep their id
    hand = [r for r in L if r.get('written_by_hand') or r.get('generated')]   # rotation counts hand-written and Creative Claw releases
    group = slot_genre(slot)
    if group in ('rnb', 'hiphop', 'amapiano'):
        style = group
    elif group == 'house':                     # the day's house song rotates through the house family + amapiano
        hh = [r for r in hand if r['style'] in HOUSE_STYLES]
        style = HOUSE_CYCLE[len(hh) % len(HOUSE_CYCLE)]
        if hh and hh[-1]['style'] == style: style = HOUSE_CYCLE[(len(hh) + 1) % len(HOUSE_CYCLE)]
    else:
        style = CYCLE[len(hand) % len(CYCLE)]
        if hand and hand[-1]['style'] == style: style = CYCLE[(len(hand) + 1) % len(CYCLE)]
    if group:                                  # resume only a pending song that belongs to this slot's genre
        pend = [p for p in pend if (p.get('style') in HOUSE_STYLES if group == 'house' else p.get('style') == group)]
    act = pick_act(style, L)
    themed = [x for x in L if x.get('theme')]
    theme = THEMES[len(themed) % len(THEMES)]
    print(json.dumps({'release': f'mtr{n:03d}', 'style': style, 'theme': theme, 'artist': act['name'], 'artist_line': act['line'],
                      'artist_kind': act['kind'], 'artist_gender': act['gender'], 'artist_heritage': act['heritage'],
                      'slot': slot, 'genre_group': group, 'make': slot_source(slot),
                      'pending': pend,   # non-empty: RESUME pending[0] (no new generation); release/style/artist above are for a new song only
                      'rule': 'A song gets at most 2 takes. If take 2 also fails QC, run `drop --spec <file> --reason ...` and make an ENTIRELY NEW song (new title, lyrics and prompt) for the same slot (Sello, 14 Nov 2026).',
                      'recent': [(r['release'], r['style'], r.get('key'), r.get('bpm'), r['title']) for r in hand[-8:]],
                      'recent_same_style': [(r['release'], r.get('key'), r.get('bpm'), r['title']) for r in hand if r['style'] == style][-6:]}, indent=1))


GEN_FIELDS = ['id', 'title', 'artist', 'style', 'source']
# Every song is about one moment in a romantic relationship and is written to be a hit (Sello, 29 Nov 2026). `next`
# rotates through these so the catalogue covers the whole story of a relationship; each spec records it in "theme".
THEMES = ['first spark (meeting someone, instant attraction)', 'crush (falling for someone, not saying it yet)',
          'first date and new romance', 'falling in love', 'deep romance and devotion', 'missing you (long distance, apart)',
          'jealousy and doubt', 'the argument (fighting, saying things you regret)', 'break-up (walking away)',
          'heartbreak (the pain after)', 'making up (forgiveness, second chance)', 'moving on and loving again',
          'commitment (moving in, the proposal, forever)', 'making it together (chasing success side by side)',
          'the one that got away', 'rekindled love (an old flame comes back)']
FIRST_THEMED = 57   # specs from mtr057 on must carry a theme (earlier songs predate the rule)
FIRST_KARAOKE = 58  # sung Shorts from mtr058 on carry on-screen karaoke lyrics


def lint(spec):
    if spec.get('source'):                      # a Creative Claw track (Sello approved Creative Claw, 1 Nov 2026)
        err, warn = [f'missing {k}' for k in GEN_FIELDS if not spec.get(k)], []
        src = spec.get('source') or {}
        for k in ('generator', 'model', 'job_id', 'audio_url', 'prompt'):
            if not src.get(k): err.append(f'source.{k} missing')
        if not str(src.get('audio_url', '')).startswith('https://cdn.creativeclaw.co/'): err.append('source.audio_url must be the completed Creative Claw CDN URL')
        if spec.get('vocals') and not src.get('lyrics'): err.append('a vocal song needs the lyrics it was sung from in source.lyrics')
        if int(spec['id'][3:]) >= FIRST_THEMED and spec.get('theme') not in THEMES:
            err.append('"theme" missing or not one of THEMES: set it to the theme `next` printed and write the lyrics, title and prompt about it (GUIDE "Love songs only")')
        if re.search(r'\bA\.?I\.?\b|artificial intelligence', spec['title'] + ' ' + str(src.get('lyrics', '')), re.I): err.append('title/lyrics mention AI')
    else:
        import song as G
        err, warn = G.check(spec); err += G.unique(spec)
    names = {a['name'] for a in ROSTER[spec['style']] if not a.get('retired')}
    if spec['artist'] not in names: err.append(f"artist {spec['artist']!r} is not an active act in the {spec['style']} roster (mirage/artists.json)")
    if any(r['title'].lower() == spec['title'].lower() for r in ledger()['releases'] if r['release'] != spec['id']): err.append('title already in the ledger')
    return err, warn


def build(a):
    spec = json.load(open(a.spec)); rid = spec['id']; os.makedirs(OUT, exist_ok=True); base = os.path.join(OUT, rid)
    err, warn = lint(spec)
    for w in warn: print('warning:', w)
    if err: print('REFUSED:', *err, sep='\n - '); sys.exit(2)
    if spec.get('source'):
        src = base + '.gen.mp3'
        subprocess.run(['curl', '-sSLf', '--retry', '5', '-o', src, spec['source']['audio_url']], check=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'gen_master.py'), src, base + '.master.wav', base + '.meta.json', '--style', spec['style']],
                           capture_output=True, text=True)
        if r.returncode: raise SystemExit((r.stdout + r.stderr).strip()[-400:])
        meta = json.load(open(base + '.meta.json'))
        spec['bpm'], spec['key'] = meta['bpm'], meta['key_measured']        # the description states what the audio measures
        json.dump(spec, open(a.spec, 'w'), indent=1, ensure_ascii=False)
    else:
        import song as G
        meta = G.render(spec, base + '.master.wav')
        meta['sections'] = [{'name': s['section'], 'bars': s['bars']} for s in meta['sections']]
        bar = 240 / spec['bpm']; meta['outro_start_s'] = None; t = 0
        for s in meta['sections']:
            if s['name'] == 'outro': meta['outro_start_s'] = t * bar
            t += s['bars']
        json.dump(meta, open(base + '.meta.json', 'w'), indent=1, default=str)
    def export(src):
        subprocess.run([sys.executable, os.path.join(V2, 'export.py'), src, OUT, rid, '--title', spec['title'], '--artist', spec['artist']], check=True, capture_output=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=64x64:r=1', '-i', base + '.m4a', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-c:a', 'copy', '-shortest', base + '.qc.mp4'], check=True)
        return subprocess.run([sys.executable, os.path.join(V2, 'qc.py'), '--wav', base + '.delivery.wav', '--mp3', base + '.mp3', '--mp4', base + '.qc.mp4',
                               '--meta', base + '.meta.json', '--out', base + '.qc.json'], capture_output=True).returncode
    rc = export(base + '.master.wav')
    q = json.load(open(base + '.qc.json'))
    if rc != 0: raise SystemExit(f"QC failed: {[f['check'] for f in q.get('failures', [])]}")
    vs = 'video_short.py' if a.format == 'short' else 'video.py'
    # free video clips between the photos (Sello, 31 Dec 2026): chosen here, recorded in the spec so describe.py credits them
    extra = [x for x in (spec.get('photo') or {}).get('extra', []) if x.get('kind') != 'clip']
    clip_files = []
    if a.clips:
        import clips as CL
        shown = [x.get('page') for r in ledger()['releases'] for x in r.get('extra_photos') or [] if x.get('kind') == 'clip']
        got = CL.fetch(CL.pick(rid, a.format, spec.get('theme'), shown, a.clips), OUT)
        clip_files = [p for _, p in got]
        spec.setdefault('photo', {})['extra'] = extra + [c for c, _ in got]
        json.dump(spec, open(a.spec, 'w'), indent=1, ensure_ascii=False)
    # unique design per release (Sello, 10 Dec 2026): keep the spec's design if it matches the format, else choose a new one
    import design as DZ
    if not (spec.get('design') and spec['design'].get('format') == a.format):
        spec['design'] = DZ.choose(rid, a.format); json.dump(spec, open(a.spec, 'w'), indent=1, ensure_ascii=False)
    lyr = []
    if a.format == 'short' and spec.get('vocals'):
        if not spec.get('lyric_timing'):
            if int(rid[3:]) >= FIRST_KARAOKE: raise SystemExit('REFUSED: a sung Short needs on-screen lyrics: transcribe source.audio_url with Creative Claw, '
                                                               'then run lyrics_align.py (GUIDE "Lyrics on screen")')
        else:
            c = float(meta.get('cut_start_s') or 0); L = float(meta.get('length_s') or 1e9)
            tl = [{'s': x['s'] - c, 'e': x['e'] - c, 'words': [[t, s0 - c, e0 - c] for t, s0, e0 in x['words']]}
                  for x in spec['lyric_timing'] if x['e'] - c > 0 and x['s'] - c < L - 1]
            json.dump(tl, open(base + '.lyrics.json', 'w')); lyr = ['--lyrics', base + '.lyrics.json']
    subprocess.run([sys.executable, os.path.join(HERE, vs), '--image', a.photo, '--audio', base + '.delivery.wav', '--aac', base + '.m4a',
                    '--title', spec['title'], '--style', spec['style'], '--credit', '-', '--artist', spec['artist'], '--out', base + '.mp4']
                   + (['--vocals'] if spec.get('vocals') else [])
                   + ['--design', json.dumps(spec['design'])]
                   + lyr
                   + sum((['--extra-image', x] for x in (a.extra_photo or []) + clip_files), []), check=True)
    p = {'release': rid, 'title': spec['title'], 'artist': spec['artist'], 'style': spec['style'], 'key': spec['key'], 'bpm': spec['bpm'],
         'photographer': a.photographer, 'photo_page': a.photo_page, 'photo_kind': a.photo_kind, 'format': a.format, 'qc': q['status'],
         'lufs': q['files']['wav']['integrated_lufs'], 'reference': spec.get('reference'),
         'source': spec.get('source'), 'vocals': bool(spec.get('vocals')), 'photos': 1 + len(a.extra_photo or []), 'clips': len(clip_files),
         'extra_photos': (spec.get('photo') or {}).get('extra', [])}
    try:
        sys.path.insert(0, V2); import ears; ears.ensure_deps()
        r = subprocess.run([sys.executable, os.path.join(V2, 'ears.py'), base + '.mp3'], capture_output=True, text=True, timeout=600)
        p['ears'] = json.loads([l for l in r.stdout.splitlines() if l.startswith('{')][-1])
    except Exception as e:
        p['ears'] = {'error': str(e)[:200]}
    json.dump(p, open(base + '.plan.json', 'w'), indent=1)
    print(json.dumps({'release': rid, 'title': spec['title'], 'artist': spec['artist'], 'qc': q['status'], 'lufs': p['lufs'], 'mp4': base + '.mp4',
                      'key_text': key_text(spec['key']), 'bpm': spec['bpm'], 'vocals': bool(spec.get('vocals')),
                      'house': p['ears'].get('house')}))


def record(a):
    spec = json.load(open(a.spec)); rid = spec['id']; p = json.load(open(os.path.join(OUT, rid + '.plan.json'))); L = ledger()
    if any(x['release'] == rid for x in L['releases']): raise SystemExit('already recorded')
    L['releases'].append({'release': rid, 'date': a.date, 'slot': a.slot, 'format': a.format, 'title': spec['title'], 'artist': spec['artist'],
                          'style': spec['style'], 'key': key_text(spec['key']), 'bpm': spec['bpm'], 'written_by_hand': not spec.get('source'),
                          'generated': ({k: spec['source'][k] for k in ('generator', 'model', 'job_id', 'audio_url')} if spec.get('source') else None),
                          'vocals': bool(spec.get('vocals')),
                          'spec': f'mirage/songs/{rid}.json', 'photographer': p['photographer'], 'photo_page': p['photo_page'],
                          'photo_kind': a.photo_kind or p.get('photo_kind') or 'bikini', 'metricool_uuid': a.uuid, 'media_url': a.media,
                          'reference': spec.get('reference'), 'ears': p.get('ears'), 'theme': spec.get('theme'),
                          'photos': p.get('photos', 1), 'extra_photos': p.get('extra_photos', []), 'design': spec.get('design')})
    if a.replaces:
        for r in L['releases']:
            if r['release'] == a.replaces: r['replaced_by'] = rid; r['status'] = 'replaced before publishing (old engine)'
    json.dump(L, open(LEDGER, 'w'), indent=1)
    if spec.pop('status', None) is not None:   # a resumed pending spec is now released
        json.dump(spec, open(a.spec, 'w'), indent=1, ensure_ascii=False)
    print('recorded', rid)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['next', 'check', 'build', 'record', 'drop'])
    for k in ('spec', 'reason', 'photo', 'photographer', 'photo-page', 'date', 'slot', 'uuid', 'media', 'replaces'): ap.add_argument('--' + k)
    ap.add_argument('--format', choices=['video', 'short'], default='video')
    ap.add_argument('--photo-kind', choices=['bikini', 'fashion', 'couple', 'nature'], default=None)
    ap.add_argument('--extra-photo', action='append', help='build: a further photo for the rotating background (repeat; GUIDE "Photo rotation")')
    ap.add_argument('--clips', type=int, default=3, help='build: free video clips to mix in (mirage/clips.json); 0 for none')
    a = ap.parse_args()
    if a.cmd == 'next': nxt(a.slot)
    elif a.cmd == 'check':
        e, w = lint(json.load(open(a.spec))); [print('warning:', x) for x in w]
        if e: print('REFUSED:', *e, sep='\n - '); sys.exit(2)
        print('check ok')
    elif a.cmd == 'drop': drop(a.spec, a.reason)
    elif a.cmd == 'build': a.photo_kind = a.photo_kind or 'bikini'; build(a)
    else: record(a)
