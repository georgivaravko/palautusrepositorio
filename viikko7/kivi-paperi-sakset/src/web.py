from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs
import html
import uuid

from web_peli import VALID_MOVES, WebPeli


HOST = "127.0.0.1"
PORT = 8080
SESSIONS = {}
STATIC_DIR = Path(__file__).resolve().parent / "static"


MODE_NAMES = {
    "a": "Pelaaja vs. pelaaja",
    "b": "Pelaaja vs. tekoäly",
    "c": "Pelaaja vs. parannettu tekoäly",
}


MOVE_NAMES = {
    "k": "Kivi",
    "p": "Paperi",
    "s": "Sakset",
}


class KiviPaperiSaksetWebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            session_id = self._get_session_id()
            peli = self._get_peli(session_id)
            self._send_html(200, self._render_page(peli), session_id)
            return

        if self.path == "/style.css":
            self._send_file(STATIC_DIR / "style.css", "text/css; charset=utf-8")
            return

        self.send_error(404, "Sivua ei löytynyt")

    def do_POST(self):
        session_id = self._get_session_id()
        peli = self._get_peli(session_id)

        if self.path == "/game":
            fields = self._read_form()
            tyyppi = fields.get("tyyppi", [""])[0]
            if tyyppi not in MODE_NAMES:
                self._send_html(400, self._render_error("Tuntematon pelityyppi."), session_id)
                return

            SESSIONS[session_id] = WebPeli(tyyppi)
            self._redirect("/", session_id)
            return

        if self.path == "/move":
            fields = self._read_form()
            siirto = fields.get("siirto", [""])[0]
            if siirto not in VALID_MOVES:
                self._send_html(400, self._render_error("Siirron on oltava k, p tai s."), session_id)
                return

            if peli is None:
                self._send_html(400, self._render_error("Valitse ensin pelityyppi."), session_id)
                return

            try:
                peli.tee_siirto(siirto)
            except ValueError as error:
                self._send_html(400, self._render_error(str(error)), session_id)
                return

            self._redirect("/", session_id)
            return

        if self.path == "/reset":
            SESSIONS.pop(session_id, None)
            self._redirect("/", session_id)
            return

        self.send_error(404, "Toimintoa ei löytynyt")

    def _read_form(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length).decode("utf-8")
        return parse_qs(body)

    def _get_session_id(self):
        cookie = SimpleCookie()
        cookie.load(self.headers.get("Cookie", ""))

        if "session" in cookie:
            session_id = cookie["session"].value
            if session_id:
                return session_id

        return str(uuid.uuid4())

    def _get_peli(self, session_id):
        return SESSIONS.get(session_id)

    def _redirect(self, location, session_id):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Set-Cookie", f"session={session_id}; HttpOnly; Path=/; SameSite=Lax")
        self.end_headers()

    def _send_file(self, path, content_type):
        if not path.is_file():
            self.send_error(404, "Tiedostoa ei löytynyt")
            return

        content = path.read_text(encoding="utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def _send_html(self, status, content, session_id):
        encoded = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Set-Cookie", f"session={session_id}; HttpOnly; Path=/; SameSite=Lax")
        self.end_headers()
        self.wfile.write(encoded)

    def _render_error(self, message):
        return self._render_page(None, html.escape(message))

    def _render_page(self, peli, error_message=None):
        if peli is None:
            return self._render_mode_page(error_message)

        tila = peli.hae_tilanne()
        mode_name = html.escape(MODE_NAMES[tila["tyyppi"]])
        status = html.escape(tila["tulos"])

        if tila["pvp"] and tila["odottaa_toinen_siirto"]:
            status = "Pelaaja 2: tee siirtosi."

        move_buttons = """
        <form class="move-form" method="post" action="/move">
            <button class="move-rock" type="submit" name="siirto" value="k" aria-label="Kivi: 🪨">
                <span class="move-icon" aria-hidden="true">🪨</span>
                <span>Kivi</span>
            </button>
            <button class="move-paper" type="submit" name="siirto" value="p" aria-label="Paperi: 📄">
                <span class="move-icon" aria-hidden="true">📄</span>
                <span>Paperi</span>
            </button>
            <button class="move-scissors" type="submit" name="siirto" value="s" aria-label="Sakset: ✂️">
                <span class="move-icon" aria-hidden="true">✂️</span>
                <span>Sakset</span>
            </button>
        </form>
        """
        if tila["peli_paattynyt"]:
            move_buttons = ""

        history = ""
        if tila["ekan_siirto"] is not None:
            history = f"""
            <div class="round-history">
                <div>
                    <span>Ensimmäinen siirto</span>
                    <strong>{html.escape(MOVE_NAMES[tila["ekan_siirto"]])}</strong>
                </div>
                <div>
                    <span>Toinen siirto</span>
                    <strong>{html.escape(MOVE_NAMES[tila["tokan_siirto"]])}</strong>
                </div>
            </div>
            """

        error = ""
        if error_message:
            error = f'<p class="status"><strong>{html.escape(error_message)}</strong></p>'

        return f"""<!doctype html>
<html lang="fi">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Kivi, paperi, sakset</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
<main>
    <header class="game-header">
        <h1>Kivi, paperi, sakset</h1>
        <p class="subtitle">{mode_name}</p>
    </header>

    <section class="panel">
        <div class="scoreboard">
            <div class="score">
                <strong>{tila["ekan_pisteet"]}</strong>
                <span>Pelaaja 1</span>
            </div>
            <div class="score">
                <strong>{tila["tokan_pisteet"]}</strong>
                <span>Pelaaja 2 / tietokone</span>
            </div>
            <div class="score">
                <strong>{tila["tasapelit"]}</strong>
                <span>Tasapelit</span>
            </div>
        </div>

        <div class="game-content">
            {error}
            <p class="status">{status}</p>
            {move_buttons}
            {history}

            <div class="actions">
                <form class="reset-form" method="post" action="/reset">
                    <button type="submit">Aloita alusta</button>
                </form>
            </div>
        </div>
    </section>
</main>
</body>
</html>
"""

    def _render_mode_page(self, error_message=None):
        error = ""
        if error_message:
            error = f'<p class="status"><strong>{html.escape(error_message)}</strong></p>'

        return f"""<!doctype html>
<html lang="fi">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Kivi, paperi, sakset</title>
    <link rel="stylesheet" href="/style.css">
</head>
<body>
<main>
    <header class="game-header">
        <h1>Kivi, paperi, sakset</h1>
        <p class="subtitle">Valitse pelityyppi</p>
    </header>

    <section class="panel">
        <div class="scoreboard">
            <div class="score"><strong>0</strong><span>Pelaaja 1</span></div>
            <div class="score"><strong>0</strong><span>Pelaaja 2 / tietokone</span></div>
            <div class="score"><strong>0</strong><span>Tasapelit</span></div>
        </div>

        <div class="game-content">
            {error}
            <p class="status">Valitse, ketä vastaan haluat pelata.</p>
            <form class="mode-form" method="post" action="/game">
                <button type="submit" name="tyyppi" value="a">Pelaaja vs. pelaaja</button>
                <button type="submit" name="tyyppi" value="b">Pelaaja vs. tekoäly</button>
                <button type="submit" name="tyyppi" value="c">Pelaaja vs. parannettu tekoäly</button>
            </form>
        </div>
    </section>
</main>
</body>
</html>
"""


def main():
    server = ThreadingHTTPServer((HOST, PORT), KiviPaperiSaksetWebHandler)
    print(f"Web-peli käynnissä osoitteessa http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
