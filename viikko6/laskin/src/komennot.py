class Summa:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote

    def suorita(self):
        self._sovelluslogiikka.plus(self._lue_syote())

class Erotus:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote

    def suorita(self):
        self._sovelluslogiikka.miinus(self._lue_syote())

class Nollaus:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote

    def suorita(self):
        self._sovelluslogiikka.nollaa()

class Kumoa:
    def __init__(self, sovelluslogiikka, edellinen):
        self._sovelluslogiikka = sovelluslogiikka
        self._edellinen = edellinen

    def aseta_edellinen(self, edellinen):
        self._edellinen = edellinen

    def suorita(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen)
