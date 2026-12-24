"""Pixel effects shared by every converted fighter, drawn by the engine from a few numbers (no image files)."""

LOOP = (0, 0.25, 0.5, 0.75)
ONCE = (0, 0.16, 0.33, 0.5, 0.68, 0.86)
HUM = (0, 0.2, 0.4, 0.6, 0.8)
RISE = (0.08, 0.2, 0.36, 0.46, 0.56, 0.46)


class Effects:
    """Collects the effect animations a fighter really uses, sized to its body."""

    def __init__(self, element, color, size, blade):
        self.element, self.color, self.size, self.blade = element, color, size, blade
        self.anims = {}

    def _add(self, name, phases, shape, size, ticks, length=None, nohit=False, loop=None, element=None, color=None):
        element, color = element or self.element, color or self.color
        key = "_".join(str(p) for p in (name, element if element != self.element else "", color.strip("#") if color != self.color else "") if p)
        if key not in self.anims:
            effect = {"type": "pixel", "shape": shape, "element": element, "color": color, "size": max(4, round(size * self.size))}
            if length:
                effect["length"] = round(length * self.size)
            if nohit:
                effect["nohit"] = True
            anim = {"frames": [{"effect": dict(effect, phase=p), "ticks": ticks} for p in phases]}
            if loop is not None:
                anim["loop"] = loop
            self.anims[key] = anim
        return key

    def flying(self, shape="orb", size=13, **tint):
        return self._add(f"{shape}{size}", LOOP, shape, size, 3, loop=0, **tint)

    def beam(self, size=15, length=240, **tint):
        return self._add(f"beam{size}x{length}", LOOP, "beam", size, 3, length, loop=0, **tint)

    def pillar(self, size=24, length=150, **tint):
        return self._add(f"rise{size}x{length}", RISE, "pillar", size, 3, length, loop=2, **tint)

    def bolt(self, size=18, length=220, **tint):
        return self._add(f"strike{size}x{length}", ONCE, "bolt", size, 3, length, **tint)

    def nova(self, size=60, **tint):
        return self._add(f"nova{size}", ONCE, "ring", size, 4, **tint)

    def show(self, name, **tint):
        """Effects that only decorate a move."""
        shape, size, ticks, length = {
            "charge": ("charge", 12, 3, None), "gather": ("charge", 30, 3, None),
            "slash": ("slash", 34, 2, None), "cleave": ("slash", 52, 2, None),
            "hit": ("impact", 20, 3, None), "drop": ("impact", 15, 2, None), "blast": ("impact", 36, 3, None),
            "ring": ("ring", 26, 2, None), "wide": ("ring", 54, 3, None),
            "dust": ("dust", 16, 3, None), "vortex": ("vortex", 24, 2, 110),
            "column": ("pillar", 24, 3, 170), "sky": ("bolt", 18, 3, 200),
        }[name]
        if name == "dust":
            tint = {"element": "earth", "color": "#c8b090"}
        phases, loop = (HUM, 0) if shape == "charge" else (ONCE, None)
        return self._add(f"fx_{name}", phases, shape, size, ticks, length, nohit=True, loop=loop, **tint)

    def burst(self):
        return self.show({"lightning": "sky", "wind": "vortex", "water": "vortex"}.get(self.element, "column"))
