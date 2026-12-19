import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from http.cookiejar import CookieJar
from urllib.request import build_opener, HTTPCookieProcessor
from urllib.parse import urlencode

sys.path.insert(0, "src")

import web


class WebHandlerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        web.SESSIONS.clear()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web.KiviPaperiSaksetWebHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.cookies))

    def post_form(self, path, fields):
        body = urlencode(fields).encode("utf-8")
        request = web_request = __import__("urllib.request").request.Request(
            self.base_url + path,
            data=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        response = self.opener.open(request)
        return response.read().decode("utf-8")

    def get_page(self):
        response = self.opener.open(self.base_url + "/")
        return response.read().decode("utf-8")

    def test_mode_page_is_rendered(self):
        page = self.get_page()

        self.assertIn("Pelaaja vs. pelaaja", page)
        self.assertIn("Pelaaja vs. parannettu tekoäly", page)

    def test_pvp_form_flow_scores_a_round(self):
        self.post_form("/game", {"tyyppi": "a"})
        pending_page = self.post_form("/move", {"siirto": "k"})
        self.assertIn("Pelaaja 2", pending_page)

        page = self.post_form("/move", {"siirto": "s"})
        self.assertIn("Ensimmäinen pelaaja voitti!", page)
        self.assertIn("1", page)

    def test_reset_removes_active_game(self):
        self.post_form("/game", {"tyyppi": "b"})
        page = self.post_form("/reset", {})

        self.assertIn("Valitse, ketä vastaan haluat pelata", page)


if __name__ == "__main__":
    unittest.main()
