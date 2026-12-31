"""Free video clips for the music channels (Sello, 31 Dec 2026: free videos where they fit, several pictures always).

`pick` chooses reviewed Pixabay clips (clips.json) for one song; the builds add them to the photos by themselves, so no
scheduled run has to search for footage. A clip that cannot be downloaded is left out and never costs the release.
"""
import hashlib, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = 'https://cdn.pixabay.com/'
APART = ('jealousy', 'argument', 'break-up', 'heartbreak', 'missing', 'got away', 'moving on')   # no happy couples in these songs


def pick(key, fmt, theme='', used=(), count=3):
    """`count` clips for this song and format: the least used first, then an order of its own. `used`: page URLs already shown."""
    pool = [c for c in json.load(open(os.path.join(HERE, 'clips.json')))['clips'] if fmt in c['formats']]
    used = list(used)
    order = sorted(pool, key=lambda c: (used.count(c['page']), hashlib.sha256(f"{key}{c['id']}".encode()).hexdigest()))
    scenes = [c for c in order if c['mood'] == 'scene']
    couples = [] if any(w in (theme or '').lower() for w in APART) else [c for c in order if c['mood'] == 'couple']
    chosen = couples[:max(0, count - 1)]
    chosen = chosen + scenes[:count - len(chosen)]
    return [{'url': c['url'], 'page': c['page'], 'photographer': c['photographer'], 'kind': 'clip', 'source': 'pixabay'} for c in chosen]


def fetch(clips, folder, run=subprocess.run):
    """Download; returns [(clip, path)] for the ones that arrived whole."""
    got = []
    for c in clips:
        path = os.path.join(folder, 'clip-' + os.path.basename(c['url']))
        try:
            if not c['url'].startswith(HOST): raise ValueError('not a Pixabay file')
            run(['curl', '-sSLf', '--retry', '3', '-m', '240', '-o', path, c['url']], check=True)
            run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', path], check=True, capture_output=True)
            got.append((c, path))
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            print(f'warning: clip left out ({c["page"]}): {str(e)[:160]}')
    return got
