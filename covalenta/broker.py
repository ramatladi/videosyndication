"""Use Cloudflare's Covalenta-only broker from authorized GitHub-hosted runners.
The Google Web client and long-lived refresh grant stay in the encrypted vault.
No OIDC assertion or access token is emitted, persisted, or written to a ledger.
"""
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from channel import CHANNEL, HANDLE, Blocked, http, identity, require  # noqa: E402

BROKER = 'https://acne-youtube-automation.ramatladi-mphela.workers.dev/covalenta/token'
AUD = 'urn:royal-rs:youtube:covalenta'
# workers.dev answers Python's default User-Agent with 403 (Cloudflare error 1010) before the Worker runs, so name this client:
# https://developers.cloudflare.com/workers/configuration/routing/workers-dev/
AGENT = 'covalenta-publisher/1.0 (+https://github.com/ramatladi/videosyndication)'
SAFE_TOKEN = re.compile(r'[A-Za-z0-9_.~-]{20,16000}\Z')


def loan(env=None):
    env = os.environ if env is None else env
    u = urllib.parse.urlsplit(env.get('ACTIONS_ID_TOKEN_REQUEST_URL', ''))
    require(u.scheme == 'https' and u.hostname and u.hostname.endswith('.actions.githubusercontent.com')
            and not u.username and not u.password and u.port in (None, 443) and not u.fragment,
            'GitHub OIDC endpoint unavailable')
    credential = env.get('ACTIONS_ID_TOKEN_REQUEST_TOKEN', '')
    require(bool(credential), 'GitHub OIDC permission unavailable')
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if k != 'audience']
    q.append(('audience', AUD))
    url = urllib.parse.urlunsplit(u._replace(query=urllib.parse.urlencode(q)))
    status, _, raw = http('GET', url, {'Authorization': 'Bearer ' + credential})
    require(status == 200, f'GitHub OIDC request failed (HTTP {status})')
    assertion = json.loads(raw).get('value')
    require(isinstance(assertion, str) and SAFE_TOKEN.fullmatch(assertion), 'GitHub OIDC assertion unavailable')
    status, _, raw = http('POST', BROKER, {'Authorization': 'Bearer ' + assertion, 'Content-Type': 'application/json',
                                           'User-Agent': AGENT}, b'{}')
    if status == 403:
        check = _.get('X-Covalenta-Auth-Check', '')
        allowed = {'request','decode','header','clock','jwks-fetch','jwks-match','key-import','signature'}
        claim_keys = {'issuer','audience','repository','repository_id','owner_id','subject','ref','runner','workflow','event'}
        if check in allowed or (check.startswith('claim-') and set(check[6:].split('-')) <= claim_keys):
            raise Blocked('Cloud broker refused request (HTTP 403; check: ' + check + ')')
    require(status == 200, 'Covalenta Google consent pending' if status == 409 else f'Cloud broker refused request (HTTP {status})')
    d = json.loads(raw)
    require(d.get('channel_id') == CHANNEL, 'Broker channel differs')
    tok, lifetime = d.get('access_token'), d.get('expires_in')
    require(isinstance(tok, str) and SAFE_TOKEN.fullmatch(tok) and type(lifetime) is int and lifetime >= 900,
            'Insufficient access token lifetime')
    identity(tok)  # read-only exact channel check, independent of the broker check
    return tok


def run_env(env, tok):
    """No credentials for any other channel, and no GitHub OIDC assertion in the publisher subprocess."""
    out = {k: v for k, v in env.items() if not (k.startswith('YT_SK_') or k.startswith('ACTIONS_ID_TOKEN_') or k == 'COVALENTA_YOUTUBE_OAUTH')}
    out.update(YT_SK_ACCESS_COVALENTA=tok, YT_SK_CHANNEL_COVALENTA=CHANNEL)
    return out


def main():
    try:
        loan()
        print(f'Verified {HANDLE} ({CHANNEL}) using the existing cloud Google app. No upload performed.')
        return 0
    except Blocked as exc:
        print('Connection pending.', exc)
    except Exception:
        print('Connection pending. Unable to validate the cloud broker response.')
    return 1


if __name__ == '__main__':
    sys.exit(main())
