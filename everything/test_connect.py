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
        gh = Mock(return_value=b"")
        with patch.object(connect,"http",return_value=(200,{},b'{"refresh_token":"demo"}')), \
             patch.object(connect,"authorize") as auth, patch("builtins.print"):
            bundle = connect.exchange("id","secret","redirect","code","verifier")
            auth.assert_called_once_with({connect.NAME:bundle})
            self.assertEqual(json.loads(bundle)["channel_id"],channel.CHANNEL)
            connect.register(gh,bundle)
            first = gh.call_args_list[1]
            self.assertEqual(first.args,("secret","set","EYW_YOUTUBE_OAUTH","--repo",connect.REPO))
            self.assertEqual(first.kwargs["data"],bundle.encode())
            self.assertEqual(gh.call_args_list[-1].args[:3],("workflow","run","eyw-channel.yml"))

    def test_no_overwrite(self):
        gh = Mock(return_value=connect.NAME.encode()+b"\n")
        with self.assertRaisesRegex(channel.Blocked,"already exists"):
            connect.register(gh,"not-a-credential")
        self.assertEqual(gh.call_count,1)
        self.assertEqual(gh.call_args.args[0],"api")
        self.assertIn("--paginate",gh.call_args.args)

    def test_callback_listener_timeout(self):
        # Build a real loopback listener on a free port, with no external I/O.
        with patch.object(connect,"PORT",0), patch("builtins.print"), \
             patch.object(connect.time,"monotonic",side_effect=[0,601]), \
             patch.object(connect,"exchange") as exchange:
            with self.assertRaisesRegex(channel.Blocked,"Consent expired"):
                connect.consent("https://example.invalid","demo","demo")
            exchange.assert_not_called()
