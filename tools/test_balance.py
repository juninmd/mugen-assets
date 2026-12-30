"""Every UMF fighter stays inside its archetype budget, has its new kit and keeps valid references."""
import copy
import glob
import json
import os
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "native")]
import balance  # noqa: E402
import balance_rules as R  # noqa: E402
import inputs  # noqa: E402

UMF = os.path.join(ROOT, "umf")


def pack_paths():
    return sorted(glob.glob(os.path.join(UMF, "*_UMF.zip")))


def fighter_name(path):
    return os.path.basename(path)[:-8]


class BudgetRulesTest(unittest.TestCase):
    def test_every_archetype_has_a_complete_budget(self):
        needed = {"life", "attack", "defense", "walk_fwd", "walk_back", "run_fwd", "run_back", "jump_y",
                  "air_jumps", "air_dashes", "speed", "meter_regen", "special_mult", "super_mult", "normal_mult"}
        for name, budget in R.ARCHETYPES.items():
            self.assertLessEqual(needed, set(budget), name)
            for key in ("life", "attack", "defense", "walk_fwd", "walk_back", "run_fwd", "run_back", "jump_y", "speed"):
                lo, hi = budget[key]
                self.assertLessEqual(lo, hi, f"{name}.{key}")

    def test_archetype_tradeoffs_are_explicit(self):
        a, r, g = R.ARCHETYPES["allrounder"], R.ARCHETYPES["rushdown"], R.ARCHETYPES["glass"]
        b, z, boss = R.ARCHETYPES["bruiser"], R.ARCHETYPES["zoner"], R.ARCHETYPES["boss"]
        self.assertLess(g["life"][1], r["life"][1])
        self.assertLess(r["life"][1], a["life"][1])
        self.assertGreater(r["run_fwd"][0], a["run_fwd"][0])
        self.assertGreater(g["run_fwd"][0], r["run_fwd"][0])
        self.assertGreater(b["life"][0], a["life"][1])
        self.assertGreaterEqual(b["defense"][0], a["defense"][1])
        self.assertGreater(b["attack"][0], a["attack"][1])
        self.assertLessEqual(b["run_fwd"][1], a["run_fwd"][0])
        self.assertLess(z["special_mult"], a["special_mult"])
        self.assertGreater(boss["life"][0], b["life"][1])
        self.assertLess(boss["meter_regen"], a["meter_regen"])

    def test_new_move_names_are_unique_per_fighter(self):
        for path in pack_paths() or [None]:
            if path is None:
                self.skipTest("zips are not in this clone")
            with zipfile.ZipFile(path) as zf:
                entry = next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))
                doc = json.loads(zf.read(entry))
            name = fighter_name(path)
            moves = R.new_moves(name, doc)
            self.assertEqual([m["kind"] for m in moves], ["special", "super"], name)
            self.assertEqual(len({m["id"] for m in moves}), 2, name)


class UniverseLevelsTest(unittest.TestCase):
    def level(self, name):
        return R.LEVELS[name]["level"]

    def universe(self, *series):
        found = {}
        for path in glob.glob(os.path.join(ROOT, "tools", "native", "specs", "*.toml")):
            with open(path, encoding="utf-8") as fh:
                line = next(text for text in fh if text.startswith("series"))
            name = os.path.basename(path)[:-5]
            if line.split('"')[1] in series and name in R.LEVELS:
                found[name] = self.level(name)
        return found

    def test_dragon_ball_stands_above_naruto(self):
        ninjas = self.universe("Naruto")
        warriors = self.universe("Dragon Ball", "Dragon Ball Z", "Dragon Ball Super")
        warriors.pop("Choujin_MrSatan")
        self.assertGreater(len(ninjas), 10)
        self.assertGreater(len(warriors), 10)
        # Dragon Ball's rivals stay above Naruto's apex; the Goku climb is checked separately.
        rivals = [level for name, level in warriors.items() if not name.startswith("Goku_")]
        self.assertGreater(max(rivals), max(ninjas.values()))

    def test_every_non_goku_universe_reaches_the_new_ceiling_below_ultra_instinct(self):
        summit = self.level("Goku_UI")
        universes = {
            "Dragon Ball": ("Dragon Ball", "Dragon Ball Z", "Dragon Ball Super"),
            "Naruto": ("Naruto",),
            "Marvel": ("Marvel Comics",),
            "DC": ("DC Comics",),
        }
        for label, series in universes.items():
            if label == "Dragon Ball":
                top = max(value for name, value in self.universe(*series).items() if not name.startswith("Goku_"))
            else:
                top = max(self.universe(*series).values())
            self.assertLess(top, summit, label)
            self.assertGreaterEqual(top, 200, label)
        self.assertGreaterEqual(R.OWN_BUDGETS["Oboro"]["attack"][0], 200)
        self.assertLess(R.OWN_BUDGETS["Oboro"]["attack"][1], summit)

    def test_each_capped_universe_keeps_its_internal_order(self):
        chains = [
            ("Gohan_Ultimate", "Kid_Buu", "Gohan_Teen_SS2", "Cell_Perfect_Form",
             "Trunks_Future_SS", "Freezer_4_Form", "Piccolo"),
            ("Silver_surfer", "Thanos", "DoctorStrange", "IncredibleHulk"),
            ("Darkseid", "blackadam", "Supergirl", "Shazam_G", "doomsday"),
            ("Madara_Revived", "Hashirama", "Naruto_Sennin", "Obito"),
        ]
        for chain in chains:
            levels = [self.level(name) for name in chain]
            self.assertEqual(levels, sorted(set(levels), reverse=True), chain)

    def test_each_transformation_of_goku_is_stronger_than_the_one_before(self):
        climb = [self.level(f"Goku_{form}") for form in ("Base", "SS", "SS2", "SS3", "God", "SSJ4", "Blue", "UI")]
        self.assertEqual(climb, sorted(set(climb)))
        self.assertAlmostEqual(self.level("Goku_SSJ4"), self.level("Goku_Blue"), delta=3)
        self.assertGreater(self.level("Goku_UI"), max(known["level"] for name, known in R.LEVELS.items() if name != "Goku_UI"))

    def test_every_converted_fighter_has_a_level(self):
        for path in pack_paths():
            with zipfile.ZipFile(path) as zf:
                doc = json.loads(zf.read(next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))))
            name = fighter_name(path)
            self.assertEqual("mugen" in doc, name in R.LEVELS, name)
            if name in R.LEVELS:
                self.assertEqual(doc["mugen"].get("stature"), R.drawn_stature(R.LEVELS[name]), name)
                fight = doc["mugen"]["constants"]
                self.assertEqual(doc["stats"]["attack"], self.level(name), name)
                self.assertEqual(fight["data.life"], doc["stats"]["life"], f"{name}: the menus and the fight disagree")


SIGNATURE_FIGHTERS = (
    "Darkseid", "Madara_Revived", "Thanos", "Naruto_Sennin", "Vegeta_SSJ4",
    "Ironman", "TheFlashnew52", "Spiderman", "Batman_Rebirth",
)


class SignaturePassiveTest(unittest.TestCase):
    def test_flagship_signatures_have_three_valid_tiers_under_the_summit(self):
        for name in SIGNATURE_FIGHTERS:
            path = os.path.join(UMF, name + "_UMF.zip")
            if not os.path.exists(path):
                self.skipTest("zips are not in this clone")
            with zipfile.ZipFile(path) as zf:
                doc = json.loads(zf.read(next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))))
            with self.subTest(name):
                sig = (doc.get("passives") or {}).get("signature")
                self.assertIsInstance(sig, dict, name)
                self.assertTrue(sig.get("name"), name)
                self.assertEqual(sig.get("max"), 100, name)
                self.assertIs(sig.get("drainOnSuper"), True, name)
                for key in ("gainHit", "gainSpecial", "gainHurt"):
                    self.assertGreater(sig.get(key, 0), 0, f"{name}.{key}")
                self.assertGreater(sig.get("decayPerSecond", 0), 0, name)
                tiers = sig.get("tiers") or []
                self.assertEqual(len(tiers), 3, name)
                ats = [t["at"] for t in tiers]
                self.assertEqual(ats, sorted(set(ats)), name)
                self.assertTrue(all(0 < at <= sig["max"] for at in ats), name)
                for tier in tiers:
                    self.assertTrue(1.0 <= tier["attack"] <= 2.0, name)
                    self.assertTrue(1.0 <= tier["defence"] <= 1.5, name)
                    self.assertTrue(1.0 <= tier["speed"] <= 1.25, name)
                self.assertEqual([t["attack"] for t in tiers], sorted(t["attack"] for t in tiers), name)
                self.assertLessEqual(doc["stats"]["attack"] * max(t["attack"] for t in tiers), 290, name)

    def test_signature_tier_caps_respect_the_summit(self):
        for name in SIGNATURE_FIGHTERS:
            level = R.LEVELS[name]["level"]
            sig = R.signature_of(name, level)
            self.assertEqual(sig["name"], R.SIGNATURES[name]["name"], name)
            for tier in sig["tiers"]:
                self.assertLessEqual(level * tier["attack"], 290, name)
                self.assertLessEqual(tier["attack"], 2.0, name)


class FinalBossTest(unittest.TestCase):
    def test_the_final_boss_outruns_and_outhits_the_original_roster(self):
        stats = {}
        for path in pack_paths() or [None]:
            if path is None:
                self.skipTest("zips are not in this clone")
            with zipfile.ZipFile(path) as zf:
                doc = json.loads(zf.read(next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))))
            if "mugen" not in doc:
                stats[fighter_name(path)] = doc["stats"]
        boss = stats.pop("Oboro")
        self.assertGreater(len(stats), 15)
        for name, rival in stats.items():
            self.assertGreater(boss["walk"][0], rival["walk"][0], name)
            self.assertGreater(boss["run"][0], rival["run"][0], name)
            self.assertGreater(boss["attack"], rival["attack"], name)
            self.assertGreater(boss["life"], rival["life"], name)


class RosterBalanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths = pack_paths()
        if not paths:
            raise unittest.SkipTest("zips are not in this clone")
        cls.entries = {}
        for path in paths:
            name = fighter_name(path)
            with zipfile.ZipFile(path) as zf:
                entry = next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))
                doc = json.loads(zf.read(entry))
                meta_path = f"{name}_UMF/sprites/meta.json"
                meta = json.loads(zf.read(meta_path)) if meta_path in zf.namelist() else {}
                files = {os.path.splitext(os.path.basename(n))[0] for n in zf.namelist() if "/sprites/" in n and "/snd_" in n}
            sounds = {tuple(map(int, f.split("_")[1:3])) for f in files}
            sounds |= {tuple(s) if isinstance(s, list) else s for s in meta.get("sounds", [])}
            anims = set(doc.get("anims") or {}) | set((doc.get("mugen") or {}).get("anims") or {}) | set(doc.get("mugenAnims") or {})
            cls.entries[name] = (doc, anims, sounds)

    def test_every_pack_is_idempotent_and_inside_its_budget(self):
        for name, (doc, _anims, _sounds) in self.entries.items():
            with self.subTest(name):
                again = copy.deepcopy(doc)
                balance.apply_document(again, name)
                self.assertEqual(json.dumps(again, sort_keys=True), json.dumps(doc, sort_keys=True), name)
                arch = R.classify(name, doc)
                b = R.budget_of(name, doc)
                s = doc["stats"]
                for key, statkey in (("life", "life"), ("attack", "attack"), ("defense", "defense")):
                    lo, hi = b[key]
                    self.assertGreaterEqual(s[statkey], lo, f"{name}.{statkey}")
                    self.assertLessEqual(s[statkey], hi, f"{name}.{statkey}")
                for key, idx, field in (("walk_fwd", 0, "walk"), ("walk_back", 1, "walk"),
                                        ("run_fwd", 0, "run"), ("run_back", 1, "run")):
                    lo, hi = b[key]
                    self.assertTrue(lo <= s[field][idx] <= hi, f"{name}.{key}={s[field][idx]}")
                self.assertTrue(b["jump_y"][0] <= s["jump"][0] <= b["jump_y"][1], name)
                for key, statkey in (("air_jumps", "airJumps"), ("air_dashes", "airDashes")):
                    expected = b[key]
                    if isinstance(expected, tuple):
                        self.assertTrue(expected[0] <= s[statkey] <= expected[1], f"{name}.{statkey}")
                    else:
                        self.assertEqual(s[statkey], expected, name)
                self.assertEqual(s["power"], R.POWER_MAX, name)
                self.assertAlmostEqual(doc["passives"]["meterRegen"], b["meter_regen"], places=3, msg=name)
                if "speed" in doc:
                    lo, hi = b["speed"]
                    self.assertTrue(lo <= doc["speed"] <= hi, f"{name}.speed")

    def test_every_fighter_has_its_new_special_and_super(self):
        for name, (doc, anims, sounds) in self.entries.items():
            with self.subTest(name):
                expected = R.new_moves(name, doc)
                moves = {m.get("id"): m for m in doc.get("moves") or []}
                for spec in expected:
                    self.assertIn(spec["id"], moves, name)
                    move = moves[spec["id"]]
                    self.assertEqual(move["name"], spec["name"])
                    self.assertEqual(move["kind"], spec["kind"])
                    self.assertEqual(move["cost"], spec["cost"])
                    self.assertTrue(move.get("input"))
                    self.assertIsNotNone(move.get("anim"), f"{name}:{move['id']}")
                    self.assertIn(str(move["anim"]), anims, f"{name}:{move['id']}")
                special, super_move = expected
                self.assertNotEqual(moves[special["id"]]["input"], moves[super_move["id"]]["input"])

    def test_damage_costs_and_hitstun_follow_the_budget(self):
        for name, (doc, _anims, _sounds) in self.entries.items():
            with self.subTest(name):
                arch = R.classify(name, doc)
                b = R.budget_of(name, doc)
                for move in doc.get("moves") or []:
                    kind = move.get("kind")
                    if kind == "special" and move.get("cost") is not None:
                        self.assertIn(move["cost"], (0, 250, 500), f"{name}:{move.get('id')}")
                    if kind == "super":
                        self.assertIn(move["cost"], (1000, 3000), f"{name}:{move.get('id')}")
                    target = balance._target_damage(move, arch, b)
                    total = balance.move_damage(move)
                    if target is not None and total > 0:
                        self.assertLessEqual(abs(total - target), 1.0,
                                             f"{name}:{move.get('id')} {total} != {target}")
                    for hit in move.get("hits") or []:
                        if "hitstun" in hit:
                            self.assertTrue(12 <= hit["hitstun"] <= 24, f"{name}:{move.get('id')}")
                for form in (doc.get("abilities") or {}).get("forms") or []:
                    if "character" not in form:
                        if isinstance(form.get("attack"), (int, float)):
                            self.assertTrue(1.10 <= form["attack"] <= 1.35, f"{name}:{form.get('id')}")
                        if isinstance(form.get("defense"), (int, float)):
                            self.assertTrue(1.10 <= form["defense"] <= 1.30, f"{name}:{form.get('id')}")

    def test_new_inputs_do_not_conflict_with_any_command(self):
        for name, (doc, _anims, _sounds) in self.entries.items():
            with self.subTest(name):
                expected = R.new_moves(name, doc)
                new_ids = {m["id"] for m in expected}
                taken = []
                for move in doc.get("moves") or []:
                    if move.get("id") in new_ids:
                        continue
                    if move.get("input"):
                        taken.append(inputs.parse(move["input"]))
                for form in (doc.get("abilities") or {}).get("forms") or []:
                    for move in form.get("moves") or []:
                        if move.get("input"):
                            taken.append(inputs.parse(move["input"]))
                for value in (doc.get("abilities") or {}).values():
                    if isinstance(value, dict) and isinstance(value.get("input"), str):
                        taken.append(inputs.parse(value["input"]))
                for command in (doc.get("scripts") or {}).get("commands") or []:
                    if isinstance(command, dict) and command.get("input"):
                        taken.append(inputs.parse(command["input"]))
                text = ((doc.get("mugen") or {}).get("cmd") or {}).get("text") or ""
                import re
                taken += [inputs.parse(c) for c in re.findall(r"(?im)^\s*command\s*=\s*([^\r\n]+)", text)]
                retired = {gone.lower() for gone in (doc.get("mugen") or {}).get("retired") or []}
                for own, command in re.findall(r'(?im)^\s*name\s*=\s*"([^"\r\n]*)"[^\r\n]*[\r\n]+\s*command\s*=\s*([^\r\n]+)', text):
                    if own.lower() in retired:
                        taken.remove(inputs.parse(command))
                taken = [t for t in taken if t[0] and t[1]]
                moves = {m.get("id"): m for m in doc.get("moves") or []}
                for spec in expected:
                    ours = inputs.parse(moves[spec["id"]]["input"])
                    self.assertFalse(any(ours == t or inputs.steals(ours, t) for t in taken),
                                     f"{name}:{spec['id']} {moves[spec['id']]['input']} conflicts")

    def test_every_form_chain_progresses_without_breaking_the_290_summit(self):
        summit = R.LEVELS["Goku_UI"]["level"]
        for name, (doc, _anims, _sounds) in self.entries.items():
            with self.subTest(name):
                own = [f for f in (doc.get("abilities") or {}).get("forms") or [] if "character" not in f]
                if not own:
                    continue
                attacks, defenses = [], []
                for form in own:
                    attack, defense = form.get("attack"), form.get("defense")
                    self.assertIsInstance(attack, (int, float), f"{name}:{form.get('id')} attack")
                    self.assertIsInstance(defense, (int, float), f"{name}:{form.get('id')} defense")
                    self.assertTrue(1.10 <= attack <= 1.35, f"{name}:{form.get('id')} attack {attack}")
                    self.assertTrue(1.10 <= defense <= 1.30, f"{name}:{form.get('id')} defense {defense}")
                    attacks.append(attack)
                    defenses.append(defense)
                if not name.startswith("Goku_"):
                    self.assertEqual(attacks, sorted(set(attacks)), f"{name}: attack chain {attacks}")
                    self.assertEqual(defenses, sorted(set(defenses)), f"{name}: defense chain {defenses}")
                    self.assertLess(doc["stats"]["attack"] * max(attacks), summit,
                                    f"{name}: final form eclipses Goku UI")

    def test_form_chain_fits_in_the_power_bar(self):
        for name, (doc, _anims, _sounds) in self.entries.items():
            with self.subTest(name):
                forms = (doc.get("abilities") or {}).get("forms") or []
                for form in forms:
                    cost = form.get("cost")
                    self.assertIsInstance(cost, (int, float), f"{name}:{form.get('id')} cost")
                    self.assertGreater(cost, 0, f"{name}:{form.get('id')} cost")
                total = sum(form["cost"] for form in forms)
                self.assertLessEqual(total, doc["stats"]["power"],
                                     f"{name}: {total} meter buys every form and a full bar holds {doc['stats']['power']}")

    def test_every_move_reference_exists_in_the_pack(self):
        for name, (doc, anims, sounds) in self.entries.items():
            with self.subTest(name):
                all_moves = [*(doc.get("moves") or []),
                             *(m for f in (doc.get("abilities") or {}).get("forms") or [] for m in f.get("moves") or [])]
                for move in all_moves:
                    if move.get("anim") is not None:
                        self.assertIn(str(move["anim"]), anims, f"{name}:{move.get('id')}")
                    for vfx in move.get("vfx") or []:
                        self.assertIn(str(vfx.get("anim")), anims, f"{name}:{move.get('id')}")
                    projectiles = move.get("projectile") or []
                    if isinstance(projectiles, dict):
                        projectiles = [projectiles]
                    for projectile in projectiles:
                        for key in ("anim", "hitAnim"):
                            if projectile.get(key) is not None:
                                self.assertIn(str(projectile[key]), anims, f"{name}:{move.get('id')}")
                    for sound in move.get("sounds") or []:
                        if not sound.get("fight"):
                            self.assertIn(tuple(sound["snd"]), sounds, f"{name}:{move.get('id')}")

    def test_sources_carry_the_same_budget_and_new_moves(self):
        import tomllib
        specs = glob.glob(os.path.join(ROOT, "tools", "native", "specs", "*.toml"))
        for path in specs:
            name = os.path.basename(path)[:-5]
            if name not in self.entries:
                continue
            doc = self.entries[name][0]
            with open(path, encoding="utf-8") as fh:
                spec = tomllib.loads(fh.read())
            block = spec.get("balance")
            self.assertIsInstance(block, dict, name)
            self.assertEqual(block["life"], doc["stats"]["life"], name)
            self.assertEqual(block["attack"], doc["stats"]["attack"], name)
            self.assertEqual(block["defense"], doc["stats"]["defense"], name)
        for path in glob.glob(os.path.join(ROOT, "tools", "kits3d", "*.json")):
            with open(path, encoding="utf-8") as fh:
                kit = json.load(fh)
            if "id" not in kit:
                continue
            match = next((n for n in self.entries if n.lower() == kit["id"] or n.lower().startswith(kit["id"] + "_")), None)
            if match:
                doc = self.entries[match][0]
                self.assertEqual(kit["stats"], doc["stats"], match)
                self.assertEqual(len(kit["moves"]), len(doc["moves"]), match)


if __name__ == "__main__":
    unittest.main()
