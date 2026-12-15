from tuomari import Tuomari
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu


VALID_MOVES = ("k", "p", "s")


class WebPeli:
    def __init__(self, tyyppi):
        if tyyppi not in ("a", "b", "c"):
            raise ValueError("Tuntematon pelityyppi")

        self.tyyppi = tyyppi
        self.tuomari = Tuomari()
        self.pending_siirto = None
        self.viimeisin_tulos = "Valitse siirtosi."
        self.viimeisin_ekan_siirto = None
        self.viimeisin_tokan_siirto = None

        if tyyppi == "b":
            self.tekoaly = Tekoaly()
        elif tyyppi == "c":
            self.tekoaly = TekoalyParannettu(10)
        else:
            self.tekoaly = None

    def onko_pvp(self):
        return self.tyyppi == "a"

    def tee_siirto(self, siirto):
        if self.tuomari.peli_paattynyt():
            raise ValueError("Peli on jo päättynyt")

        if siirto not in VALID_MOVES:
            raise ValueError("Siirron on oltava k, p tai s")

        if self.onko_pvp():
            return self._tee_pvp_siirto(siirto)

        return self._tee_tietokone_siirto(siirto)

    def _tee_pvp_siirto(self, siirto):
        if self.pending_siirto is None:
            self.pending_siirto = siirto
            self.viimeisin_tulos = "Ensimmäinen siirto tallennettu. Siirto 2, tee valintasi."
            return False

        ekan_siirto = self.pending_siirto
        tokan_siirto = siirto
        self.pending_siirto = None
        self._kirjaa_valmis_erä(ekan_siirto, tokan_siirto)
        return True

    def _tee_tietokone_siirto(self, ekan_siirto):
        tokan_siirto = self.tekoaly.anna_siirto()
        self._kirjaa_valmis_erä(ekan_siirto, tokan_siirto)

        if self.tyyppi == "c":
            self.tekoaly.aseta_siirto(ekan_siirto)

        return True

    def _kirjaa_valmis_erä(self, ekan_siirto, tokan_siirto):
        self.viimeisin_ekan_siirto = ekan_siirto
        self.viimeisin_tokan_siirto = tokan_siirto
        self.tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)

        tulos = self.tuomari.erän_tulos(ekan_siirto, tokan_siirto)
        if tulos == "tasapeli":
            self.viimeisin_tulos = "Tasapeli!"
        elif tulos == "eka_voitti":
            if self.tuomari.peli_paattynyt():
                self.viimeisin_tulos = "Peli päättyi: ensimmäinen pelaaja voitti!"
            else:
                self.viimeisin_tulos = "Ensimmäinen pelaaja voitti!"
        else:
            if self.tuomari.peli_paattynyt():
                self.viimeisin_tulos = "Peli päättyi: toinen pelaaja voitti!"
            else:
                self.viimeisin_tulos = "Toinen pelaaja voitti!"

    def hae_tilanne(self):
        return {
            "tyyppi": self.tyyppi,
            "pvp": self.onko_pvp(),
            "odottaa_toinen_siirto": self.pending_siirto is not None,
            "peli_paattynyt": self.tuomari.peli_paattynyt(),
            "tulos": self.viimeisin_tulos,
            "ekan_pisteet": self.tuomari.ekan_pisteet,
            "tokan_pisteet": self.tuomari.tokan_pisteet,
            "tasapelit": self.tuomari.tasapelit,
            "ekan_siirto": self.viimeisin_ekan_siirto,
            "tokan_siirto": self.viimeisin_tokan_siirto,
        }
