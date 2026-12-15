
# Luokka pitää kirjaa ensimmäisen ja toisen pelaajan pisteistä sekä tasapelien määrästä.
class Tuomari:
    def __init__(self):
        self.ekan_pisteet = 0
        self.tokan_pisteet = 0
        self.tasapelit = 0

    def erän_tulos(self, ekan_siirto, tokan_siirto):
        if self._tasapeli(ekan_siirto, tokan_siirto):
            return "tasapeli"
        if self._eka_voittaa(ekan_siirto, tokan_siirto):
            return "eka_voitti"
        return "toka_voitti"

    def kirjaa_siirto(self, ekan_siirto, tokan_siirto):
        tulos = self.erän_tulos(ekan_siirto, tokan_siirto)
        if tulos == "tasapeli":
            self.tasapelit = self.tasapelit + 1
        elif tulos == "eka_voitti":
            self.ekan_pisteet = self.ekan_pisteet + 1
        else:
            self.tokan_pisteet = self.tokan_pisteet + 1

    def __str__(self):
        return f"Pelitilanne: {self.ekan_pisteet} - {self.tokan_pisteet}\nTasapelit: {self.tasapelit}"

    def peli_paattynyt(self):
        return (self.ekan_pisteet >= 3 and self.ekan_pisteet >= 2 + self.tokan_pisteet) or (self.tokan_pisteet >= 3 and self.tokan_pisteet >= 2 + self.ekan_pisteet)

    # sisäinen metodi, jolla tarkastetaan tuliko tasapeli
    def _tasapeli(self, eka, toka):
        if eka == toka:
            return True

        return False

    # sisäinen metodi joka tarkastaa voittaako eka pelaaja tokan
    def _eka_voittaa(self, eka, toka):
        if eka == "k" and toka == "s":
            return True
        elif eka == "s" and toka == "p":
            return True
        elif eka == "p" and toka == "k":
            return True

        return False
