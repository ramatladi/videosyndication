#!/usr/bin/env python3
"""Render Covalenta's planned video and Short in 4K, check them, and stage them for the Google upload app.

    python3 covalenta/stage.py MEDIA_CHECKOUT [--date YYYY-MM-DD]      default: today and tomorrow (South African dates)
    python3 covalenta/stage.py --waiting MEDIA_CHECKOUT                prints true if something is ready but not uploaded;
                                                               fails if it is and the channel is not signed in

The checks are Nuna Gaming's quality gate (nunadyk/stage.py: 4K, sound level, pace, no frozen or black picture, the narration
transcribed and compared with the script) plus this channel's own rules. Anything that fails is not staged, so it cannot be published.
"""
import argparse, datetime as dt, importlib.util, json, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('gate', HERE.parent / 'nunadyk' / 'stage.py')
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
sys.path.insert(0, str(HERE.parent))
from title_guard import item_faults  # noqa: E402

HANDLE, SERIES = '@CovalentaGlobal', 'covalenta'
SLOTS = {'short': '15:30', 'video': '19:30'}   # South African time: 08:30 and 12:30 in New York
# Never on this channel: how professionals are checked (a trade secret), prices behind the price, other brands, AI, email addresses.
FORBIDDEN = re.compile(r'royal rs|newsflix|friendly college|markup|commission|our register check|we verify|artificial intelligence|\bA\.?I\.?\b|@covalenta\.com|\b30%', re.I)


def rules(plan, meta):
    text = ' '.join([meta['title'], meta['description'], *meta['tags'], json.dumps(plan['scenes'], ensure_ascii=False)])
    out = [f"says {found[0]!r}"] if (found := FORBIDDEN.search(text)) else []
    if not 20 <= len(plan['seo_title']) <= 70:
        out.append(f"title is {len(plan['seo_title'])} characters (want 20-70)")
    return out + item_faults(meta['title'], meta['description'])


def load(path, day):
    return json.loads(path.read_text()) if path.exists() else {'date': day, 'timezone': 'Africa/Johannesburg', 'items': []}


def waiting(media):
    today = dt.datetime.now(gate.SAST).date().isoformat()
    return any(it.get('status') == 'ready' and next((r for r in load(d / 'receipt-ledger.json', d.name)['items'] if r['manifest_slug'] == it['slug'] and not r.get('youtube_id')), None)
               for d in (Path(media) / SERIES).glob('20*') if d.name >= today for it in load(d / 'manifest.json', d.name)['items'])


def make(day, role, plan_path, ddir):
    plan = json.loads(plan_path.read_text()); fmt = 'long' if role == 'video' else 'short'
    slug = f'cov-{day}-{role}' + (f"-r{int(plan['rev'])}" if plan.get('rev') else '')
    M, R = load(ddir / 'manifest.json', day), load(ddir / 'receipt-ledger.json', day)
    if any(x['slug'] == slug for x in M['items']):
        return None
    if plan['format'] != fmt:
        return f'{slug}: the plan format does not match its file name'
    work = Path(tempfile.mkdtemp())
    if subprocess.run([sys.executable, str(HERE / 'make.py'), str(plan_path), str(work)]).returncode or not (work / 'video.mp4').exists():
        return f'{slug}: render failed'
    secs, problems = gate.probe(work / 'video.mp4', fmt)
    meta = json.loads((work / 'meta.json').read_text())
    mp4, jpg = (work / 'video.mp4').rename(work / f'{slug}.mp4'), (work / 'thumbnail.jpg').rename(work / f'{slug}.jpg')
    problems += gate.quality(mp4, meta, fmt, secs, work) + rules(plan, meta)
    sheet = (work / 'scenes.jpg').rename(work / f'{slug}-scenes.jpg')
    info = work / f'{slug}-meta.json'; info.write_text(json.dumps({**meta, 'problems': problems}, indent=1, ensure_ascii=False))
    base = gate.release_upload(f'{SERIES}-{day}', [sheet, info, mp4, jpg])
    if problems:
        return f'{slug}: ' + '; '.join(problems)
    kind = 'short' if fmt == 'short' else 'video'
    M['items'] = [dict(x, status='replaced') if x['slug'].startswith(f'cov-{day}-{role}') else x for x in M['items']]
    M['items'].append({'handle': HANDLE, 'slot_sast': f'{day} {SLOTS[role]}', 'format': kind, 'slug': slug, 'title': meta['title'], 'description': meta['description'], 'tags': meta['tags'],
                       'category_id': '26', 'default_language': 'en', 'audio_language': 'en', 'made_for_kids': False, 'paid_promotion': False, 'altered_or_synthetic_content': False,
                       'media_url': base + mp4.name, 'sha256': gate.sha(mp4), 'thumbnail_url': base + jpg.name, 'thumbnail_sha256': gate.sha(jpg), 'seconds': round(secs, 1),
                       'speech_error_rate': meta.get('speech_error_rate'), 'status': 'ready'})
    R['items'].append({'channel': HANDLE, 'time': SLOTS[role], 'format': kind, 'status': 'staged', 'title': meta['title'], 'manifest_slug': slug, 'media_sha256': M['items'][-1]['sha256']})
    (ddir / 'manifest.json').write_text(json.dumps(M, indent=1, ensure_ascii=False)); (ddir / 'receipt-ledger.json').write_text(json.dumps(R, indent=1, ensure_ascii=False))
    print(f'staged {slug} ({secs:.0f} s) for {day} {SLOTS[role]} SAST: {meta["title"]}')
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('media'); ap.add_argument('--date'); ap.add_argument('--waiting', action='store_true'); ap.add_argument('--cloud-broker', action='store_true')
    a = ap.parse_args()
    if a.waiting:
        # 26-28 Dec 2026: green runs, nothing published. Signed in = the dedicated registration (covalenta/connect.py, from
        # Google Cloud Shell) or the shared upload app's YT_SK_REFRESH_COVALENTA.
        signed_in = os.environ.get('COVALENTA_YOUTUBE_OAUTH', '').strip() or os.environ.get('YT_SK_REFRESH_COVALENTA', '').strip()
        if (left := waiting(a.media)) and not (signed_in or a.cloud_broker):
            sys.exit(f'::error::{HANDLE} is not signed in, so the videos that are ready cannot be uploaded. Once, in Google Cloud '
                     'Shell: covalenta/CONNECT.md. Or on a Mac: python3 skincare-daily/yt_auth.py --choose-client COVALENTA --keep-shared-client')
        print('true' if left else 'false'); return
    now = dt.datetime.now(gate.SAST).date()
    days, failed = [a.date] if a.date else [(now + dt.timedelta(days=i)).isoformat() for i in (0, 1)], []
    for day in days:
        plans = [(r, HERE / 'plans' / day / f'{r}.json') for r in SLOTS]
        ddir = Path(a.media) / SERIES / day; ddir.mkdir(parents=True, exist_ok=True)
        for role, path in plans:
            if path.exists():
                if fault := make(day, role, path, ddir):
                    failed.append(fault)
            elif day > now.isoformat() or a.date:
                failed.append(f'{day} {role}: no plan has been written')
    if failed:
        print('NOT STAGED:\n  ' + '\n  '.join(failed)); sys.exit(1)


if __name__ == '__main__':
    main()
