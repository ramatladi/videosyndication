import json
import unittest
import urllib.parse as url
from unittest.mock import patch, Mock
import channel
import connect

class Registration(unittest.TestCase):
    def test_web_host(self):
        self.assertEqual(connect.origin("abc.eu.cloudshell.dev"),"https://8080-abc.eu.cloudshell.dev")
        for name in ["localhost", "cloudshell.dev.other.org", "bad/path.cloudshell.dev",""]:
            with self.assertRaises(channel.Blocked):
                connect.origin(name)

    def test_auth_url_has_state_pkce_and_minimum_scopes(self):
        u = url.urlsplit(connect.link("example","https://example.invalid/callback","nonce","verifier"))
        params = url.parse_qs(u.query)
        self.assertEqual(u.hostname,"accounts.google.com")
        self.assertEqual(params["state"],["nonce"])
        self.assertEqual(params["code_challenge_method"],["S256"])
        self.assertEqual(params["access_type"],["offline"])
        self.assertEqual(set(params["scope"][0].split()),channel.EXPECTED)
        self.assertNotIn("client_secret",params)

    def test_refresh_check_before_store(self):
        with patch.object(connect,"http",return_value=(200,{},b'{"refresh_token":"demo"}')), \
             patch.object(connect,"authorize",side_effect=channel.Blocked("wrong channel")):
            with self.assertRaises(channel.Blocked):
                connect.exchange("id","secret","redirect","code","verifier")

    def test_missing_refresh(self):
        with patch.object(connect,"http",return_value=(200,{},b'{}')):
            with self.assertRaises(channel.Blocked):
                connect.exchange("id","secret","redirect","code","verifier")

    def test_one_dedicated_secret_via_stdin(self):
        gh = Mock()
        with patch.object(connect,"http",return_value=(200,{},b'{"refresh_token":"demo"}')), \
             patch.object(connect,"authorize") as auth, patch("builtins.print"):
            bundle = connect.exchange("id","secret","redirect","code","verifier")
            auth.assert_called_once_with({connect.NAME:bundle})
            self.assertEqual(json.loads(bundle)["channel_id"],channel.CHANNEL)
            connect.register(gh,bundle)
            first = gh.call_args_list[0]
            self.assertEqual(first.args,("secret","set","EYW_YOUTUBE_OAUTH","--repo",connect.REPO))
            self.assertEqual(first.kwargs["data"],bundle.encode())
            self.assertEqual(gh.call_args_list[-1].args[:3],("workflow","run","eyw-channel.yml"))
