import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import broker
import channel

ENV = {'ACTIONS_ID_TOKEN_REQUEST_URL':'https://pipelines.actions.githubusercontent.com/request?x=1',
       'ACTIONS_ID_TOKEN_REQUEST_TOKEN':'test-issuer-credential'}
ASSERTION = 'mock.assertion.signature'
TOKEN = 'ya29.mock-access-token-value'
def result(status, obj):
    return status, {}, json.dumps(obj).encode()

class Broker(unittest.TestCase):
    def test_loan_exact_channel(self):
        with patch.object(broker, 'http', side_effect=[result(200, {'value':ASSERTION}),result(200,{'channel_id':channel.CHANNEL,'access_token':TOKEN,'expires_in':3599})]) as h, patch.object(broker,'identity') as i:
            self.assertEqual(broker.loan(ENV),TOKEN)
            self.assertIn('audience=urn%3Aroyal-rs%3Ayoutube%3Acovalenta',h.call_args_list[0].args[1])
            self.assertEqual(h.call_args_list[1].args[1],broker.BROKER)
            self.assertEqual(h.call_args_list[1].args[2]['User-Agent'],broker.AGENT)
            i.assert_called_once_with(TOKEN)
    def test_fail_closed(self):
        for env in ({},{**ENV,'ACTIONS_ID_TOKEN_REQUEST_URL':'https://pipelines.actions.githubusercontent.com.evil.test/'},{**ENV,'ACTIONS_ID_TOKEN_REQUEST_URL':'http://pipelines.actions.githubusercontent.com/request'}):
            with patch.object(broker,'http') as h,self.assertRaises(channel.Blocked):
                broker.loan(env)
            h.assert_not_called()
        for status, response in [(409,{}),(403,{}),(200,{'channel_id':'wrong','access_token':TOKEN,'expires_in':3599}),(200,{'channel_id':channel.CHANNEL,'access_token':TOKEN,'expires_in':90})]:
            with patch.object(broker,'http',side_effect=[result(200,{'value':ASSERTION}),result(status,response)]),patch.object(broker,'identity') as i,self.assertRaises(channel.Blocked):
                broker.loan(ENV)
            i.assert_not_called()
    def test_environment_isolates(self):
        out=broker.run_env({**ENV,'YT_SK_CLIENT_SECRET':'other','YT_SK_REFRESH_VERITAS':'other','COVALENTA_YOUTUBE_OAUTH':'old','KEEP':'yes'},TOKEN)
        self.assertEqual(out,{'KEEP':'yes','YT_SK_ACCESS_COVALENTA':TOKEN,'YT_SK_CHANNEL_COVALENTA':channel.CHANNEL})
