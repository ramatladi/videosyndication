"""26 Dec 2026: one passing 503 on a font download ended the whole hip hop build (mtr086)."""
import http.server
import os
import pathlib
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design  # noqa: E402
import video  # noqa: E402
import video_short  # noqa: E402

NAME = 'IBMPlexSans-SemiBold.ttf'


class Flaky(http.server.BaseHTTPRequestHandler):
    calls = 0
    status = 503

    def do_GET(self):
        Flaky.calls += 1
        code = Flaky.status if Flaky.calls == 1 or Flaky.status == 404 else 200
        self.send_response(code); self.send_header('Content-Length', '4'); self.end_headers(); self.wfile.write(b'font')

    def log_message(self, *a):
        pass


class FontDownloadTest(unittest.TestCase):
    def setUp(self):
        self.server = http.server.HTTPServer(('127.0.0.1', 0), Flaky)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = 'http://127.0.0.1:%d/font' % self.server.server_port
        self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
        env = mock.patch.dict(os.environ, {'no_proxy': '127.0.0.1', 'NO_PROXY': '127.0.0.1'})
        env.start(); self.addCleanup(env.stop)

    def fetch(self, module, folder_name, status):
        Flaky.calls, Flaky.status = 0, status
        folder = tempfile.mkdtemp()
        with mock.patch.object(module, folder_name, folder), mock.patch.dict(module.FONT_URLS, {NAME: self.url}), \
                mock.patch.object(module.ImageFont, 'truetype', lambda p, size: pathlib.Path(p).read_bytes()):
            return module.font(NAME, 20)

    def test_a_passing_503_is_tried_again(self):
        for module, folder in ((design, 'FONT_DIR'), (video, 'FONTS'), (video_short, 'FONTS')):
            with self.subTest(module.__name__):
                self.assertEqual(b'font', self.fetch(module, folder, 503))
                self.assertEqual(2, Flaky.calls)

    def test_a_missing_font_still_fails(self):
        with self.assertRaises(Exception):
            self.fetch(design, 'FONT_DIR', 404)


if __name__ == '__main__':
    unittest.main()
