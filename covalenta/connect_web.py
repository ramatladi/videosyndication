"""Covalenta (@CovalentaGlobal): opt-in Cloud Shell registration WITHOUT any GitHub sign-in or token.

Same Google steps as connect.py (its own Web client, the private HTTPS web preview, PKCE, offline access, and proof by
refresh that the grant is exactly UCDzutTIwngH6L7mmPuYSjPA). Instead of writing the GitHub secret itself, it then offers
the verified registration once, on a short-lived private page of the same web preview, behind a copy button. The value
is never printed, logged, written to a file or placed in the page; the button fetches it once (same origin only) and
puts it straight on the clipboard. The person pastes it into GitHub's own New repository secret form as
COVALENTA_YOUTUBE_OAUTH. The shared upload app and other channels' secrets are never read or written."""
import getpass
from http import server as http_server
import os
import re
import secrets
import sys
import time
import warnings

from channel import Blocked, CHANNEL, HANDLE, NAME, require
import connect

NEW_SECRET = f"https://github.com/{connect.REPO}/settings/secrets/actions/new"
TTL = 300  # seconds the copy page stays available

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="referrer" content="no-referrer"><title>Covalenta: copy once</title>
<style nonce="{nonce}">body{{font:16px system-ui,sans-serif;max-width:38em;margin:3em auto;padding:0 1em;line-height:1.5}}
button{{font:inherit;padding:.6em 1.2em}}</style></head><body>
<h1>Covalenta registration</h1>
<p>Google confirmed access to {handle} ({channel}). The value is not shown here.</p>
<p><button id="copy" type="button">Copy registration</button></p>
<p id="status" role="status"></p>
<ol><li>Open GitHub's <b>New repository secret</b> form for {repo}.</li>
<li>Name: <b>{name}</b>. Paste into <b>Secret</b> and choose <b>Add secret</b>.</li>
<li>Close this tab, then copy any other text to clear the clipboard.</li></ol>
<p>This page works once and expires after five minutes.</p>
<script nonce="{nonce}">
document.getElementById("copy").addEventListener("click", async () => {{
  const button = document.getElementById("copy"), status = document.getElementById("status");
  button.disabled = true;
  const value = fetch(location.pathname + "/value", {{method: "POST", cache: "no-store", credentials: "same-origin",
                      headers: {{"X-Covalenta-Copy": "1"}}}})
    .then(r => {{ if (!r.ok) throw new Error("refused"); return r.text(); }})
    .then(t => new Blob([t], {{type: "text/plain"}}));
  try {{
    await navigator.clipboard.write([new ClipboardItem({{"text/plain": value}})]);
    status.textContent = "Copied. Paste it into GitHub now, then close this tab.";
  }} catch (e) {{
    status.textContent = "Not copied. This page works once; check the Cloud Shell terminal.";
  }}
}});
</script></body></html>
"""


def page(nonce):
    return PAGE.format(nonce=nonce, handle=HANDLE, channel=CHANNEL, repo=connect.REPO, name=NAME)


def handoff(base, bundle, port=connect.PORT, ttl=TTL, announce=print):
    """Serve the copy page until the value is fetched once or ttl passes. Returns 'copied' or 'expired'."""
    token = secrets.token_urlsafe(24)
    path = "/copy/" + token
    state = {"bundle": bundle, "done": False}
    deadline = time.monotonic() + ttl

    class Handler(http_server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, body, kind="text/plain; charset=utf-8", nonce=None):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            csp = "default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
            if nonce:
                csp += f"; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; connect-src 'self'"
            self.send_header("Content-Security-Policy", csp)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if state["done"] or time.monotonic() >= deadline or self.path != path:
                return self.send(404, "Not available.")
            nonce = secrets.token_urlsafe(16)
            self.send(200, page(nonce), "text/html; charset=utf-8", nonce)

        def do_POST(self):
            if state["done"] or time.monotonic() >= deadline or self.path != path + "/value":
                return self.send(404, "Not available.")
            same = (self.headers.get("X-Covalenta-Copy") == "1"
                    and self.headers.get("Origin") == base
                    and self.headers.get("Sec-Fetch-Site") == "same-origin")
            if not same:
                return self.send(403, "Refused.")
            value, state["bundle"], state["done"] = state["bundle"], None, True
            self.send(200, value)

    class Server(http_server.HTTPServer):
        def get_request(self):
            request, address = super().get_request()
            request.settimeout(3)
            return request, address

        def handle_error(self, *args):
            pass

    with Server(("127.0.0.1", port), Handler) as server:
        server.timeout = 1
        announce("\nOpen this private one-time page and choose Copy registration:")
        announce(base + path)
        announce(f"It works once and expires after {ttl // 60 or 1} minutes. Nothing is shown or saved here.")
        while not state["done"] and time.monotonic() < deadline:
            server.handle_request()
    copied = state["done"]
    state["bundle"] = None
    return "copied" if copied else "expired"


def main():
    base = connect.origin(os.environ.get("WEB_HOST", ""))
    require(sys.stdin.isatty(), "A private Cloud Shell terminal is required.")
    warnings.simplefilter("error", getpass.GetPassWarning)
    print("\nCovalenta | YouTube connection (copy to GitHub, no GitHub sign-in here)")
    print("Use the existing YouTube publishing project at https://console.cloud.google.com/auth/clients")
    print("Create a dedicated Web application client with this exact Authorized redirect URI")
    print(base + "/oauth/callback")
    print("Keep both values in this private terminal. Input is hidden.")
    cid = getpass.getpass("New Google client ID > ").strip()
    require(re.fullmatch(r"[0-9]+-[A-Za-z0-9_-]+\.apps\.googleusercontent\.com", cid), "Invalid client ID")
    secret = getpass.getpass("New Google client secret > ").strip()
    require(secret and len(secret) < 512, "Invalid client secret")
    bundle = connect.consent(base, cid, secret)
    del secret
    print("Google confirmed refresh, read and upload access to", HANDLE, CHANNEL)
    outcome = handoff(base, bundle)
    del bundle
    if outcome != "copied":
        raise Blocked("The copy page expired before it was used. Nothing was saved; run this helper again.")
    print("\nReleased once to the private copy page. Verify that Chrome confirms Copied, then add a repository secret:")
    print(NEW_SECRET)
    print(f"Name: {NAME}  (paste into Secret, then Add secret). Close the copy tab and clear the clipboard.")
    print("Then ask for the read-only Covalenta channel verification run.")


if __name__ == "__main__":
    try:
        main()
    except Blocked as exc:
        sys.exit(str(exc))
    except (KeyboardInterrupt, Exception):
        sys.exit("Connection interrupted. Nothing was saved by this helper.")
