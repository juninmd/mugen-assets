"""Extra shades between the colors of a fighter, written on palette entries nobody uses."""
import numpy as np

ENTRIES = 256
LUMA = np.array([0.299, 0.587, 0.114])


def read_act(path):
    return np.frombuffer(path.read_bytes()[:768], np.uint8).reshape(ENTRIES, 3)[::-1].copy()


def write_act(path, colors):
    path.write_bytes(colors[::-1].tobytes())


class Shades:
    """Each ramp goes from its lightest to its darkest entry; `free` is the first unused entry."""

    def __init__(self, recipe):
        spare = iter(range(recipe["free"][0], recipe["free"][1] + 1))
        steps = recipe["steps"]
        self.ramps = recipe["ramps"]
        self.mixes, self.segments = [], []
        for name, ramp in self.ramps.items():
            for light, dark in zip(ramp, ramp[1:]):
                entries = [light, dark]
                for step in range(1, steps + 1):
                    entry = next(spare)
                    entries.append(entry)
                    self.mixes.append((entry, light, dark, step / (steps + 1)))
                self.segments.append((name, light, dark, entries))
        sheen = recipe.get("sheen", {})
        self.sheen = {int(entry): color for entry, color in sheen.get("colors", {}).items()}
        self.sheen_below = sheen.get("below", 0)
        self.alias = {entry: next(spare) for entry in self.sheen}

    def grow(self, colors, sheen=True):
        base = colors.astype(float)
        if sheen and all(colors[entry].max() < self.sheen_below for entry in self.sheen):
            for entry, color in self.sheen.items():
                base[entry] = color
        grown = colors.astype(float)
        for entry, light, dark, part in self.mixes:
            grown[entry] = base[light] * (1 - part) + base[dark] * part
        for entry, alias in self.alias.items():
            grown[alias] = base[entry]
        return np.round(grown).astype(np.uint8)

    def allowed(self, near):
        """Entries a pixel may take: the ones around it plus the shades of the ramps they belong to."""
        allowed = set(near)
        for name, light, dark, entries in self.segments:
            if light in near and dark in near or (name in SOFT and (light in near or dark in near)):
                allowed.update(entries)
        return np.array(sorted(allowed))


SOFT = ("red", "pants", "skin")
