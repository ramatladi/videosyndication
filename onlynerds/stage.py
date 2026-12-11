#!/usr/bin/env python3
"""Render the day's Only Nerds plans in 4K and stage them for the YouTube upload app.

    python3 onlynerds/stage.py MEDIA_CHECKOUT [--date YYYY-MM-DD] [--only slug,slug]

Sello, 12 Dec 2026: Only Nerds (@OnlyNerdsHQ) publishes 2 Shorts + 1 regular video a day through the Google upload
app (YouTube Data API, .github/workflows/onlynerds-upload.yml, channel key ONLYNERDS), not Metricool.

For every onlynerds/plans/<DATE>/<slug>.json not yet in MEDIA_CHECKOUT/onlynerds/<DATE>/manifest.json:
  1. render it with onlynerds/make.py (4K: Short 2160x3840 <= 2:59, video 3840x2160 <= 5:00, narration only);
  2. check the file with ffprobe (size, length, audio) and refuse anything outside the standard;
  3. attach the MP4 and thumbnail to the GitHub release "onlynerds-<DATE>" of this public repo (files can be large);
  4. add the item to the media branch's onlynerds/<DATE>/manifest.json + receipt-ledger.json, which the hourly
     upload workflow publishes at the plan's slot (future slots are scheduled, overdue ones posted now).
Videos are public, not made for kids, and never labelled as altered/synthetic content (Sello's standing rule).
"""
import argparse, datetime as dt, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = 'ramatladi/videosyndication'
HANDLE = '@OnlyNerdsHQ'
SERIES = 'onlynerds'
SAST = dt.timezone(dt.timedelta(hours=2))
SLOTS = {'short-1': '15:00', 'video': '19:00', 'short-2': '23:00'}   # SAST (08:00, 12:00, 16:00 New York)
WANT = {'short': ((2160, 3840), 179.5), 'long': ((3840, 2160), 300.5)}


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def probe(path, fmt):
    raw = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration',
                          '-of', 'json', str(path)], capture_output=True, text=True, check=True).stdout
    p = json.loads(raw)
    v = [s for s in p['streams'] if s['codec_type'] == 'video'][0]
    size, secs = (v['width'], v['height']), float(p['format']['duration'])
    want, limit = WANT[fmt]
    problems = []
    if size != want:
        problems.append(f'{size} is not 4K {want}')
    if secs > limit:
        problems.append(f'runs {secs:.1f}s (limit {limit:.0f}s)')
    if secs < 20:
        problems.append(f'only {secs:.1f}s')
    if not any(s['codec_type'] == 'audio' for s in p['streams']):
        problems.append('no narration track')
    return secs, problems


def release_upload(tag, files):
    if subprocess.run(['gh', 'release', 'view', tag, '-R', REPO], capture_output=True).returncode:
        subprocess.run(['gh', 'release', 'create', tag, '-R', REPO, '--prerelease', '--title', tag,
                        '--notes', 'Only Nerds media staged for the YouTube upload app'], check=True)
    subprocess.run(['gh', 'release', 'upload', tag, '-R', REPO, '--clobber', *map(str, files)], check=True)
    return f'https://github.com/{REPO}/releases/download/{tag}/'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('media'); ap.add_argument('--date'); ap.add_argument('--only')
    a = ap.parse_args()
    days = [a.date] if a.date else sorted(d.name for d in (HERE / 'plans').iterdir() if d.is_dir())[-3:]
    failed = []
    for day in days:
        pdir = HERE / 'plans' / day
        if not pdir.is_dir():
            continue
        ddir = Path(a.media) / SERIES / day; ddir.mkdir(parents=True, exist_ok=True)
        mpath, lpath = ddir / 'manifest.json', ddir / 'receipt-ledger.json'
        M = json.loads(mpath.read_text()) if mpath.exists() else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
        R = json.loads(lpath.read_text()) if lpath.exists() else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}
        done = {it['slug'] for it in M['items']}
        for plan_path in sorted(pdir.glob('*.json')):
            role = plan_path.stem                      # short-1 | video | short-2
            slug = f'on-{day}-{role}'
            if slug in done or (a.only and slug not in a.only.split(',')):
                continue
            plan = json.loads(plan_path.read_text())
            fmt = 'long' if plan.get('format') == 'long' else 'short'
            work = Path(tempfile.mkdtemp())
            r = subprocess.run([sys.executable, str(HERE / 'make.py'), str(plan_path), str(work)])
            if r.returncode or not (work / 'video.mp4').exists():
                failed.append(f'{slug}: render failed'); continue
            secs, problems = probe(work / 'video.mp4', fmt)
            if problems:
                failed.append(f'{slug}: ' + '; '.join(problems)); continue
            meta = json.loads((work / 'meta.json').read_text())
            mp4, jpg = work / f'{slug}.mp4', work / f'{slug}.jpg'
            (work / 'video.mp4').rename(mp4); (work / 'thumbnail.jpg').rename(jpg)
            base = release_upload(f'onlynerds-{day}', [mp4, jpg])
            slot = plan.get('slot') or SLOTS.get(role, '19:00')
            item = {'handle': HANDLE, 'slot_sast': f'{day} {slot}', 'format': 'short' if fmt == 'short' else 'video',
                    'slug': slug, 'title': meta['title'], 'description': meta['description'], 'tags': meta['tags'],
                    'category_id': '28', 'default_language': 'en', 'audio_language': 'en', 'made_for_kids': False,
                    'paid_promotion': False, 'altered_or_synthetic_content': False,
                    'media_url': base + mp4.name, 'sha256': sha(mp4),
                    'thumbnail_url': base + jpg.name, 'thumbnail_sha256': sha(jpg),
                    'source_url': plan.get('url', ''), 'field': plan.get('field', ''), 'seconds': round(secs, 1),
                    'status': 'ready'}
            M['items'].append(item)
            R['items'].append({'channel': HANDLE, 'time': slot, 'format': item['format'], 'status': 'staged',
                               'title': meta['title'], 'manifest_slug': slug, 'media_sha256': item['sha256']})
            mpath.write_text(json.dumps(M, indent=1, ensure_ascii=False))
            lpath.write_text(json.dumps(R, indent=1, ensure_ascii=False))
            print(f'staged {slug} ({fmt}, {secs:.0f}s) for {day} {slot} SAST: {meta["title"]}')
    if failed:
        print('NOT STAGED:\n  ' + '\n  '.join(failed))
        sys.exit(1)


if __name__ == '__main__':
    main()
