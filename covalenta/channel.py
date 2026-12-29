"""Covalenta (@CovalentaGlobal): verify the channel with Google. No secrets, response bodies or session URLs in logs.
Mirrors everything/channel.py. The dedicated registration COVALENTA_YOUTUBE_OAUTH (Covalenta's own Web client, written once
from Google Cloud Shell by covalenta/connect.py) wins; otherwise the shared upload app's YT_SK_*_COVALENTA secrets are used."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.client import HTTPException

CHANNEL = 'UCDzutTIwngH6L7mmPuYSjPA'
HANDLE = '@CovalentaGlobal'
NAME = 'COVALENTA_YOUTUBE_OAUTH'  # one JSON value: channel_id, client_id, client_secret, refresh_token
API = 'https://www.googleapis.com/youtube/v3/'
SCOPE = 'https://www.googleapis.com/auth/'
EXPECTED = {SCOPE + 'youtube.upload', SCOPE + 'youtube.readonly'}


class Blocked(Exception):
    """Only fixed diagnostic messages and HTTP status codes may reach the runner log."""


def require(ok, reason):
    if not ok:
        raise Blocked(reason)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def http(method, url, headers=None, data=None, timeout=90):
    try:
        req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
        with urllib.request.build_opener(NoRedirect).open(req, timeout=timeout) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        with e:
            return e.code, e.headers, b''
    except (OSError, HTTPException):
        return 0, {}, b''


def credentials(env):
    bundle = env.get(NAME, "").strip()
    if bundle:
        try:
            raw = json.loads(bundle)
            require(isinstance(raw,dict) and raw.get("channel_id") == CHANNEL,
                    "Dedicated channel registration does not match")
            cfg = [raw.get(k) for k in ("client_id", "client_secret", "refresh_token")]
            require(all(isinstance(x,str) and x.strip() for x in cfg), "Incomplete dedicated registration")
            return cfg
        except ValueError:
            raise Blocked("Dedicated registration is malformed") from None
    client, secret, refresh, channel = [env.get(k,"").strip() for k in
        ("YT_SK_CLIENT_ID", "YT_SK_CLIENT_SECRET", "YT_SK_REFRESH_COVALENTA",
         "YT_SK_CHANNEL_COVALENTA")]
    require(client and secret, "Google client is missing")
    require(not channel or channel == CHANNEL, "Registered channel differs from Covalenta")
    require(refresh, "Covalenta requires Google consent. Channel refresh grant is missing.")
    return [client, secret, refresh]


def identity(token):
    # Only the channel authenticated by this grant is allowed.
    q = urllib.parse.urlencode(dict(part="id,snippet,contentDetails",mine="true"))
    code, _, data = http("GET", API + "channels?" + q, {"Authorization": "Bearer " + token})
    require(code == 200, f"Channel read failed (HTTP {code})")
    result = json.loads(data)
    items = result.get("items", [])
    require(len(items) == 1 and not result.get("nextPageToken"), "Channel grant is ambiguous")
    channel = items[0]
    require(channel.get("id") == CHANNEL and
            channel.get("snippet",{}).get("customUrl","").casefold() == HANDLE.casefold(),
            "Google authenticated a different channel")
    pl = channel.get("contentDetails",{}).get("relatedPlaylists",{}).get("uploads")
    require(pl, "No upload history available")
    return pl


def authorize(env=None):
    client, secret, refresh = credentials(os.environ if env is None else env)
    body = urllib.parse.urlencode(dict(client_id=client, client_secret=secret,
        refresh_token=refresh, grant_type="refresh_token")).encode()
    code, _, raw = http("POST","https://oauth2.googleapis.com/token",
        {"Content-Type":"application/x-www-form-urlencoded"},body)
    require(code==200, f"Google refresh rejected or unavailable (HTTP {code})")
    token = json.loads(raw)
    require(token.get("access_token"), "Google did not return an access token")
    scopes = set(token.get("scope", "").split())
    require(EXPECTED.issubset(scopes) or scopes.intersection({SCOPE+"youtube",SCOPE+"youtube.force-ssl"}),
            "Google has not confirmed both read and upload permissions")
    access = token["access_token"]
    return access, identity(access)


def main():
    try:
        authorize()
        print(f"Verified {HANDLE} ({CHANNEL}) with Google. Upload permission present. No upload performed.")
        return 0
    except Blocked as exc:
        print("Connection pending.", exc)
    except Exception:
        print("Connection pending. Unable to validate the Google response.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
