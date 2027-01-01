"""Offline test for yt_publish.py: fake Google API + fake media branch (local bare repo). Run:
    python3 skincare-daily/test_yt_publish.py
"""
import datetime as dt, hashlib, http.server, json, os, subprocess, sys, tempfile, threading

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = {'videos': {}, 'uploads': 0, 'thumbs': 0, 'captions': 0, 'existing': {}}
CH = {'ROSEBANK': 'UCrosebank000000000000000', 'MIDRAND': 'UCmidrand0000000000000000', 'VERITAS': 'UCveritas0000000000000000'}
def fixture(size):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=' + size,
                                    '-f', 'lavfi', '-i', 'sine=frequency=440', '-t', '0.12', '-c:v', 'libx264',
                                    '-preset', 'ultrafast', '-c:a', 'aac', '-movflags', 'frag_keyframe+empty_moov',
                                    '-f', 'mp4', 'pipe:1'])


MP4, WIDE = fixture('2160x3840'), fixture('3840x2160')
JPG = b'\xff\xd8' + b'j' * 100
SRT = b'1\n00:00:00,000 --> 00:00:01,000\nhi\n'


class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, code, obj, headers=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def _who(self):
        return self.headers.get('Authorization', '').split('tok-')[-1]

    def do_GET(self):
        p, _, q = self.path.partition('?')
        q = dict(x.split('=', 1) for x in q.split('&') if x)
        if p.startswith('/files/'):
            body = {'v.mp4': MP4, 'wide.mp4': WIDE, 't.jpg': JPG, 'c.srt': SRT}[p[7:]]
            self.send_response(200); self.send_header('Content-Length', str(len(body))); self.end_headers()
            self.wfile.write(body); return
        who = self._who()
        if p == '/youtube/v3/channels':
            return self._json(200, {'items': [{'id': CH[who], 'status': {'longUploadsStatus': 'eligible' if who == 'VERITAS' else 'allowed'},
                                                    'contentDetails': {'relatedPlaylists': {'uploads': 'UU' + who}}}]})
        if p == '/youtube/v3/playlistItems':
            items = [{'snippet': {'title': t, 'resourceId': {'videoId': v}}} for v, t in STATE['existing'].get(who, {}).items()]
            items += [{'snippet': {'title': x['title'], 'resourceId': {'videoId': v}}} for v, x in STATE['videos'].items() if x['who'] == who]
            return self._json(200, {'items': items})
        if p == '/youtube/v3/videos':
            out = []
            for v in q['id'].split('%2C'):
                x = STATE['videos'].get(v)
                if x:
                    out.append({'id': v, 'snippet': {'channelId': CH[x['who']], 'tags': x['tags']},
                                'status': {'uploadStatus': 'processed', **x['status']}})
            return self._json(200, {'items': out})
        self._json(404, {'error': 'x'})

    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); body = self.rfile.read(n)
        p = self.path.split('?')[0]
        if p == '/token':
            rt = dict(x.split('=') for x in body.decode().split('&'))['refresh_token']
            return self._json(200, {'access_token': 'ya29.tok-' + rt})
        if p == '/upload/youtube/v3/videos':
            meta = json.loads(body); sid = 'S%d' % len(STATE['videos'])
            STATE.setdefault('sessions', {})[sid] = (self._who(), meta)
            return self._json(200, {}, {'Location': f'http://127.0.0.1:{PORT}/session/{sid}'})
        if p == '/upload/youtube/v3/thumbnails/set':
            if self._who() == 'VERITAS':
                STATE['refused'] = STATE.get('refused', 0) + 1
                return self._json(403, {'error': {'status': 'PERMISSION_DENIED', 'errors': [{'reason': 'forbidden'}]}})
            STATE['thumbs'] += 1; return self._json(200, {})
        if p == '/upload/youtube/v3/captions':
            STATE['captions'] += 1; return self._json(200, {})
        self._json(404, {'error': 'x'})

    def do_DELETE(self):
        p, _, q = self.path.partition('?')
        vid = dict(x.split('=', 1) for x in q.split('&') if x).get('id')
        x = STATE['videos'].get(vid)
        if p != '/youtube/v3/videos' or not x or CH[x['who']] != CH.get(self._who()):
            return self._json(404, {'error': 'x'})
        STATE['videos'].pop(vid); STATE['deleted'] = STATE.get('deleted', []) + [vid]
        self.send_response(204); self.send_header('Content-Length', '0'); self.end_headers()

    def do_PUT(self):
        n = int(self.headers.get('Content-Length', 0)); self.rfile.read(n)
        sid = self.path.rsplit('/', 1)[-1]; who, meta = STATE['sessions'][sid]
        STATE['uploads'] += 1; vid = 'vid%d' % STATE['uploads']
        STATE['videos'][vid] = {'who': who, 'title': meta['snippet']['title'], 'tags': meta['snippet']['tags'],
                                'status': {k: meta['status'][k] for k in ('privacyStatus', 'publishAt') if k in meta['status']}}
        self._json(200, {'id': vid})


def sh(*a, cwd=None):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True)


def main():
    global PORT
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fake); PORT = srv.server_port
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{PORT}'
    tmp = tempfile.mkdtemp()
    remote, media = os.path.join(tmp, 'remote.git'), os.path.join(tmp, 'media')
    sh('git', 'init', '-q', '--bare', remote)
    sh('git', 'init', '-q', '-b', 'media', media)
    sh('git', 'config', 'user.email', 't@t', cwd=media); sh('git', 'config', 'user.name', 't', cwd=media)
    sh('git', 'remote', 'add', 'origin', remote, cwd=media)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=2)))
    day = now.strftime('%Y-%m-%d')
    past = (now - dt.timedelta(hours=3)).strftime('%Y-%m-%d %H:%M')
    past2 = (now - dt.timedelta(hours=2)).strftime('%Y-%m-%d %H:%M')
    future = (now + dt.timedelta(hours=5)).strftime('%Y-%m-%d %H:%M')
    sha = lambda b: hashlib.sha256(b).hexdigest()

    def item(handle, slot, slug, title, fmt='short'):
        return {'handle': handle, 'slot_sast': slot, 'format': fmt, 'slug': slug, 'title': title, 'status': 'ready',
                'description': 'desc', 'tags': ['a', 'b'], 'paid_promotion': True, 'made_for_kids': False,
                'altered_or_synthetic_content': False, 'media_url': base + ('/files/v.mp4' if fmt == 'short' else '/files/wide.mp4'),
                'sha256': sha(MP4 if fmt == 'short' else WIDE),
                'thumbnail_url': base + '/files/t.jpg', 'thumbnail_sha256': sha(JPG),
                'captions_url': base + '/files/c.srt', 'captions_sha256': sha(SRT)}
    items = [item('@SkincareJoburgRosebank', past, 'r1', 'Rosebank one #shorts'),
             item('@SkincareJoburgRosebank', past2, 'r2', 'Rosebank two #shorts'),
             item('@SkincareJoburgRosebank', future, 'r3', 'Rosebank three', 'regular'),
             item('@DermatologistJoburgMidrand', past, 'm1', 'Midrand already posted #shorts'),
             item('@DermatologyCapeTown', future, 'c1', 'Cape Town not signed in')]
    d = os.path.join(media, 'skincare-daily', day); os.makedirs(d)
    json.dump({'items': items}, open(os.path.join(d, 'manifest.json'), 'w'))
    json.dump({'items': [{'manifest_slug': i['slug'], 'status': 'staged_awaiting_youtube_receipt', 'youtube_id': None}
                         for i in items]}, open(os.path.join(d, 'receipt-ledger.json'), 'w'))
    sh('git', 'add', '.', cwd=media); sh('git', 'commit', '-q', '-m', 'seed', cwd=media)
    sh('git', 'push', '-q', 'origin', 'media', cwd=media)
    STATE['existing']['MIDRAND'] = {'oldvid': 'Midrand already posted #shorts'}

    env = dict(os.environ, YT_TEST_MODE='1', YT_TOKEN_URL=base + '/token', YT_API_BASE=base,
               YT_SK_CLIENT_ID='cid', YT_SK_CLIENT_SECRET='GOCSPX-secret',
               YT_SK_REFRESH_ROSEBANK='ROSEBANK', YT_SK_CHANNEL_ROSEBANK=CH['ROSEBANK'],
               YT_SK_REFRESH_MIDRAND='MIDRAND', YT_SK_CHANNEL_MIDRAND=CH['MIDRAND'], RUNNER_TEMP=tmp, YT_SK_CAPTIONS='1', YT_KEEP_SLOTS='{}')
    cmd = [sys.executable, os.path.join(HERE, 'yt_publish.py'), media, '--since', day]
    out = subprocess.run(cmd, env=env, capture_output=True, text=True)
    print(out.stdout, out.stderr)
    assert out.returncode == 0, 'run failed'
    L = {r['manifest_slug']: r for r in json.load(open(os.path.join(d, 'receipt-ledger.json')))['items']}
    assert STATE['uploads'] == 3, STATE['uploads']
    assert L['m1']['youtube_id'] == 'oldvid' and L['m1']['status'] == 'youtube_adopted'
    assert L['c1']['youtube_id'] is None
    v = {x['title']: x['status'] for x in STATE['videos'].values()}
    assert v['Rosebank one #shorts'] == {'privacyStatus': 'public'}, v                       # overdue: now
    assert v['Rosebank two #shorts']['privacyStatus'] == 'private' and v['Rosebank two #shorts']['publishAt']  # +1h
    exp = dt.datetime.strptime(future, '%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone(dt.timedelta(hours=2)))
    assert v['Rosebank three']['publishAt'] == exp.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    assert L['r3']['status'] == 'youtube_scheduled' and L['r1']['status'] == 'youtube_published'
    assert STATE['thumbs'] == 3 and STATE['captions'] == 0
    # Origin holds the ledger; no secret leaked into any committed file.
    sh('git', 'fetch', '-q', 'origin', cwd=media)
    blob = subprocess.run(['git', 'log', '-p', 'origin/media'], cwd=media, capture_output=True, text=True).stdout
    assert 'oldvid' in blob and 'GOCSPX' not in blob and 'ya29' not in blob
    # Second run: nothing new.
    out2 = subprocess.run(cmd, env=env, capture_output=True, text=True)
    assert out2.returncode == 0 and STATE['uploads'] == 3, out2.stdout

    # --replace: the scheduled r3 is deleted and the restaged file uploaded into the same slot in one run;
    # the deleted id is never adopted back even while the uploads list still shows it.
    old_r3 = L['r3']['youtube_id']
    STATE['existing']['ROSEBANK'] = {old_r3: 'Rosebank three'}       # stale listing after deletion
    n5 = STATE['uploads']
    out5 = subprocess.run(cmd + ['--replace', f'skincare-daily/{day}/r3'], env=env, capture_output=True, text=True)
    print(out5.stdout, out5.stderr)
    assert out5.returncode == 0 and old_r3 in STATE.get('deleted', []) and STATE['uploads'] == n5 + 1, out5.stdout
    L5 = {r['manifest_slug']: r for r in json.load(open(os.path.join(d, 'receipt-ledger.json')))['items']}
    assert L5['r3']['youtube_id'] and L5['r3']['youtube_id'] != old_r3 and L5['r3']['status'] == 'youtube_scheduled', L5['r3']
    R3 = json.load(open(os.path.join(d, 'yt', 'r3.json')))
    assert R3['replaced_ids'] == [old_r3] and R3['video_id'] == L5['r3']['youtube_id'], R3
    # A video on another channel is never deleted.
    bad = subprocess.run(cmd + ['--replace', 'skincare-daily/' + day + '/m1'], env=env, capture_output=True, text=True)
    assert bad.returncode == 0 and 'oldvid' not in STATE.get('deleted', []), bad.stdout

    n_base = STATE['uploads']
    # Two-a-day plan: skincare items in retired slots are never uploaded; Veritas items under
    # veritas/<DATE>/ are published with --dirs, on the Veritas channel.
    tomorrow = (now + dt.timedelta(days=1)).strftime('%Y-%m-%d')
    d2 = os.path.join(media, 'skincare-daily', tomorrow); os.makedirs(d2)
    its2 = [item('@SkincareJoburgRosebank', tomorrow + ' 08:00', 'r4', 'Rosebank retired slot #shorts'),
            item('@SkincareJoburgRosebank', tomorrow + ' 20:00', 'r6', 'Retired evening Short'),
            item('@SkincareJoburgRosebank', tomorrow + ' 18:00', 'r7', 'Wrong format for regular slot'),
            item('@SkincareJoburgRosebank', tomorrow + ' 12:00', 'r5', 'Rosebank kept slot #shorts')]
    dv = os.path.join(media, 'veritas', tomorrow); os.makedirs(dv)
    vit = item('@VeritasRecruitmentAgency', tomorrow + ' 15:15', 'vra900', 'Veritas job #shorts')
    vit.update(paid_promotion=False, category_id='28')
    manual = [item('@VeritasRecruitmentAgency', tomorrow + ' 16:00', 'vra901', 'Veritas immediate Short'),
              item('@VeritasRecruitmentAgency', tomorrow + ' 18:00', 'vra902', 'Veritas immediate video', 'regular'),
              item('@VeritasRecruitmentAgency', tomorrow + ' 20:00', 'vra903', 'Veritas unselected item')]
    for entry in manual:
        entry['manual_only'] = True
    for folder, its in ((d2, its2), (dv, [vit, *manual])):
        json.dump({'items': its}, open(os.path.join(folder, 'manifest.json'), 'w'))
        json.dump({'items': [{'manifest_slug': i['slug'], 'status': 'staged_awaiting_youtube_receipt', 'youtube_id': None}
                             for i in its]}, open(os.path.join(folder, 'receipt-ledger.json'), 'w'))
    sh('git', 'add', '.', cwd=media); sh('git', 'commit', '-q', '-m', 'seed 2', cwd=media)
    sh('git', 'push', '-q', 'origin', 'media', cwd=media)
    env3 = dict(env, YT_SK_REFRESH_VERITAS='VERITAS', YT_SK_CHANNEL_VERITAS=CH['VERITAS']); env3.pop('YT_KEEP_SLOTS')
    thumbs = STATE['thumbs']
    out3 = subprocess.run(cmd + ['--dirs', 'skincare-daily,veritas'], env=env3, capture_output=True, text=True)
    print(out3.stdout, out3.stderr)
    assert out3.returncode == 0 and STATE['uploads'] == n_base + 2, (STATE['uploads'], out3.stdout)
    titles = {x['title']: x for x in STATE['videos'].values()}
    assert 'Rosebank retired slot #shorts' not in titles and 'Rosebank kept slot #shorts' in titles
    assert titles['Veritas job #shorts']['who'] == 'VERITAS'
    LV = json.load(open(os.path.join(dv, 'receipt-ledger.json')))['items'][0]
    assert LV['youtube_id'] and LV['status'] == 'youtube_scheduled', LV
    # YouTube's own refusal is kept as evidence, with the hint beside it.
    assert STATE['thumbs'] == thumbs + 1 and STATE['refused'] == 1, (thumbs, STATE)
    kept = json.load(open(os.path.join(dv, 'yt', 'vra900.json')))
    assert 'HTTP 403' in kept['thumbnail'] and 'phone verification' in kept['thumbnail_hint'], kept
    assert json.load(open(os.path.join(d2, 'yt', 'r5.json')))['thumbnail'] == 'done'

    targeted = cmd + ['--publish-veritas-now', 'vra901,vra902']
    out4 = subprocess.run(targeted, env=env3, capture_output=True, text=True)
    assert out4.returncode == 0 and STATE['uploads'] == n_base + 4, (STATE['uploads'], out4.stdout, out4.stderr)
    assert STATE['refused'] == 2, STATE['refused']        # two uploads in one run, one real try
    immediate = [x for x in STATE['videos'].values() if x['title'].startswith('Veritas immediate')]
    assert len(immediate) == 2
    assert all(x['who'] == 'VERITAS' and x['status'] == {'privacyStatus': 'public'} for x in immediate), immediate
    assert all(x['title'] != 'Veritas unselected item' for x in STATE['videos'].values())
    retry = subprocess.run(targeted, env=env3, capture_output=True, text=True)
    assert retry.returncode == 0 and STATE['uploads'] == n_base + 4, (retry.stdout, retry.stderr)

    # A cut-off title is held with its reason and nothing is sent; the corrected manifest goes up on the next run.
    path, ledger = os.path.join(dv, 'manifest.json'), os.path.join(dv, 'receipt-ledger.json')
    data, book = json.load(open(path)), json.load(open(ledger))
    extra = dict(vit, slug='vra950', title='Senior nurse in Austin, bookings in July: a')
    data['items'].append(extra)
    book['items'].append({'manifest_slug': 'vra950', 'status': 'staged_awaiting_youtube_receipt', 'youtube_id': None})
    json.dump(data, open(path, 'w')); json.dump(book, open(ledger, 'w'))
    held = subprocess.run(cmd + ['--dirs', 'veritas'], env=env3, capture_output=True, text=True)
    receipt = json.load(open(os.path.join(dv, 'yt', 'vra950.json')))
    assert held.returncode == 1 and STATE['uploads'] == n_base + 4, (held.stdout, held.stderr)
    assert receipt['status'] == 'HELD_EDITORIAL' and "ends in 'a'" in receipt['error'], receipt
    extra['title'] = 'Senior nurse job in Austin'; json.dump(data, open(path, 'w'))
    freed = subprocess.run(cmd + ['--dirs', 'veritas'], env=env3, capture_output=True, text=True)
    assert freed.returncode == 0 and STATE['uploads'] == n_base + 5, (freed.stdout, freed.stderr)

    # An upload is only finished when YouTube shows it as public after its time. Left at PENDING while YouTube processed it, it was
    # never looked at again (vra214, 31 Dec 2026).
    target = os.path.join(dv, 'yt', 'vra950.json')
    r = json.load(open(target)); vid = r['video_id']
    gone_by = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
    assert 'live_at' not in r, r                            # its time has not come: left alone
    r.update(status='PENDING', publish_at=gone_by); json.dump(r, open(target, 'w'))
    look = lambda: subprocess.run(cmd + ['--dirs', 'veritas'], env=env3, capture_output=True, text=True)
    STATE['videos'][vid]['status'] = {'privacyStatus': 'private', 'publishAt': gone_by, 'uploadStatus': 'uploaded'}
    stuck = look()
    assert stuck.returncode == 1 and 'YT_LIVE_NO' in stuck.stdout and 'NOT LIVE upload uploaded, private' in stuck.stdout, stuck.stdout
    again = look()
    assert again.returncode == 0 and 'YT_LIVE_NO' in again.stdout, again.stdout   # said once as a fault, then only a warning
    STATE['videos'][vid]['status'] = {'privacyStatus': 'public'}
    fine = look(); r = json.load(open(target))
    assert fine.returncode == 0 and 'YT_LIVE_OK' in fine.stdout and r['live_at'] and r['status'] == 'VERIFIED' and 'not_live' not in r, r
    assert 'vra950' not in look().stdout and STATE['uploads'] == n_base + 5       # once is enough, and nothing was uploaded

    print('ALL TESTS PASSED')


if __name__ == '__main__':
    main()
