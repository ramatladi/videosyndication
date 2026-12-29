"""Covalenta (@CovalentaGlobal): one-time registration in Google Cloud Shell. This process never accesses a video file.
Mirrors the Everything You Want connector with Covalenta's channel, its own Web client and the COVALENTA_YOUTUBE_OAUTH
secret. The shared upload app (YT_SK_CLIENT_ID / YT_SK_CLIENT_SECRET) and other channels' secrets are never read or written."""
import base64
import getpass
import hashlib
from http import server as http_server
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse as url
import warnings
from channel import Blocked, CHANNEL, EXPECTED, HANDLE, NAME, authorize, http, require

REPO = "ramatladi/videosyndication"
PORT = 8080


def origin(host):
    require(re.fullmatch(r"[a-z0-9][a-z0-9.-]*\.cloudshell\.dev", host) and ".." not in host,
            "Use the terminal at shell.cloud.google.com with web preview available.")
    return f"https://{PORT}-{host}"


def link(cid, redirect, state, verifier):
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return "https://accounts.google.com/o/oauth2/v2/auth?" + url.urlencode(dict(
        client_id=cid, redirect_uri=redirect, response_type="code", scope=" ".join(sorted(EXPECTED)),
        state=state, access_type="offline", prompt="select_account consent",
        code_challenge=challenge,code_challenge_method="S256"))


def exchange(cid, secret, redirect, code, verifier):
    data = url.urlencode(dict(grant_type="authorization_code",client_id=cid,client_secret=secret,
                             redirect_uri=redirect,code=code,code_verifier=verifier)).encode()
    status,_,raw = http("POST","https://oauth2.googleapis.com/token",
                        {"Content-Type":"application/x-www-form-urlencoded"},data)
    require(status==200,"Google did not accept the exchange. Check the Web client and callback.")
    token = json.loads(raw)
    require(token.get("refresh_token"),"Google did not issue offline access.")
    bundle = json.dumps(dict(channel_id=CHANNEL,client_id=cid,client_secret=secret,
                             refresh_token=token["refresh_token"]),separators=(",",":"))
    # Prove the refresh grant really works for this channel before writing any secret.
    authorize({NAME:bundle})
    return bundle


def consent(base, cid, secret):
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    redirect = base + "/oauth/callback"
    start = "/start/" + secrets.token_urlsafe(18)
    destination = link(cid,redirect,state,verifier)
    result = {}

    class Handler(http_server.BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def reply(self,code,message,target=None):
            self.send_response(code)
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Type","text/plain; charset=utf-8")
            self.send_header("Content-Security-Policy","default-src 'none'; frame-ancestors 'none'")
            if target:
                self.send_header("Location",target)
            self.end_headers()
            self.wfile.write(message.encode())

        def do_GET(self):
            u = url.urlsplit(self.path)
            if u.path == start:
                return self.reply(303,"Opening Google.",destination)
            q = url.parse_qs(u.query)
            if (u.path!="/oauth/callback" or len(q.get("state",[]))!=1
                    or not secrets.compare_digest(q["state"][0].encode(),state.encode())):
                return self.reply(400,"Invalid or expired request.")
            result["code"] = q["code"][0] if len(q.get("code",[]))==1 and "error" not in q else ""
            self.reply(200,"Return to the Google Cloud Shell terminal for verification. Close this tab.")

    class Server(http_server.HTTPServer):
        def handle_error(self,*args):
            pass

    with Server(("127.0.0.1",PORT),Handler) as server:
        server.timeout = 2
        print(f"\nOpen the private sign-in link below and choose Covalenta ({HANDLE}).")
        print(base+start,flush=True)
        print("Complete Google consent within 10 minutes. Check this terminal for confirmation.",flush=True)
        deadline = time.monotonic()+600
        while not result and time.monotonic() < deadline:
            server.handle_request()
    require(result.get("code"),"Consent expired or was declined. No changes made.")
    return exchange(cid,secret,redirect,result["code"],verifier)


def github(temp):
    exe = shutil.which("gh")
    if not exe:
        print("Using the distribution's GitHub CLI package in temporary storage.")
        subprocess.run(["apt-get","download","gh"],cwd=temp,check=True,capture_output=True)
        pkg, = Path(temp).glob("gh_*.deb")
        subprocess.run(["dpkg-deb","-x",str(pkg),temp],check=True,capture_output=True)
        exe = temp+"/usr/bin/gh"
    env = dict(PATH=os.environ["PATH"],HOME=temp,GH_CONFIG_DIR=temp+"/gh",
               GH_HOST="github.com",GH_NO_UPDATE_NOTIFIER="1",GH_NO_EXTENSION_UPDATE_NOTIFIER="1",
               GIT_CONFIG_GLOBAL="/dev/null",LANG="C.UTF-8",TERM=os.getenv("TERM","xterm"))
    def run(*args, data=None, interactive=False):
        result = subprocess.run([exe,*args],env=env,cwd=temp,input=data,capture_output=not interactive)
        require(result.returncode==0,"GitHub did not complete the requested step. Check repository access.")
        return result.stdout
    return run


def register(run,bundle):
    existing = run("api",f"repos/{REPO}/actions/secrets?per_page=100","--paginate",
                   "--jq",f'.secrets[] | select(.name == "{NAME}") | .name')
    require(not existing.strip(), "A dedicated registration already exists. Verify it without replacing it.")
    run("secret","set",NAME,"--repo",REPO,data=bundle.encode())
    print("Saved the channel-specific Actions secret. Shared application settings are unchanged.")
    run("api",f"repos/{REPO}/actions/secrets/{NAME}","--jq",".name")
    run("workflow","run","covalenta-channel.yml","--ref","main","--repo",REPO)
    print("Check the new verification run at https://github.com/"+REPO+"/actions/workflows/covalenta-channel.yml")


def main():
    base = origin(os.environ.get("WEB_HOST",""))
    require(sys.stdin.isatty(),"A private Cloud Shell terminal is required.")
    warnings.simplefilter("error",getpass.GetPassWarning)
    print("\nCovalenta | YouTube connection")
    print("Use the existing YouTube publishing project at https://console.cloud.google.com/auth/clients")
    print("Create a dedicated Web application client with this exact Authorized redirect URI")
    print(base+"/oauth/callback")
    print("Keep both values in this private terminal. Input is hidden.")
    cid = getpass.getpass("New Google client ID > ").strip()
    require(re.fullmatch(r"[0-9]+-[A-Za-z0-9_-]+\.apps\.googleusercontent\.com",cid),"Invalid client ID")
    secret = getpass.getpass("New Google client secret > ").strip()
    require(secret and len(secret)<512,"Invalid client secret")
    with tempfile.TemporaryDirectory(prefix="covalenta-") as temp:
        run = github(temp)
        print("Sign into GitHub as ramatladi in this cloud session to save one Actions secret.")
        run("auth","login","--hostname","github.com","--git-protocol","https","--web",interactive=True)
        try:
            require(run("api","user","--jq",".login").strip().lower() == b"ramatladi",
                    "Sign in with the repository owner. No secret written.")
            run("api",f"repos/{REPO}/actions/secrets?per_page=1","--jq",".total_count")
            bundle = consent(base,cid,secret)
            print("Google confirmed refresh, read and upload access to",HANDLE,CHANNEL)
            register(run,bundle)
        finally:
            try:
                run("auth","logout","--hostname","github.com")
            except Blocked:
                pass


if __name__ == "__main__":
    try:
        main()
    except Blocked as exc:
        sys.exit(str(exc))
    except (KeyboardInterrupt,Exception):
        sys.exit("Connection interrupted. Check the last confirmed step and the verification workflow.")
