# Authorize Everything You Want in the cloud

This one-time setup connects only [@EverythingYouWantGlobal](https://www.youtube.com/@EverythingYouWantGlobal) to GitHub Actions. It does not upload a video or require a computer to stay on. Use a private cloud browser. Keep secrets, approval codes and callback URLs with login parameters out of chat, commits and screenshots.

## 1. Open the private terminal

Sign into [Google Cloud Shell](https://shell.cloud.google.com/?show=terminal) with the account that manages the existing YouTube publishing project. Run this block in that terminal. It downloads only the two pinned setup modules and verifies both checksums.

```bash
(
  set -eu
  d=$(mktemp -d)
  trap 'rm -rf -- "$d"' EXIT
  cd "$d"
  base=https://raw.githubusercontent.com/ramatladi/videosyndication/e339d5c65a8293e5292847377e18c88c2b3824b1/everything
  for f in channel.py connect.py; do
    curl -qfsS --proto '=https' "$base/$f" -o "$f"
  done
  sha256sum --check <<'HASHES'
91dd329a5210803d60902b99fb21e8e7f0691ef65208309363c73d64147a28f2  channel.py
68f1e2c1887587233059f1225cad9493b5df9cc1e96c28853a23ed93e8f463fc  connect.py
HASHES
  python3 -EBs connect.py
)
```

## 2. Register the callback

Keep the terminal open. In [Google Auth Platform](https://console.cloud.google.com/auth/clients), select the existing project used for YouTube publishing. Verify that the YouTube Data API is enabled and the project supports lasting offline access and scheduled public uploads. A testing grant can expire even when the first check succeeds.

Reuse the dedicated **Everything You Want cloud publishing** web client if you already created it. For a first registration, choose **Create client** and **Web application**, then give it that name. Under **Authorized redirect URIs**, paste the exact HTTPS address ending in `/oauth/callback` printed in the terminal. Do not change the shared client or enable a new paid service. Enter the new client ID and secret only at the two hidden terminal prompts. A fresh Cloud Shell session may have a new preview hostname.

## 3. Approve the channel

Follow the GitHub CLI prompt as the owner of `ramatladi/videosyndication`. Approve access only in the official GitHub page. Open the private Cloud Shell preview link shown next. Complete Google consent within ten minutes. An expired link requires a fresh session from step 1. Select the Google account that manages Everything You Want, then select **Everything You Want** and approve YouTube read and upload access.

The helper requests offline access with PKCE and checks the returned grant by refreshing it. A different ID, a different handle or an ambiguous response stops setup. The helper sends one JSON value directly to GitHub CLI through standard input. The helper checks for an existing `EYW_YOUTUBE_OAUTH` repository secret and stops if one is already present. Otherwise it saves only this dedicated registration. Return to the terminal and look for **Saved the channel-specific Actions secret**. The Google approval page alone cannot confirm that GitHub received the registration. The temporary CLI configuration is removed after the session. No current credential for another channel is edited.

## 4. Verify

Check the newest [channel verification run](https://github.com/ramatladi/videosyndication/actions/workflows/eyw-channel.yml) after registration. It must confirm `UCbAutdaZ5GSTxrA8i8-ayTA` and `@EverythingYouWantGlobal`. If needed, use **Run workflow** on main. Remove the temporary Cloud Shell redirect URI from this dedicated client after verification if the preview address is no longer in use. Keep the client and its secret active for future refreshes.

A successful identity check does not prove the project can publish publicly. Verify processing, visibility, release time and public availability on the first genuine upload. A private-only result or an expired grant requires review. Do not publish a test copy.

[Google OAuth web server flow](https://developers.google.com/identity/protocols/oauth2/web-server) · [Private web preview](https://cloud.google.com/shell/docs/using-web-preview) · [GitHub Actions secret management](https://cli.github.com/manual/gh_secret_set)
