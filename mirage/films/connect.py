#!/usr/bin/env python3
"""Authorize only the Mirage Tropical Records channel in the existing YouTube app.
Derived from skincare-daily/yt_auth.py. Run on the Mac that has the app.
The Google consent screen opens locally. This never replaces shared app settings.
"""
import base64, hashlib, http.server, json, os, secrets, subprocess, sys, threading, time
import urllib.error, urllib.parse, urllib.request, webbrowser

REPO = 'ramatladi/videosyndication'
SCOPES = ' '.join('https://www.googleapis.com/auth/' + s for s in ('youtube.upload', 'youtube.readonly'))
HANDLE = '@MirageTropicalRecords'
CHANNEL = 'UCnp_vLPmcwZu6NNAWSsOKmg'
TIMEOUT = 600

def client(path, port):
    raw = json.load(open(path))
    if 'installed' in raw:
        c, host = raw['installed'], '127.0.0.1'
    elif 'web' in raw:
        if not port:
            sys.exit('This is a "Web application" client: add --port N (http://localhost:N/ must be registered).')
        c, host = raw['web'], 'localhost'
    else:
        sys.exit('Unrecognised client JSON: expected a "Desktop app" or "Web application" OAuth client.')
    if not c.get('client_id') or not c.get('client_secret'):
        sys.exit('This client JSON has no client_secret. Nothing was saved.')
    return c['client_id'], c['client_secret'], host


def sign_in(cid, csec, host, port, handle):
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    state = secrets.token_urlsafe(24)
    got, done = {}, threading.Event()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
            if u.path != '/' or q.get('state', [''])[0] != state or done.is_set():
                self.send_response(400); self.end_headers(); return
            got.update({k: v[0] for k, v in q.items()}); done.set()
            self.send_response(200); self.send_header('Content-Type', 'text/plain'); self.end_headers()
            self.wfile.write(b'Done - close this tab and go back to the terminal.')

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(('127.0.0.1', port or 0), H); srv.timeout = 1
    redirect = f'http://{host}:{srv.server_port}/'
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({
        'client_id': cid, 'redirect_uri': redirect, 'response_type': 'code', 'scope': SCOPES,
        'access_type': 'offline', 'prompt': 'consent select_account', 'state': state,
        'code_challenge': challenge, 'code_challenge_method': 'S256'})
    print(f'\n=== {handle} ===\nOpening Google sign-in. Pick the {handle} channel, then Allow.')
    print('If no browser opens, paste this address into one:\n' + url)
    webbrowser.open(url)
    deadline = time.time() + TIMEOUT
    while not done.is_set() and time.time() < deadline:
        srv.handle_request()
    srv.server_close()
    if 'code' not in got:
        print(f'{handle}: sign-in not completed ({got.get("error", "timed out")}). Nothing saved.'); return None
    body = urllib.parse.urlencode({'code': got['code'], 'client_id': cid, 'client_secret': csec,
                                   'redirect_uri': redirect, 'grant_type': 'authorization_code',
                                   'code_verifier': verifier}).encode()
    try:
        tok = json.loads(urllib.request.urlopen(urllib.request.Request(
            'https://oauth2.googleapis.com/token', data=body,
            headers={'Content-Type': 'application/x-www-form-urlencoded'}), timeout=60).read())
    except urllib.error.HTTPError as e:
        print(f'{handle}: Google refused the code exchange (HTTP {e.code}). Nothing saved.'); return None
    if 'refresh_token' not in tok:
        print(f'{handle}: Google returned no refresh token. Nothing saved; run this channel again.'); return None
    me = json.loads(urllib.request.urlopen(urllib.request.Request(
        'https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true',
        headers={'Authorization': 'Bearer ' + tok['access_token']}), timeout=60).read())
    items = me.get('items', [])
    got_handle = (items[0]['snippet'].get('customUrl', '') if len(items) == 1 else '').lower().lstrip('@')
    if got_handle != handle.lower().lstrip('@') or items[0].get('id') != CHANNEL:
        print(f'{handle}: that sign-in is for {[i["snippet"].get("customUrl") or i["snippet"].get("title") for i in items]},'
              f' not {handle}. Nothing saved; run again and pick {handle}.'); return None
    print(f'{handle}: signed in as "{items[0]["snippet"]["title"]}" ({items[0]["id"]})')
    return tok['refresh_token'], items[0]['id']


def gh_secret(name, value):
    subprocess.run(['gh', 'secret', 'set', name, '-R', REPO], input=value.encode(), check=True,
                   stdout=subprocess.DEVNULL)


def confirm_registration(key):
    """Read names only from the same repository that supplies the publisher."""
    expected = {'YT_SK_CLIENT_ID', 'YT_SK_CLIENT_SECRET', f'YT_SK_REFRESH_{key}', f'YT_SK_CHANNEL_{key}'}
    for delay in (0, 2, 5):
        time.sleep(delay)
        listing = subprocess.run(['gh', 'secret', 'list', '-R', REPO, '--app', 'actions',
                                  '--json', 'name'], text=True, capture_output=True)
        if listing.returncode:
            return False
        try:
            names = {row['name'] for row in json.loads(listing.stdout)}
        except (ValueError, KeyError, TypeError):
            return False
        if expected.issubset(names):
            return True
    return False



def main():
    import shutil
    if not shutil.which("gh"):
        sys.exit("Run on the computer with the existing GitHub CLI and YouTube upload app.")
    status = subprocess.run(["gh", "auth", "status", "-h", "github.com"], capture_output=True)
    if status.returncode:
        sys.exit("Sign in with gh auth login first.")
    if len(sys.argv) == 2:
        path = sys.argv[1]
    elif sys.platform == "darwin" and len(sys.argv) == 1:
        picker = 'POSIX path of (choose file with prompt "Select the existing YouTube upload app client JSON" of type {"json"})'
        choice = subprocess.run(["osascript", "-e", picker], capture_output=True, text=True)
        path = choice.stdout.strip()
        if choice.returncode or not path:
            sys.exit("No file selected. Nothing was saved.")
    else:
        sys.exit("Run python3 Connect-Mirage.py on your Mac, or give the local desktop application JSON as the only argument.")
    cid, csec, host = client(path, 0)
    result = sign_in(cid, csec, host, 0, HANDLE)
    if not result or result[1] != CHANNEL:
        sys.exit("The correct channel was not confirmed. Nothing was saved.")
    gh_secret("YT_SK_CHANNEL_MIRAGE", CHANNEL)
    gh_secret("YT_SK_REFRESH_MIRAGE", result[0])
    if not confirm_registration("MIRAGE"):
        sys.exit("Could not verify the four registration names on GitHub. Check the app registration.")
    print("Registration confirmed for @MirageTropicalRecords.")
    job = subprocess.run(["gh", "workflow", "run", "mirage-films.yml", "--ref", "main", "-R", REPO], capture_output=True)
    if job.returncode == 0:
        print("Requested a check of the current Mirage queue.")
    else:
        print("The scheduled workflow will check the queue on its next run.")


if __name__ == "__main__":
    main()
