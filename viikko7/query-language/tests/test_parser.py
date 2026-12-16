import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from parser import parse
from player import Player


class ParseTests(unittest.TestCase):
    def test_parses_each_condition_type(self):
        player = Player("Alex", "NYR", 10, 5)
        self.assertTrue(parse("team = NYR").test(player))
        self.assertTrue(parse("goals >= 10").test(player))
        self.assertTrue(parse("goals < 11").test(player))

    def test_and_binds_more_tightly_than_or(self):
        query = parse("team = NYR and goals >= 10 or team = EDM and points >= 50")
        self.assertTrue(query.test(Player("NYR scorer", "NYR", 10, 0)))
        self.assertTrue(query.test(Player("EDM scorer", "EDM", 25, 25)))
        self.assertFalse(query.test(Player("wrong team", "BOS", 60, 0)))
        self.assertFalse(query.test(Player("low points", "EDM", 20, 20)))

    def test_example_query_matches_expected_players(self):
        players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Other NYR", "NYR", 20, 20),
        ]
        matcher = parse("team = NYR and goals >= 10 and goals < 20")
        self.assertEqual([p.name for p in players if matcher.test(p)], [p.name for p in players[:3]])

    def test_rejects_malformed_queries(self):
        for query in ("", "team =", "goals > 2", "team = NYR xor goals >= 2"):
            with self.subTest(query=query), self.assertRaises(ValueError):
                parse(query)


if __name__ == "__main__":
    unittest.main()
