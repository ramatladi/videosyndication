# Authorize Covalenta in the cloud, without a GitHub sign-in

An opt-in alternative to `covalenta/CONNECT.md` for [@CovalentaGlobal](https://www.youtube.com/@CovalentaGlobal) (`UCDzutTIwngH6L7mmPuYSjPA`).
The Google steps are identical (its own Web client in `globalnewsflix-video`, the private Cloud Shell web preview, PKCE, offline access,
proof that the grant is exactly this channel). The difference: nothing signs into GitHub and no GitHub token is created. The verified
registration is offered once, behind a copy button on a private page of the same web preview, and you paste it into GitHub's own
**New repository secret** form. Only a browser is needed; uploads then run on GitHub's runners. Keep secrets, approval codes and the
copy page out of chat, screenshots and screen-sharing, and do not let an assistant view the Create dialog, the copy page or the
GitHub secret form while a value is on screen.

## 1. Start the helper in Cloud Shell

Open [Google Cloud Shell](https://shell.cloud.google.com/?show=terminal) as the account that manages `globalnewsflix-video`. Cloud Shell
may offer to authorize its own API access; this helper does not need it. Run (it verifies all three checksums first):

```bash
(
  set -eu
  d=$(mktemp -d)
  trap 'rm -rf -- "$d"' EXIT
  cd "$d"
  base=https://raw.githubusercontent.com/ramatladi/videosyndication/84eb06ddebfd9b9bf45ee8f1bd594a4b0b2ee99c/covalenta
  for f in channel.py connect.py connect_web.py; do
    curl -qfsS --proto '=https' "$base/$f" -o "$f"
  done
  sha256sum --check <<'HASHES'
679c6897d7e5e215508b6614dd1f5b4ffecbb60959928a1816c7fb32b62b80bc  channel.py
6fe41eb8a2dae85d165e54ee711256fe8659110cc1a612e0ce00d5a48938453a  connect.py
dfe9bc16604e231ef1880493fab9d97d0c3e688cec4f28bae14adbf81128e9a3  connect_web.py
HASHES
  python3 -EBs connect_web.py
)
```

The pinned commit contains the exact three reviewed helper files with these checksums.

## 2. Create the Web client

In [Google Auth Platform → Clients](https://console.cloud.google.com/auth/clients?project=globalnewsflix-video) choose **Create client**,
**Web application**, name **Covalenta cloud publishing**, and add the exact redirect URI the terminal printed (ending `/oauth/callback`).
Choose **Create**, then paste the client ID and secret only into the two hidden terminal prompts. Change no other client.

## 3. Approve the channel

Open the private sign-in link from the terminal within ten minutes, choose the account that manages Covalenta, then
**Covalenta (@CovalentaGlobal)**, and approve. A different channel stops the helper with nothing offered.

## 4. Copy once, paste into GitHub

The terminal prints a private one-time link on the same `cloudshell.dev` preview. Open it in the same Chrome and choose
**Copy registration**. The page never shows the value; it fetches it once, same-origin only, straight to the clipboard, and the
server stops after one release or five minutes; the browser tab must be closed manually. Then open
[New repository secret](https://github.com/ramatladi/videosyndication/settings/secrets/actions/new), name it **COVALENTA_YOUTUBE_OAUTH**,
paste into **Secret**, and choose **Add secret**. Do not overwrite an existing secret: first verify its status. Close the copy tab and copy any other text to clear the clipboard. The copy requires Chrome’s matching Origin and fetch metadata; if the preview strips either, the helper fails closed. If the page expired or
the copy failed, nothing was saved: run the helper again (the Web client can be reused).

## 5. Verify

Run the read-only [Covalenta channel verification](https://github.com/ramatladi/videosyndication/actions/workflows/covalenta-channel.yml)
(Run workflow, main). It must confirm `UCDzutTIwngH6L7mmPuYSjPA` and `@CovalentaGlobal`. The next `Covalenta YouTube` run
(10:20, 16:20, 22:20 UTC) uploads what is staged. Afterwards remove the Cloud Shell redirect URI from the client if unused; keep the client.
