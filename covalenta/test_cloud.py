"""Covalenta's cloud-only registration and upload hand-off. Synthetic values only: no network, no Google, no GitHub.

    python3 -m unittest covalenta/test_cloud.py
"""
import json
import os
import subprocess
import sys
import tempfile
import datetime as dt
import unittest
import urllib.parse as url
from pathlib import Path
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import channel  # noqa: E402
import connect  # noqa: E402
import upload  # noqa: E402

COV = 'UCDzutTIwngH6L7mmPuYSjPA'
GOOD = json.dumps({'channel_id': COV, 'client_id': '1-demo.apps.googleusercontent.com',
                   'client_secret': 'demo-secret', 'refresh_token': 'demo-refresh'})


class Identity(unittest.TestCase):
    def test_exact_channel_and_secret_name(self):
        self.assertEqual((channel.CHANNEL, channel.HANDLE, channel.NAME),
                         (COV, '@CovalentaGlobal', 'COVALENTA_YOUTUBE_OAUTH'))
        self.assertEqual(channel.EXPECTED, {'https://www.googleapis.com/auth/youtube.upload',
                                            'https://www.googleapis.com/auth/youtube.readonly'})

    def test_registration_must_name_covalenta_and_be_complete(self):
        self.assertEqual(channel.credentials({'COVALENTA_YOUTUBE_OAUTH': GOOD}),
                         ['1-demo.apps.googleusercontent.com', 'demo-secret', 'demo-refresh'])
        other = json.loads(GOOD) | {'channel_id': 'UCbAutdaZ5GSTxrA8i8-ayTA'}    # Everything You Want's channel
        for bad in (json.dumps(other), json.dumps(json.loads(GOOD) | {'refresh_token': ''}), '{not json', '[]'):
            with self.assertRaises(channel.Blocked):
                channel.credentials({'COVALENTA_YOUTUBE_OAUTH': bad})

    def test_shared_app_fallback_still_checks_the_channel(self):
        shared = {'YT_SK_CLIENT_ID': 'c', 'YT_SK_CLIENT_SECRET': 's', 'YT_SK_REFRESH_COVALENTA': 'r'}
        self.assertEqual(channel.credentials(shared | {'YT_SK_CHANNEL_COVALENTA': COV}), ['c', 's', 'r'])
        with self.assertRaises(channel.Blocked):
            channel.credentials(shared | {'YT_SK_CHANNEL_COVALENTA': 'UCother'})
        with self.assertRaises(channel.Blocked):
            channel.credentials({'YT_SK_CLIENT_ID': 'c', 'YT_SK_CLIENT_SECRET': 's'})

    def test_google_must_authenticate_exactly_covalenta(self):
        def reply(handle, cid=COV, n=1):
            body = {'items': [{'id': cid, 'snippet': {'customUrl': handle},
                               'contentDetails': {'relatedPlaylists': {'uploads': 'UU1'}}}] * n}
            return (200, {}, json.dumps(body).encode())
        with patch.object(channel, 'http', return_value=reply('@covalentaglobal')):
            self.assertEqual(channel.identity('t'), 'UU1')
        for wrong in (reply('@EverythingYouWantGlobal'), reply('@CovalentaGlobal', cid='UCother'), reply('@CovalentaGlobal', n=2)):
            with patch.object(channel, 'http', return_value=wrong), self.assertRaises(channel.Blocked):
                channel.identity('t')


class Registration(unittest.TestCase):
    def test_cloud_shell_origin_only(self):
        self.assertEqual(connect.origin('abc.eu.cloudshell.dev'), 'https://8080-abc.eu.cloudshell.dev')
        for host in ('localhost', 'cloudshell.dev.evil.org', 'bad/path.cloudshell.dev', '', 'a..b.cloudshell.dev'):
            with self.assertRaises(channel.Blocked):
                connect.origin(host)

    def test_consent_link_has_state_pkce_offline_and_two_scopes_only(self):
        q = url.parse_qs(url.urlsplit(connect.link('cid', 'https://x.invalid/oauth/callback', 'nonce', 'v' * 64)).query)
        self.assertEqual((q['state'], q['code_challenge_method'], q['access_type']), (['nonce'], ['S256'], ['offline']))
        self.assertEqual(set(q['scope'][0].split()), channel.EXPECTED)
        self.assertNotIn('client_secret', q)

    def test_grant_is_proven_for_covalenta_before_anything_is_stored(self):
        with patch.object(connect, 'http', return_value=(200, {}, b'{"refresh_token":"demo"}')), \
             patch.object(connect, 'authorize', side_effect=channel.Blocked('Google authenticated a different channel')):
            with self.assertRaises(channel.Blocked):
                connect.exchange('id', 'secret', 'redirect', 'code', 'verifier')
        for reply in ((200, {}, b'{}'), (400, {}, b'')):
            with patch.object(connect, 'http', return_value=reply), self.assertRaises(channel.Blocked):
                connect.exchange('id', 'secret', 'redirect', 'code', 'verifier')

    def test_writes_only_covalentas_secret_over_stdin_then_starts_the_check(self):
        gh = Mock(return_value=b'')
        with patch.object(connect, 'http', return_value=(200, {}, b'{"refresh_token":"demo"}')), \
             patch.object(connect, 'authorize') as auth, patch('builtins.print'):
            bundle = connect.exchange('id', 'secret', 'redirect', 'code', 'verifier')
            auth.assert_called_once_with({'COVALENTA_YOUTUBE_OAUTH': bundle})
            self.assertEqual(json.loads(bundle)['channel_id'], COV)
            connect.register(gh, bundle)
        writes = [c for c in gh.call_args_list if c.args[:2] == ('secret', 'set')]
        self.assertEqual([c.args for c in writes], [('secret', 'set', 'COVALENTA_YOUTUBE_OAUTH', '--repo', connect.REPO)])
        self.assertEqual(writes[0].kwargs['data'], bundle.encode())
        self.assertFalse(any('YT_SK_' in ' '.join(map(str, c.args)) for c in gh.call_args_list))   # shared app untouched
        self.assertNotIn(bundle, ' '.join(' '.join(map(str, c.args)) for c in gh.call_args_list))  # never on a command line
        self.assertEqual(gh.call_args_list[-1].args[:3], ('workflow', 'run', 'covalenta-channel.yml'))

    def test_never_replaces_an_existing_registration(self):
        gh = Mock(return_value=b'COVALENTA_YOUTUBE_OAUTH\n')
        with self.assertRaisesRegex(channel.Blocked, 'already exists'):
            connect.register(gh, 'not-a-credential')
        self.assertEqual(gh.call_count, 1)

    def test_consent_timeout_stores_nothing(self):
        with patch.object(connect, 'PORT', 0), patch('builtins.print'), \
             patch.object(connect.time, 'monotonic', side_effect=[0, 601]), patch.object(connect, 'exchange') as exchange:
            with self.assertRaisesRegex(channel.Blocked, 'Consent expired'):
                connect.consent('https://example.invalid', 'demo', 'demo')
            exchange.assert_not_called()


class Upload(unittest.TestCase):
    SHARED = {'YT_SK_CLIENT_ID': 'shared-id', 'YT_SK_CLIENT_SECRET': 'shared-secret',
              'YT_SK_REFRESH_MIDRAND': 'other-channel', 'PATH': '/usr/bin'}

    def test_registration_feeds_the_publisher_for_this_run_only(self):
        env, values = upload.environment(self.SHARED | {'COVALENTA_YOUTUBE_OAUTH': GOOD})
        self.assertEqual((env['YT_SK_CLIENT_ID'], env['YT_SK_CLIENT_SECRET'], env['YT_SK_REFRESH_COVALENTA'],
                          env['YT_SK_CHANNEL_COVALENTA']), ('1-demo.apps.googleusercontent.com', 'demo-secret', 'demo-refresh', COV))
        self.assertEqual(env['YT_SK_REFRESH_MIDRAND'], 'other-channel')   # other channels' values untouched
        self.assertNotIn('COVALENTA_YOUTUBE_OAUTH', env)                   # the bundle itself never reaches the publisher
        self.assertEqual(sorted(values), sorted(['1-demo.apps.googleusercontent.com', 'demo-secret', 'demo-refresh']))
        self.assertEqual(self.SHARED['YT_SK_CLIENT_ID'], 'shared-id')     # caller's environment not modified

    def test_without_registration_the_shared_app_route_is_unchanged(self):
        env, values = upload.environment(self.SHARED | {'COVALENTA_YOUTUBE_OAUTH': '  '})
        self.assertEqual(env, self.SHARED)
        self.assertEqual(values, [])

    def test_a_wrong_registration_uploads_nothing(self):
        bad = json.dumps(json.loads(GOOD) | {'channel_id': 'UCother'})
        with patch.dict(os.environ, {'COVALENTA_YOUTUBE_OAUTH': bad}), patch.object(upload.subprocess, 'run') as run:
            with self.assertRaises(SystemExit) as stop:
                upload.main(['media'])
        run.assert_not_called()
        self.assertIn('Nothing uploaded', str(stop.exception))
        self.assertNotIn('demo-secret', str(stop.exception))

    def test_values_are_masked_in_actions_and_arguments_pass_through(self):
        with patch.dict(os.environ, {'COVALENTA_YOUTUBE_OAUTH': GOOD, 'GITHUB_ACTIONS': 'true'}), \
             patch.object(upload.subprocess, 'run', return_value=Mock(returncode=0)) as run, patch('builtins.print') as out:
            self.assertEqual(upload.main(['media', '--dirs', 'covalenta']), 0)
        masks = [c.args[0] for c in out.call_args_list]
        self.assertEqual(sorted(masks), sorted(f'::add-mask::{v}' for v in ('1-demo.apps.googleusercontent.com', 'demo-secret', 'demo-refresh')))
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[1:], [str(upload.PUBLISHER), 'media', '--dirs', 'covalenta'])
        self.assertTrue(upload.PUBLISHER.is_file())


class Workflows(unittest.TestCase):
    ROOT = HERE.parent / '.github' / 'workflows'

    def test_daily_run_hands_the_registration_to_the_wrapper(self):
        y = (self.ROOT / 'covalenta.yml').read_text()
        before, publish = y.split('  publish:', 1)
        self.assertNotIn('id-token: write', before)
        self.assertIn('id-token: write', publish)
        self.assertIn('python covalenta/upload.py --cloud-broker media --max-uploads 4 --dirs covalenta', publish)
        self.assertIn('covalenta/stage.py --waiting --cloud-broker media', publish)
        self.assertNotIn('YT_SK_CLIENT_SECRET:', y)
        self.assertNotIn('python skincare-daily/yt_publish.py', y)
        self.assertIn('covalenta/test_cloud.py', y)

    def test_identity_check_is_read_only(self):
        y = (self.ROOT / 'covalenta-channel.yml').read_text()
        self.assertIn('python3 -I covalenta/channel.py', y)
        self.assertIn('contents: read', y)
        self.assertNotIn('write', y)
        self.assertNotIn('upload.py', y)
        self.assertNotIn('yt_publish', y)


class Waiting(unittest.TestCase):
    def test_dedicated_registration_counts_as_signed_in(self):
        day = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)).date().isoformat()
        with tempfile.TemporaryDirectory() as media:
            folder = Path(media) / 'covalenta' / day; folder.mkdir(parents=True)
            (folder / 'manifest.json').write_text(json.dumps({'items': [{'slug': 'x', 'status': 'ready'}]}))
            (folder / 'receipt-ledger.json').write_text(json.dumps({'items': [{'manifest_slug': 'x'}]}))
            env = {k: v for k, v in os.environ.items() if not k.startswith('YT_SK_')}
            for token, code, out in ((GOOD, 0, 'true'), ('', 1, '')):
                run = subprocess.run([sys.executable, str(HERE / 'stage.py'), '--waiting', media], capture_output=True,
                                     text=True, env=env | {'COVALENTA_YOUTUBE_OAUTH': token})
                self.assertEqual((run.returncode, run.stdout.strip()), (code, out))
            self.assertIn('covalenta/CONNECT.md', run.stderr)


if __name__ == '__main__':
    unittest.main()
