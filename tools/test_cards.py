import json
import os
import tempfile
import unittest
import zipfile

import cards

FIGHTER = {
    "format": "umf/2",
    "id": "hero",
    "name": "Herói",
    "stats": {
        "life": 1000, "attack": 105, "defense": 101,
        "walk": [3.4, 2.9], "run": [7.0, 5.1], "jump": [-9.1, -2.8, 0, 2.8],
        "airJumps": 1, "airDashes": 1, "height": 113, "width": [16, 15], "power": 3000,
    },
    "passives": {"meterRegen": 0.4, "signature": {"name": "Voo Silencioso"}},
    "element": "wind",
    "color": "#3f6b4c",
    "series": "Originais 3D",
    "speed": 1.12,
    "moves": [
        {"name": "Jab", "input": "x", "kind": "normal", "hits": [{"damage": 10.1}, {"damage": 5.05}]},
        {"name": "Bola", "input": "~D, DF, F, a", "kind": "special", "cost": 300, "hits": [{"damage": 12}]},
        {"name": "Zero", "input": "y", "kind": "normal", "cost": 0},
    ],
    "abilities": {
        "forms": [
            {"name": "Lua Cheia", "cost": 1000, "input": "z", "moves": [{"name": "Voo"}, {"name": "Corte"}]},
        ],
    },
}


def put_zip(root, name, members):
    os.makedirs(os.path.join(root, "umf"), exist_ok=True)
    with zipfile.ZipFile(os.path.join(root, "umf", name + ".zip"), "w") as zf:
        for arc, data in members.items():
            zf.writestr(arc, json.dumps(data, ensure_ascii=False) if isinstance(data, dict) else data)


def repo(root):
    put_zip(root, "Hero_UMF", {"Hero_UMF/hero.json": FIGHTER})


class Cards(unittest.TestCase):
    def test_load_card_and_card_extract_stats_moves_and_forms(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            fighter = cards.load_card(os.path.join(root, "umf", "Hero_UMF.zip"))
        self.assertEqual(fighter["id"], "hero")
        out = cards.card(fighter)
        self.assertEqual(out["stats"], {
            "life": 1000, "attack": 105, "defense": 101,
            "walk": [3.4, 2.9], "run": [7.0, 5.1], "jump": [-9.1, -2.8, 0, 2.8],
            "airJumps": 1, "airDashes": 1, "power": 3000, "meterRegen": 0.4,
        })
        self.assertEqual((out["element"], out["color"], out["series"], out["speed"]), ("wind", "#3f6b4c", "Originais 3D", 1.12))
        self.assertEqual(out["signature"], "Voo Silencioso")
        self.assertEqual(out["moves"], [
            {"n": "Jab", "i": "x", "k": "normal", "d": 15.15},
            {"n": "Bola", "i": "~D, DF, F, a", "k": "special", "d": 12, "c": 300},
            {"n": "Zero", "i": "y", "k": "normal", "d": 0},
        ])
        self.assertEqual(out["forms"], [{"n": "Lua Cheia", "c": 1000, "i": "z", "m": 2}])

    def test_card_omits_optional_meter_regen_and_signature(self):
        out = cards.card({"stats": {"life": 900}, "moves": [], "abilities": {}})
        self.assertEqual(out["stats"], {"life": 900})
        self.assertNotIn("signature", out)

    def test_missing_fighter_json_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            put_zip(root, "Empty_UMF", {"Empty_UMF/sprites/01_idle.png": b"x"})
            out, errors = cards.build(root)
        self.assertEqual(out, {})
        self.assertEqual(len(errors), 1)
        self.assertIn("Empty_UMF.zip", errors[0])
        self.assertIn("found 0", errors[0])

    def test_duplicate_fighter_json_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            put_zip(root, "Duo_UMF", {"Duo_UMF/a.json": {"id": "a"}, "Duo_UMF/b.json": {"id": "b"}})
            out, errors = cards.build(root)
        self.assertEqual(out, {})
        self.assertEqual(len(errors), 1)
        self.assertIn("Duo_UMF.zip", errors[0])
        self.assertIn("found 2", errors[0])

    def test_bad_json_in_zip_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            put_zip(root, "Broken_UMF", {"Broken_UMF/broken.json": "{not json"})
            out, errors = cards.build(root)
        self.assertEqual(out, {})
        self.assertIn("Broken_UMF.zip", errors[0])

    def test_main_write_then_check_passes_and_stale_fails(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            self.assertEqual(cards.main([], root), 0)
            self.assertEqual(cards.main(["--check"], root), 0)
            fighter = dict(FIGHTER, speed=1.5)
            put_zip(root, "Hero_UMF", {"Hero_UMF/hero.json": fighter})
            self.assertEqual(cards.main(["--check"], root), 1)

    def test_check_fails_when_cards_json_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            repo(root)
            self.assertEqual(cards.main(["--check"], root), 1)
            self.assertFalse(os.path.exists(os.path.join(root, "cards.json")))

    def test_output_is_deterministic_and_keeps_utf8_accents(self):
        with tempfile.TemporaryDirectory() as root:
            put_zip(root, "Zed_UMF", {"Zed_UMF/zed.json": {"stats": {"life": 900}, "name": "Zed", "moves": []}})
            owl = {"name": "Owl", "stats": {"life": 1000}, "moves": [{"name": "Caburé", "input": "x", "kind": "normal"}],
                   "abilities": {"forms": [{"name": "Lua Cheia", "cost": 1000, "moves": []}]}}
            put_zip(root, "Owl_UMF", {"Owl_UMF/owl.json": owl})
            self.assertEqual(cards.main([], root), 0)
            path = os.path.join(root, "cards.json")
            first = cards.read_text(path)
            self.assertEqual(cards.main([], root), 0)
            second = cards.read_text(path)
        self.assertEqual(first, second)
        self.assertIn("Caburé", first)
        self.assertNotIn("\\u00e9", first)
        self.assertLess(first.index('"Owl_UMF"'), first.index('"Zed_UMF"'))
        self.assertLess(first.index('"moves"'), first.index('"stats"'))


if __name__ == "__main__":
    unittest.main()
