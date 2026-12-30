"""Offline end to end: covalenta/upload.py -> the real skincare-daily/yt_publish.py against a fake Google API and a local
media branch. Proves the dedicated registration (not the shared app) refreshes the grant, the upload lands on exactly
@CovalentaGlobal, and no credential reaches the committed ledger. Synthetic values only. Needs ffmpeg. Run:
    python3 covalenta/test_upload_e2e.py
"""
import datetime as dt, json, os, subprocess, sys, tempfile, threading, http.server, urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'skincare-daily'))
import test_yt_publish as T  # noqa: E402  (its fake Google API and fixtures)

COV = 'UCDzutTIwngH6L7mmPuYSjPA'
T.CH['COVALENTA'] = COV
SEEN = []


class Fake(T.Fake):
    def do_POST(self):
        if self.path.split('?')[0] == '/token':
            n = int(self.headers.get('Content-Length', 0)); body = self.rfile.read(n)
            SEEN.append(dict(urllib.parse.parse_qsl(body.decode())))
            return self._json(200, {'access_token': 'ya29.tok-' + SEEN[-1]['refresh_token']})
        return super().do_POST()


def main(immediate=False, broker=False):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fake); T.PORT = srv.server_port
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{T.PORT}'
    tmp = tempfile.mkdtemp(); remote, media = os.path.join(tmp, 'remote.git'), os.path.join(tmp, 'media')
    T.sh('git', 'init', '-q', '--bare', remote); T.sh('git', 'init', '-q', '-b', 'media', media)
    T.sh('git', 'config', 'user.email', 't@t', cwd=media); T.sh('git', 'config', 'user.name', 't', cwd=media)
    T.sh('git', 'remote', 'add', 'origin', remote, cwd=media)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=2))); day = now.strftime('%Y-%m-%d')
    later = lambda h: (now + dt.timedelta(hours=h)).strftime('%Y-%m-%d %H:%M')
    sha = lambda b: __import__('hashlib').sha256(b).hexdigest()

    def item(slot, slug, title, fmt, body):
        return {'handle': '@CovalentaGlobal', 'slot_sast': slot, 'format': fmt, 'slug': slug, 'title': title, 'status': 'ready',
                'description': 'General guidance.', 'tags': ['contractor quotes', 'hiring'], 'paid_promotion': False,
                'made_for_kids': False, 'altered_or_synthetic_content': False,
                'media_url': base + ('/files/v.mp4' if fmt == 'short' else '/files/wide.mp4'), 'sha256': sha(body),
                'thumbnail_url': base + '/files/t.jpg', 'thumbnail_sha256': sha(T.JPG)}
    items = [item(later(3), f'cov-{day}-short', 'Synthetic Covalenta Short #shorts', 'short', T.MP4),
             item(later(6), f'cov-{day}-video', 'Synthetic Covalenta video', 'video', T.WIDE)]
    d = Path(media) / 'covalenta' / day; d.mkdir(parents=True)
    (d / 'manifest.json').write_text(json.dumps({'items': items}))
    (d / 'receipt-ledger.json').write_text(json.dumps({'items': [{'manifest_slug': i['slug'], 'status': 'staged'} for i in items]}))
    T.sh('git', 'add', '.', cwd=media); T.sh('git', 'commit', '-q', '-m', 'seed', cwd=media); T.sh('git', 'push', '-q', 'origin', 'media', cwd=media)

    bundle = json.dumps({'channel_id': COV, 'client_id': 'covalenta-web-client', 'client_secret': 'GOCSPX-covalenta-demo',
                         'refresh_token': 'COVALENTA'})
    env = dict(os.environ, YT_TEST_MODE='1', YT_TOKEN_URL=base + '/token', YT_API_BASE=base, RUNNER_TEMP=tmp,
               YT_SK_CLIENT_ID='shared-desktop-client', YT_SK_CLIENT_SECRET='GOCSPX-shared-demo',   # must NOT be used
               COVALENTA_YOUTUBE_OAUTH=bundle)
    env.pop('YT_SK_REFRESH_COVALENTA', None); env.pop('YT_SK_CHANNEL_COVALENTA', None)
    # This is a sandbox subprocess. Real Actions mask directives intentionally contain
    # the synthetic values on stdout; test_cloud.py verifies that masking separately.
    env.pop('GITHUB_ACTIONS', None)
    if broker:
        from broker import run_env
        env = run_env(env, 'ya29.tok-COVALENTA')
        cmd = [sys.executable, str(HERE.parent / 'skincare-daily' / 'yt_publish.py'), media]
    else:
        cmd = [sys.executable, str(HERE / 'upload.py'), media]
    if immediate:
        # Reject invalid or short slugs, and prove no network upload on wrong ID/bad args.
        for arg in (f'cov-{day}-short', f'cov-{day}-video,vra901', 'cov-2026-02-30-video'):
            denied = subprocess.run(cmd + ['--publish-covalenta-now', arg], env=env, capture_output=True, text=True)
            assert denied.returncode != 0 and not T.STATE['videos'], denied.stdout
        args = ['--publish-covalenta-now', f'cov-{day}-video']
    else:
        args = ['--max-uploads', '4', '--dirs', 'covalenta', '--since', day]
    out = subprocess.run(cmd + args, env=env, capture_output=True, text=True)
    print(out.stdout[-1500:], out.stderr[-1500:])
    assert out.returncode == 0, 'publisher run failed'
    if broker:
        assert not SEEN, 'Broker token must not call the refresh endpoint'
    else:
        assert SEEN and all(s['client_id'] == 'covalenta-web-client' and s['client_secret'] == 'GOCSPX-covalenta-demo'
                            and s['refresh_token'] == 'COVALENTA' for s in SEEN), SEEN
    vids = list(T.STATE['videos'].values())
    assert [v['who'] for v in vids] == ['COVALENTA'] * (1 if immediate else 2) and T.CH['COVALENTA'] == COV, vids
    if immediate:
        assert vids[0]['title'] == 'Synthetic Covalenta video' and vids[0]['status'] == {'privacyStatus': 'public'}, vids
        again = subprocess.run(cmd + args, env=env, capture_output=True, text=True)
        assert again.returncode == 0 and len(T.STATE['videos']) == 1, again.stdout
    else:
        assert all(v['status']['privacyStatus'] == 'private' and v['status']['publishAt'] for v in vids), vids
    T.sh('git', 'fetch', '-q', 'origin', cwd=media)
    blob = subprocess.run(['git', 'log', '-p', 'origin/media'], cwd=media, capture_output=True, text=True).stdout
    for secret in ('GOCSPX-covalenta-demo', 'covalenta-web-client', 'GOCSPX-shared-demo', 'ya29.tok-COVALENTA'):
        assert secret not in blob and secret not in out.stdout and secret not in out.stderr, secret
    L = {r['manifest_slug']: r for r in json.loads((Path(media) / 'covalenta' / day / 'receipt-ledger.json').read_text())['items']}
    if immediate:
        assert L[f'cov-{day}-video'].get('youtube_id') and L[f'cov-{day}-video']['status'] == 'youtube_published', L
        assert L[f'cov-{day}-short']['status'] == 'staged' and not L[f'cov-{day}-short'].get('youtube_id'), L
        print('E2E OK: one Covalenta landscape published immediately, no Short, repeat is idempotent.')
    else:
        assert all(r.get('youtube_id') and r.get('status') == 'youtube_scheduled' for r in L.values()), L
        print('E2E OK: dedicated registration used, 2 uploads scheduled on', COV, ', no credential in logs or ledger')


if __name__ == '__main__':
    main(immediate='--immediate' in sys.argv[1:], broker='--broker' in sys.argv[1:])
