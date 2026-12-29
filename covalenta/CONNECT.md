# Authorize Covalenta in the cloud

This one-time setup connects only [@CovalentaGlobal](https://www.youtube.com/@CovalentaGlobal) (`UCDzutTIwngH6L7mmPuYSjPA`) to GitHub Actions.
It mirrors `everything/CONNECT.md`. It does not upload a video, needs no Mac, and no computer has to stay on afterwards: rendering and
uploads keep running on GitHub's runners (`.github/workflows/covalenta.yml`). Keep secrets, approval codes and callback URLs with
login parameters out of chat, commits and screenshots.

## 1. Open the private terminal

Sign into [Google Cloud Shell](https://shell.cloud.google.com/?show=terminal) with the account that manages the existing YouTube
publishing project (`globalnewsflix-video`). Run this block. It downloads only the two pinned setup modules and verifies both checksums.

```bash
(
  set -eu
  d=$(mktemp -d)
  trap 'rm -rf -- "$d"' EXIT
  cd "$d"
  base=https://raw.githubusercontent.com/ramatladi/videosyndication/PINNED_COMMIT/covalenta
  for f in channel.py connect.py; do
    curl -qfsS --proto '=https' "$base/$f" -o "$f"
  done
  sha256sum --check <<'HASHES'
679c6897d7e5e215508b6614dd1f5b4ffecbb60959928a1816c7fb32b62b80bc  channel.py
6fe41eb8a2dae85d165e54ee711256fe8659110cc1a612e0ce00d5a48938453a  connect.py
HASHES
  python3 -EBs connect.py
)
```

`PINNED_COMMIT` is the main commit that contains these two files with these checksums (set when this guide is merged).

## 2. Register the callback

Keep the terminal open. In [Google Auth Platform](https://console.cloud.google.com/auth/clients?project=globalnewsflix-video), stay in the
existing `globalnewsflix-video` project (consent app "GlobalNewsFlix", In production). Choose **Create client**, **Web application**,
name it **Covalenta cloud publishing**, and under **Authorized redirect URIs** paste the exact HTTPS address ending in `/oauth/callback`
printed in the terminal. Do not change the shared Desktop client ("Acne Medicine channel uploader"), "GitHub video uploader" or any
other client, and do not enable a paid service. Enter the new client ID and secret only at the two hidden terminal prompts.

## 3. Approve the channel

Follow the GitHub CLI prompt as `ramatladi`, approving only on GitHub's own page. Open the private Cloud Shell preview link shown next
and complete Google consent within ten minutes: choose the account that manages Covalenta, then **Covalenta (@CovalentaGlobal)**, and
approve YouTube read and upload access.

The helper uses offline access with PKCE and proves the grant by refreshing it and reading the channel. A different channel ID or handle,
or an ambiguous answer, stops setup with nothing saved. It refuses to run if `COVALENTA_YOUTUBE_OAUTH` already exists. Otherwise it sends
one JSON value (channel ID, this client's ID and secret, refresh grant) to `gh secret set COVALENTA_YOUTUBE_OAUTH` over standard input.
The shared `YT_SK_*` secrets and every other channel's secrets are not read or written. Look for **Saved the channel-specific Actions
secret**. The temporary GitHub CLI login is signed out and removed when the session ends.

## 4. Verify

The helper starts the read-only [Covalenta channel verification](https://github.com/ramatladi/videosyndication/actions/workflows/covalenta-channel.yml);
it must confirm `UCDzutTIwngH6L7mmPuYSjPA` and `@CovalentaGlobal`. The next `Covalenta YouTube` run (10:20, 16:20, 22:20 UTC) then uploads
what is staged, through `covalenta/upload.py`. Afterwards, remove the Cloud Shell redirect URI from **Covalenta cloud publishing** if that
preview address is no longer used. Keep the client and its secret active: GitHub refreshes the grant with them.

[Google OAuth web server flow](https://developers.google.com/identity/protocols/oauth2/web-server) · [Cloud Shell web preview](https://cloud.google.com/shell/docs/using-web-preview) · [gh secret set](https://cli.github.com/manual/gh_secret_set)
