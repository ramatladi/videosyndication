"""Publish staged Covalenta videos with the shared publisher (skincare-daily/yt_publish.py), unchanged.

When the dedicated registration COVALENTA_YOUTUBE_OAUTH exists (Covalenta's own Web client, written once from Google
Cloud Shell by covalenta/connect.py), its client and refresh grant are handed to the publisher for this process only,
as the names it already reads (YT_SK_CLIENT_ID, YT_SK_CLIENT_SECRET, YT_SK_REFRESH_COVALENTA, YT_SK_CHANNEL_COVALENTA).
The publisher redacts every YT_SK_* value from its output, and each value is also masked in the Actions log.
Without the registration, the environment is passed through as it is (the shared upload app's Covalenta secrets).
Nothing is uploaded unless the registration names exactly @CovalentaGlobal's channel.

    python3 covalenta/upload.py MEDIA_CHECKOUT [yt_publish.py arguments...]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from channel import Blocked, CHANNEL, NAME, credentials  # noqa: E402

PUBLISHER = HERE.parent / 'skincare-daily' / 'yt_publish.py'


def environment(env):
    """The publisher's environment: the dedicated registration when present, otherwise env unchanged."""
    out = {k: v for k, v in env.items() if k != NAME}
    if not env.get(NAME, '').strip():
        return out, []
    client, secret, refresh = credentials(env)   # checks the registration names exactly Covalenta's channel
    out.update(YT_SK_CLIENT_ID=client, YT_SK_CLIENT_SECRET=secret,
               YT_SK_REFRESH_COVALENTA=refresh, YT_SK_CHANNEL_COVALENTA=CHANNEL)
    return out, [client, secret, refresh]


def main(argv):
    try:
        if argv and argv[0] == '--cloud-broker':
            from broker import loan, run_env
            argv = argv[1:]
            # This invocation has no other channel's credentials or token acquisition authority.
            token = loan()
            env, values = run_env(os.environ, token), [token]
        else:
            env, values = environment(os.environ)
    except Blocked as exc:
        sys.exit(f'::error::Covalenta registration not usable: {exc}. Nothing uploaded.')
    except Exception:
        sys.exit('::error::Covalenta cloud registration could not be verified. Nothing uploaded.')
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        for v in values:
            print(f'::add-mask::{v}', flush=True)
    return subprocess.run([sys.executable, str(PUBLISHER), *argv], env=env).returncode


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
