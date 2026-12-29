"""Dialogue the author drew as pictures: one language, one corner, whoever speaks. The balloons of the game replace it."""

PAINTED = {
    "Goku_SSJ4_Vision": ("191", "192", "193", "194", "199", "13101"),
    "Vegeta_HD": ("159998", "159999"),
    "Vegeta_HD3": ("192", "193", "194"),
    "Vegeta_SSJ4": ("192", "193", "194"),
}


def quiet(name, layer):
    """The same layer with those animations empty; they keep their length, because the author's script counts it."""
    wanted = PAINTED.get(name, ())
    if not wanted:
        return layer
    anims = dict(layer["mugen"]["anims"])
    for number in wanted:
        blank = [{"g": -1, "i": -1, "t": frame["t"]} for frame in anims[number]["frames"]]
        anims[number] = {**anims[number], "frames": blank}
    return {**layer, "mugen": {**layer["mugen"], "anims": anims}}
