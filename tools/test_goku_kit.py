import json
import re
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERLAYS = ROOT / "tools" / "overlays"
EXTRA = json.loads((OVERLAYS / "goku_ssj4_extra.json").read_text(encoding="utf-8"))
COMMANDS = EXTRA["scripts"]["commands"]
SCRIPTS = "\n".join((OVERLAYS / name).read_text(encoding="utf-8") for name in EXTRA["scripts"]["cns"])


def repeated(values):
    return [value for value, times in Counter(values).items() if times > 1]


class GokuKit(unittest.TestCase):
    def test_every_ability_has_one_input_and_every_input_one_ability(self):
        moves = [command for command in COMMANDS if "state" in command]
        self.assertEqual(repeated(command["name"] for command in COMMANDS), [])
        self.assertEqual(repeated(command["input"] for command in moves), [])
        self.assertEqual(repeated(command["state"] for command in moves), [])
        self.assertEqual(repeated(command["display"] for command in moves), [])

    def test_every_listed_state_exists_and_no_state_is_written_twice(self):
        states = [int(number) for number in re.findall(r"^\[Statedef (\d+)\]", SCRIPTS, re.M)]
        self.assertEqual(repeated(states), [])
        original = {1350, 1600}
        missing = {command["state"] for command in COMMANDS if "state" in command} - set(states) - original
        self.assertEqual(missing, set())

    def test_the_overlay_never_waits_for_a_retired_command(self):
        for name in EXTRA["mugenRetired"]:
            self.assertNotIn(f'"{name}"', SCRIPTS)

    def test_there_are_two_kamehamehas(self):
        names = [command["display"] for command in COMMANDS if "Kamehameha" in command.get("display", "")]
        self.assertEqual(names, ["Kamehameha Instantâneo", "Super Kamehameha (hold)"])


if __name__ == "__main__":
    unittest.main()
