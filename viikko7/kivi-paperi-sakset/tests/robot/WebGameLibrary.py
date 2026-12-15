import sys
import threading
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener, Request


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import web


class WebGameLibrary:
    MODE_CODES = {
        "Pelaaja vs. pelaaja": "a",
        "Pelaaja vs. tekoäly": "b",
        "Pelaaja vs. parannettu tekoäly": "c",
    }

    MOVE_CODES = {
        "Kivi": "k",
        "Paperi": "p",
        "Sakset": "s",
    }

    ROBOT_LIBRARY_SCOPE = "SUITE"

    def __init__(self):
        self.server = None
        self.thread = None
        self.opener = None
        self.base_url = None

    def start_test_web_server(self):
        web.SESSIONS.clear()
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            web.KiviPaperiSaksetWebHandler,
        )
        port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

        cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(cookies))

    def stop_test_web_server(self):
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.thread.join()

    def open_the_game(self):
        response = self.opener.open(self.base_url + "/")
        return response.read().decode("utf-8")

    def choose_game(self, game_name):
        if game_name not in self.MODE_CODES:
            raise AssertionError(f"Tuntematon pelityyppi: {game_name}")

        return self._post_form("/game", {"tyyppi": self.MODE_CODES[game_name]})

    def play_move(self, move_name):
        if move_name not in self.MOVE_CODES:
            raise AssertionError(f"Tuntematon siirto: {move_name}")

        return self._post_form("/move", {"siirto": self.MOVE_CODES[move_name]})

    def start_over(self):
        return self._post_form("/reset", {})

    def page_should_contain(self, text):
        page = self.open_the_game()
        if text not in page:
            raise AssertionError(f"Sivulta puuttuu teksti: {text}")

    def move_buttons_should_include_icons(self):
        page = self.open_the_game()

        expected_icons = {
            "Kivi": "🪨",
            "Paperi": "📄",
            "Sakset": "✂️",
        }

        for button_text, icon in expected_icons.items():
            if f'aria-label="{button_text}: {icon}"' not in page:
                raise AssertionError(
                    f"Painikkeelta {button_text} puuttuu kuvake {icon}"
                )

    def page_should_not_contain(self, text):
        page = self.open_the_game()
        if text in page:
            raise AssertionError(f"Sivulta löytyi odottamaton teksti: {text}")

    def player_one_score_should_be(self, expected):
        self._score_should_be(0, expected, "Pelaajan 1 pisteet")

    def player_two_score_should_be(self, expected):
        self._score_should_be(1, expected, "Pelaajan 2 pisteet")

    def draw_count_should_be(self, expected):
        self._score_should_be(2, expected, "Tasapelien määrä")

    def _score_should_be(self, score_index, expected, description):
        page = self.open_the_game()
        import re

        scores = re.findall(r'<div class="score".*?<strong>(\d+)</strong>', page, re.DOTALL)
        if len(scores) != 3:
            raise AssertionError("Pisteiden näyttöä ei löytynyt sivulta")

        if scores[score_index] != str(expected):
            raise AssertionError(
                f"{description} piti olla {expected}, mutta oli {scores[score_index]}"
            )

    def _post_form(self, path, fields):
        body = urlencode(fields).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        response = self.opener.open(request)
        return response.read().decode("utf-8")
