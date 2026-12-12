import json
import io
from contextlib import redirect_stdout
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import sk
import yt_auth
import yt_publish


class ChannelRules(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(io.StringIO()))

    def test_two_matching_registrations_without_changing_shared_client(self):
        with patch.object(yt_auth, 'client', return_value=('test', 'mock', 'localhost')), \
                patch.object(yt_auth, 'sign_in', return_value=('fixture', 'fake_id')), \
                patch.object(yt_auth, 'gh_secret') as saved, patch.object(yt_auth, 'confirm_registration', return_value=True):
            yt_auth.main(['fixture.json', 'HIPHOPRNB', 'EVERYTHING'])
            self.assertEqual([call.args[0] for call in saved.call_args_list], [
                'YT_SK_REFRESH_HIPHOPRNB', 'YT_SK_CHANNEL_HIPHOPRNB',
                'YT_SK_REFRESH_EVERYTHING', 'YT_SK_CHANNEL_EVERYTHING'])

    def test_legacy_music_only_in_correct_series(self):
        item = {'handle': '@AmericanHipHopandRB', 'standard': '4k', 'slug': 'ahr-mtr069'}
        canonical = yt_publish.manifest_item('hiphoprnb', item)
        self.assertEqual(canonical['handle'], '@AmericanHipHopAndRandB')
        self.assertEqual(yt_publish.CHANNELS[canonical['handle']]['key'], 'HIPHOPRNB')
        self.assertNotIn(item['handle'], yt_auth.CHANNELS)
        self.assertIsNone(yt_publish.manifest_item('hiphoprnb', dict(item, standard='old')))
        self.assertIsNone(yt_publish.manifest_item('hiphoprnb', dict(item, handle='@unrelated')))
        self.assertEqual(yt_publish.manifest_item('veritas', item), item)

    def test_confirmation_requires_the_right_pair_and_existing_app(self):
        names = ['YT_SK_CLIENT_ID', 'YT_SK_CLIENT_SECRET', 'YT_SK_REFRESH_HIPHOPRNB',
                 'YT_SK_CHANNEL_HIPHOPRNB']
        response = Mock(returncode=0, stdout=json.dumps([{'name': n} for n in names]))
        with patch.object(yt_auth.subprocess, 'run', return_value=response) as call, patch.object(yt_auth.time, 'sleep'):
            self.assertTrue(yt_auth.confirm_registration('HIPHOPRNB'))
            self.assertFalse(yt_auth.confirm_registration('EVERYTHING'))
            self.assertEqual(call.call_args.args[0][-2:], ['--json', 'name'])
            response.returncode = 1
            self.assertFalse(yt_auth.confirm_registration('HIPHOPRNB'))

    @patch.object(yt_auth, 'confirm_registration', return_value=True)
    def test_selected_channel_does_not_overwrite_shared_client(self, confirm):
        with patch.object(yt_auth, 'client', return_value=('test', 'mock', 'localhost')), \
                patch.object(yt_auth, 'sign_in', return_value=('fixture', 'fake_id')) as signin, \
                patch.object(yt_auth, 'gh_secret') as store:
            yt_auth.main(['fixture.json', 'HIPHOPRNB'])
            self.assertEqual(signin.call_args.args[-1], '@AmericanHipHopAndRandB')
            self.assertEqual([c.args[0] for c in store.call_args_list],
                             ['YT_SK_REFRESH_HIPHOPRNB', 'YT_SK_CHANNEL_HIPHOPRNB'])

    def test_explicit_auth_only_does_not_enable_a_publisher(self):
        handle = '@EverythingYouWantGlobal'
        self.assertNotIn(handle, yt_publish.CHANNELS)
        self.assertNotIn(handle, yt_auth.CHANNELS)
        with patch.object(yt_auth, 'client', return_value=('test', 'mock', 'localhost')), \
                patch.object(yt_auth, 'sign_in', return_value=None) as sign_in, \
                patch.object(yt_auth, 'gh_secret') as save:
            with self.assertRaises(SystemExit):
                yt_auth.main(['fixture.json', 'EVERYTHING'])
            self.assertEqual(sign_in.call_args.args[-1], handle)
            save.assert_not_called()

    def test_does_not_report_success_when_actions_has_no_registration(self):
        with patch.object(yt_auth, 'client', return_value=('test', 'mock', 'localhost')), \
                patch.object(yt_auth, 'sign_in', return_value=('fixture', 'fake_id')), \
                patch.object(yt_auth, 'gh_secret'), patch.object(yt_auth, 'confirm_registration', return_value=False):
            with self.assertRaises(SystemExit):
                yt_auth.main(['fixture.json', 'HIPHOPRNB', 'EVERYTHING'])

    def test_two_slots_per_channel_and_expired_days(self):
        self.assertEqual(len(sk.CH), 6)
        self.assertEqual(sk.SHORT_SLOTS, ['12:00'])
        self.assertEqual(sk.VIDEO_SLOTS, ['18:00'])
        day = '2026-12-13'
        for slot, kind, allow in [('12:00', 'short', True), ('18:00', 'regular', True),
                                  ('18:00', 'video', True), ('20:00', 'short', False),
                                  ('12:00', 'video', False), ('18:00', 'short', False)]:
            item = {'slot_sast': day + ' ' + slot, 'format': kind}
            self.assertEqual(yt_publish.allowed_slot('skincare-daily', item, day, day), allow)
            self.assertFalse(yt_publish.allowed_slot('skincare-daily', item, day, '2026-12-14'))
            self.assertTrue(yt_publish.allowed_slot('veritas', item, day, day))

    def test_twelve_unique_scheduled_products(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(sk, 'WORK', temp), \
                patch.object(sk, 'eligible', return_value=True), patch.object(sk, 'desk_fit', return_value=1), \
                patch.object(sk, 'history', return_value=[]):
            path = Path(temp) / 'catalog.json'
            products = [{'title': f'Product {i}', 'handle': str(i), 'images': [],
                         'variants': [{'title': str(i), 'sku': str(i), 'available': True, 'id': i}]}
                        for i in range(14)]
            path.write_text(json.dumps({'products': products}))
            rows = sk.plan('2026-12-13', str(path), temp)
            self.assertEqual(len(rows), 12)
            self.assertEqual(len({r['sku'] for r in rows}), 12)
            for channel in sk.CH:
                self.assertEqual([(r['slot'], r['format']) for r in rows if r['domain'] == channel],
                                 [('12:00', 'short'), ('18:00', 'video')])
