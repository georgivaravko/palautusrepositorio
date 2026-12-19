import sys
import unittest

sys.path.insert(0, "src")

from web_peli import WebPeli


class WebPeliTest(unittest.TestCase):
    def test_round_result_api_classifies_all_outcomes(self):
        peli = WebPeli("b")

        self.assertEqual(peli.tuomari.erän_tulos("k", "k"), "tasapeli")
        self.assertEqual(peli.tuomari.erän_tulos("k", "s"), "eka_voitti")
        self.assertEqual(peli.tuomari.erän_tulos("k", "p"), "toka_voitti")

    def test_pvp_pending_move_is_scored_after_second_move(self):
        peli = WebPeli("a")

        self.assertFalse(peli.tee_siirto("k"))
        self.assertTrue(peli.tee_siirto("s"))

        tila = peli.hae_tilanne()
        self.assertEqual(tila["ekan_pisteet"], 1)
        self.assertEqual(tila["tulos"], "Ensimmäinen pelaaja voitti!")
        self.assertFalse(tila["odottaa_toinen_siirto"])

    def test_basic_ai_completes_one_round(self):
        peli = WebPeli("b")

        self.assertTrue(peli.tee_siirto("k"))

        tila = peli.hae_tilanne()
        round_count = tila["ekan_pisteet"] + tila["tokan_pisteet"] + tila["tasapelit"]
        self.assertEqual(round_count, 1)

    def test_improved_ai_completes_one_round_and_updates_memory(self):
        peli = WebPeli("c")

        self.assertTrue(peli.tee_siirto("p"))

        tila = peli.hae_tilanne()
        round_count = tila["ekan_pisteet"] + tila["tokan_pisteet"] + tila["tasapelit"]
        self.assertEqual(round_count, 1)
        self.assertEqual(len(peli.tekoaly._muisti), 10)

    def test_game_stops_after_three_wins_with_two_point_lead(self):
        peli = WebPeli("a")

        for first_move, second_move in (
            ("k", "s"),
            ("k", "p"),
            ("k", "s"),
            ("k", "p"),
            ("k", "s"),
        ):
            self.assertFalse(peli.tee_siirto(first_move))
            self.assertTrue(peli.tee_siirto(second_move))

        tila = peli.hae_tilanne()
        self.assertFalse(tila["peli_paattynyt"])
        self.assertEqual(tila["ekan_pisteet"], 3)
        self.assertEqual(tila["tokan_pisteet"], 2)

        self.assertFalse(peli.tee_siirto("k"))
        self.assertTrue(peli.tee_siirto("s"))

        tila = peli.hae_tilanne()
        self.assertTrue(tila["peli_paattynyt"])
        self.assertEqual(tila["ekan_pisteet"], 4)
        self.assertEqual(tila["tokan_pisteet"], 2)

        with self.assertRaises(ValueError):
            peli.tee_siirto("k")

    def test_invalid_move_is_rejected(self):
        peli = WebPeli("a")

        with self.assertRaises(ValueError):
            peli.tee_siirto("x")

    def test_invalid_game_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            WebPeli("x")


if __name__ == "__main__":
    unittest.main()
