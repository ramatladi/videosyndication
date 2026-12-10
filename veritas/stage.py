"""Stage a built Veritas upload for the YouTube publisher (since 10 Dec 2026 Veritas no longer goes through Metricool).

    python3 veritas/stage.py MEDIA_CHECKOUT veritas/jobs/vraNNN.json SLOT_ET [--thumb out/vraNNN_thumb.jpg]

MEDIA_CHECKOUT is a checkout of the media branch that already holds vraNNN.mp4 (and vraNNN_thumb.jpg for videos) at its
root, pushed and reachable at raw.githubusercontent.com. SLOT_ET is the planned slot, "YYYY-MM-DDTHH:MM" in
America/New_York. The script writes (or updates) veritas/<SAST DATE>/manifest.json and receipt-ledger.json in the
checkout, in the same format as the skincare channels, so .github/workflows/skincare-upload.yml (skincare-daily/
yt_publish.py --dirs skincare-daily,veritas) uploads it to @VeritasRecruitmentAgency with the YouTube Data API at the
slot time. It never uploads anything itself and never touches a row that already has a youtube_id. Commit and push the
two JSON files afterwards.
"""
import datetime as dt, hashlib, json, os, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = 'https://raw.githubusercontent.com/ramatladi/videosyndication/media/'
HANDLE = '@VeritasRecruitmentAgency'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    media, job_path, slot_et = argv[0], argv[1], argv[2]
    thumb = argv[argv.index('--thumb') + 1] if '--thumb' in argv else None
    job = json.load(open(job_path))
    vid = job['id']
    mp4 = os.path.join(media, vid + '.mp4')
    if not os.path.exists(mp4):
        sys.exit(f'{mp4} is not in the media checkout; host it first')
    d = json.loads(subprocess.run([sys.executable, os.path.join(HERE, 'describe.py'), job_path],
                                  capture_output=True, text=True, check=True).stdout)
    for field in (d['yt_title'], d['description'], ' '.join(d['tags'])):
        if 'newsflix' in field.lower() or 'news flix' in field.lower():
            sys.exit('describe output names the jobs source; rewrite the job file first')
    t = dt.datetime.strptime(slot_et, '%Y-%m-%dT%H:%M').replace(tzinfo=ZoneInfo('America/New_York'))
    sast = t.astimezone(dt.timezone(dt.timedelta(hours=2)))
    day = sast.strftime('%Y-%m-%d')
    short = job['format'] == 'short'
    item = {'handle': HANDLE, 'slot_sast': sast.strftime('%Y-%m-%d %H:%M'), 'slot_et': slot_et,
            'format': 'short' if short else 'regular', 'slug': vid, 'title': d['yt_title'],
            'description': d['description'], 'tags': d['tags'], 'category_id': '28',
            'default_language': 'en', 'audio_language': 'en', 'made_for_kids': False, 'paid_promotion': False,
            'altered_or_synthetic_content': False, 'media_url': RAW + vid + '.mp4', 'sha256': sha(mp4),
            'status': 'ready'}
    if thumb and not short:
        tp = os.path.join(media, vid + '_thumb.jpg')
        if not os.path.exists(tp):
            sys.exit(f'{tp} is not in the media checkout; host the thumbnail first')
        item.update(thumbnail_url=RAW + vid + '_thumb.jpg', thumbnail_sha256=sha(tp))
    folder = os.path.join(media, 'veritas', day)
    os.makedirs(folder, exist_ok=True)
    mf, lf = os.path.join(folder, 'manifest.json'), os.path.join(folder, 'receipt-ledger.json')
    M = json.load(open(mf)) if os.path.exists(mf) else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
    L = json.load(open(lf)) if os.path.exists(lf) else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
    row = next((r for r in L['items'] if r.get('manifest_slug') == vid), None)
    if row and row.get('youtube_id'):
        sys.exit(f'{vid} is already on YouTube ({row["youtube_id"]}); nothing changed')
    M['items'] = [i for i in M['items'] if i['slug'] != vid] + [item]
    M['items'].sort(key=lambda i: i['slot_sast'])
    if row is None:
        row = {'channel': HANDLE}
        L['items'].append(row)
    row.update(time=item['slot_sast'][11:16], format=item['format'], status='staged_awaiting_youtube_receipt',
               youtube_id=None, title=item['title'], manifest_slug=vid, media_sha256=item['sha256'],
               asset_checksums_verified=True)
    L['items'].sort(key=lambda r: r['time'])
    json.dump(M, open(mf, 'w'), indent=2, ensure_ascii=False)
    json.dump(L, open(lf, 'w'), indent=2, ensure_ascii=False)
    print(json.dumps({'staged': vid, 'slot_sast': item['slot_sast'], 'manifest': os.path.relpath(mf, media)}))


if __name__ == '__main__':
    main(sys.argv[1:])
