"""Opt-in Chrome-only registration (connect_web.py): one-time private copy page, no GitHub credentials.
Synthetic values, a local server on 127.0.0.1 and no Google or GitHub. Run:
    python3 -m unittest covalenta/test_web_copy.py
"""
import hashlib
import io
import json
import socket
import sys
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import channel  # noqa: E402
import connect  # noqa: E402
import connect_web  # noqa: E402

COV = 'UCDzutTIwngH6L7mmPuYSjPA'
BUNDLE = json.dumps({'channel_id': COV, 'client_id': '1-demo.apps.googleusercontent.com',
                     'client_secret': 'GOCSPX-demo-only', 'refresh_token': '1//demo-refresh'}, separators=(',', ':'))
SENSITIVE = ('GOCSPX-demo-only', '1//demo-refresh', BUNDLE)


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


class Live:
    """Runs handoff() in a thread and records what it announced."""
    def __init__(self, ttl=20):
        self.port = free_port()
        self.base = f'http://127.0.0.1:{self.port}'
        self.lines, self.result, self.ready = [], {}, threading.Event()

        def say(line):
            self.lines.append(line)
            if line.startswith(self.base):
                self.ready.set()
        self.thread = threading.Thread(target=lambda: self.result.setdefault(
            'outcome', connect_web.handoff(self.base, BUNDLE, port=self.port, ttl=ttl, announce=say)), daemon=True)
        self.thread.start()
        assert self.ready.wait(5), 'copy page did not start'
        self.page = next(l for l in self.lines if l.startswith(self.base))

    def call(self, path, method='GET', headers=None):
        req = urllib.request.Request(self.base + path, method=method, headers=headers or {},
                                     data=b'' if method == 'POST' else None)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, dict(r.headers), r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read().decode()

    def finish(self):
        self.thread.join(25)
        return self.result.get('outcome')


GOOD = {'X-Covalenta-Copy': '1', 'Sec-Fetch-Site': 'same-origin'}


class CopyPage(unittest.TestCase):
    def test_page_never_contains_the_value_and_loads_nothing_external(self):
        live = Live()
        path = live.page[len(live.base):]
        code, headers, body = live.call(path)
        self.assertEqual(code, 200)
        for s in SENSITIVE:
            self.assertNotIn(s, body)
        self.assertNotIn(' src=', body)
        self.assertNotIn('http', body.lower())                    # no third-party script, style, font or link
        csp = headers['Content-Security-Policy']
        self.assertIn("default-src 'none'", csp)
        self.assertIn("connect-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertEqual(headers['Referrer-Policy'], 'no-referrer')
        self.assertEqual(live.call(path + '/value', 'POST', GOOD | {'Origin': live.base})[2], BUNDLE)
        self.assertEqual(live.finish(), 'copied')

    def test_value_is_released_once_then_the_page_closes(self):
        live = Live()
        path = live.page[len(live.base):]
        code, headers, body = live.call(path + '/value', 'POST', GOOD | {'Origin': live.base})
        self.assertEqual((code, body, headers['Cache-Control']), (200, BUNDLE, 'no-store'))
        self.assertEqual(live.finish(), 'copied')
        with self.assertRaises(OSError):                           # server is gone: no second copy
            live.call(path + '/value', 'POST', GOOD | {'Origin': live.base})
        for line in live.lines:
            for s in SENSITIVE:
                self.assertNotIn(s, line)

    def test_cross_site_or_scripted_requests_get_nothing_and_do_not_use_up_the_page(self):
        live = Live()
        path = live.page[len(live.base):]
        refused = [
            live.call(path + '/value', 'POST', {}),
            live.call(path + '/value', 'POST', GOOD), # no Origin: fail closed
            live.call(path + '/value', 'POST', {'X-Covalenta-Copy': '1', 'Origin': live.base}), # no fetch metadata
            live.call(path + '/value?extra=yes', 'POST', GOOD | {'Origin': live.base}),                                         # no custom header
            live.call(path + '/value', 'POST', {'X-Covalenta-Copy': '1', 'Origin': 'https://evil.example'}),
            live.call(path + '/value', 'POST', {'X-Covalenta-Copy': '1', 'Sec-Fetch-Site': 'cross-site'}),
            live.call(path + '/value', 'GET', GOOD),                                       # value only by POST
            live.call('/copy/guess/value', 'POST', GOOD | {'Origin': live.base}),                                  # wrong token
            live.call('/copy/guess', 'GET'),
        ]
        self.assertEqual([r[0] for r in refused], [403, 403, 403, 404, 403, 403, 404, 404, 404])
        for _, _, body in refused:
            for s in SENSITIVE:
                self.assertNotIn(s, body)
        self.assertEqual(live.call(path + '/value', 'POST', GOOD | {'Origin': live.base})[2], BUNDLE)
        self.assertEqual(live.finish(), 'copied')

    def test_unused_page_expires_and_releases_nothing(self):
        live = Live(ttl=2)
        self.assertEqual(live.finish(), 'expired')


class Helper(unittest.TestCase):
    def run_main(self, consent):
        out = io.StringIO()
        secret_inputs = iter(['1-demo.apps.googleusercontent.com', 'GOCSPX-demo-only'])
        with patch.dict('os.environ', {'WEB_HOST': 'cs-1-default.cs-x.cloudshell.dev'}), \
                patch.object(sys.stdin, 'isatty', return_value=True), \
                patch.object(connect_web.getpass, 'getpass', side_effect=lambda _: next(secret_inputs)), \
                patch.object(connect, 'consent', side_effect=consent) as granted, \
                patch.object(connect, 'github', side_effect=AssertionError('no GitHub sign-in')), \
                patch.object(connect, 'register', side_effect=AssertionError('no GitHub write')), \
                patch('subprocess.run', side_effect=AssertionError('no commands')), \
                patch.object(connect_web, 'handoff', return_value='copied') as handoff, \
                redirect_stdout(out):
            try:
                connect_web.main()
                err = None
            except channel.Blocked as exc:
                err = exc
        return out.getvalue(), granted, handoff, err

    def test_no_github_credentials_and_the_value_is_never_printed(self):
        out, granted, handoff, err = self.run_main(lambda *a: BUNDLE)
        self.assertIsNone(err)
        base = 'https://8080-cs-1-default.cs-x.cloudshell.dev'
        granted.assert_called_once_with(base, '1-demo.apps.googleusercontent.com', 'GOCSPX-demo-only')
        handoff.assert_called_once_with(base, BUNDLE)
        self.assertIn(base + '/oauth/callback', out)
        self.assertIn('https://github.com/ramatladi/videosyndication/settings/secrets/actions/new', out)
        self.assertIn('COVALENTA_YOUTUBE_OAUTH', out)
        for s in SENSITIVE:
            self.assertNotIn(s, out)

    def test_a_grant_that_is_not_exactly_covalenta_offers_nothing_to_copy(self):
        def wrong(*a):
            raise channel.Blocked('Google authenticated a different channel. No secret written.')
        out, _, handoff, err = self.run_main(wrong)
        self.assertIsInstance(err, channel.Blocked)
        handoff.assert_not_called()

    def test_refuses_outside_cloud_shell(self):
        with patch.dict('os.environ', {'WEB_HOST': 'evil.example.com'}), self.assertRaises(channel.Blocked):
            connect_web.main()


class Pinned(unittest.TestCase):
    def test_existing_connector_files_are_unchanged(self):
        want = {'channel.py': '679c6897d7e5e215508b6614dd1f5b4ffecbb60959928a1816c7fb32b62b80bc',
                'connect.py': '6fe41eb8a2dae85d165e54ee711256fe8659110cc1a612e0ce00d5a48938453a'}
        for f, h in want.items():
            self.assertEqual(hashlib.sha256((HERE / f).read_bytes()).hexdigest(), h, f)

    def test_helper_has_no_github_or_file_writes(self):
        src = (HERE / 'connect_web.py').read_text()
        for banned in ('gh ', '"gh"', 'subprocess', 'open(', 'write_text', 'GITHUB_TOKEN', 'YT_SK_'):
            self.assertNotIn(banned, src, banned)


if __name__ == '__main__':
    unittest.main()
