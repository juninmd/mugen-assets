"""Cycles made from finished drawings: dizziness, taunt, victory, defeat and falls. No new art."""
import motion
from kit import loose, sprite
from recipe import names


def dizzy(doc, sheet):
    """When a fighter has a custom dizzy0 sprite, sway dizzyL/dizzyR from it instead of hitLightRecoil."""
    if "dizzy0" not in sheet.art:
        return
    src = sheet.art["dizzy0"]
    floor, unit = sheet.floor("dizzy0"), sheet.unit("dizzy0")
    sheet.add("dizzyL", motion.bend(src, floor, lean=-0.04, breathe=1.5, unit=unit), "dizzy0")
    sheet.add("dizzyR", motion.bend(src, floor, lean=0.04, breathe=1.5, unit=unit), "dizzy0")
    doc["anims"]["dizzy"] = {"frames": [loose(f) for f in ("dizzyL*10", "dizzy0*8", "dizzyR*10", "dizzy0*8")]}


def cycle(doc, name, frames, loop=None):
    """Write an animation from short frames. `loop` is the frame it goes back to after the last one."""
    doc["anims"][name] = {"frames": [loose(f) for f in frames]} | ({} if loop is None else {"loop": loop})


def endings(doc, sheet):
    """Taunt, victory, defeat and falls: a way in, then breathing, instead of one still or two poses that blink."""
    def make(new, src, **how):
        sheet.add(new, motion.bend(sheet.art[src], sheet.floor(src), unit=sheet.unit(src), **how), src)

    anims = doc["anims"]
    if "taunt" in anims and "tauntPose" in sheet.art:
        make("taunt_in", "tauntPose", lean=-.03, squash=.965)
        make("taunt_b", "tauntPose", breathe=2.4, lean=.005)
        cycle(doc, "taunt", ["taunt_in*4", "tauntPose*7", "taunt_b*7", "tauntPose*6", "idle0*4"])
    if names(anims["win"]["frames"]) == ["win0", "win1"]:
        make("win1_in", "win1", lean=-.025, squash=.97)
        make("win1_b", "win1", breathe=1.4)
        make("win1_c", "win1", breathe=2.8, lean=.004)
        cycle(doc, "win", ["win0*14", "win1_in*3", "win1*14", "win1_b*9", "win1_c*12", "win1_b*9"], 2)
    last = names(anims["lose"]["frames"])
    if last == ["lose"]:
        make("lose_in", "lose", lean=-.03, squash=1.02)
        make("lose_b", "lose", breathe=-1.2, squash=.99)
        make("lose_c", "lose", breathe=-2.4, squash=.98, lean=.004)
        cycle(doc, "lose", ["lose_in*4", "lose*14", "lose_b*8", "lose_c*12", "lose_b*8"], 1)
    fall, down = names(anims["trip"]["frames"])[-1], names(anims["bounce"]["frames"])[-1]
    if names(anims["trip"]["frames"])[0] == fall:
        make("trip_in", fall, lean=-.05, squash=.97)
        cycle(doc, "trip", ["trip_in*4", f"{fall}*-1"])
    make("bounce_in", down, squash=.9)
    cycle(doc, "bounce", ["bounce_in*3", f"{down}*-1"])
    flat = names(anims["lieDown"]["frames"])
    if len(flat) == 1:
        make("lie_in", flat[0], squash=.9)
        cycle(doc, "lieDown", ["lie_in*3", f"{flat[0]}*-1"])


def oboro(doc, sheet):
    """Upgrade Oboro's reused combat and core cycles with hand-drawn extra sprites and motion in-betweens."""
    anims = doc["anims"]

    def make(new, src, **kw):
        if src in sheet.art and new not in sheet.art:
            sheet.add(new, motion.bend(sheet.art[src], sheet.floor(src), unit=sheet.unit(src), **kw), src)

    def make_variants(stem):
        if stem not in sheet.art:
            return
        src = sheet.art[stem]
        floor, unit = sheet.floor(stem), sheet.unit(stem)
        for suffix, kw in (("_pre", {"lean": -0.035, "squash": 0.96}), ("_hold", {"lean": 0.02, "squash": 0.985}), ("_out", {"lean": -0.015, "squash": 0.99})):
            if stem + suffix not in sheet.art:
                sheet.add(stem + suffix, motion.bend(src, floor, unit=unit, **kw), stem)

    # Core fluid cycles (uses drawn extras when present, falls back to motion.bend)
    if "jumpDown0" in sheet.art and "jumpDown1" in sheet.art:
        anims["jumpDown"] = {"frames": [loose(f) for f in ("jumpDown0*4", "jumpDown1*4", "jumpDown*-1")]}
    if "taunt_in" in sheet.art and "taunt_out" in sheet.art and "tauntPose" in sheet.art:
        anims["taunt"] = {"frames": [loose(f) for f in ("taunt_in*6", "tauntPose*18", "taunt_out*8", "idle0*4")]}
    if "draw0" in sheet.art and "draw" in anims:
        anims["draw"] = {"frames": [loose("draw0*-1")]}
    if "win0" in sheet.art and "win1" in sheet.art and "win" in anims:
        make("win0_b", "win0", breathe=2.2, lean=0.008)
        make("win1_b", "win1", breathe=2.6, lean=0.006)
        anims["win"] = {"frames": [loose(f) for f in ("win0*10", "win0_b*10", "win1*12", "win1_b*12")]}
    if "lose" in sheet.art and "lose" in anims:
        make("lose_a", "lose", lean=-0.035, squash=0.98)
        make("lose_b", "lose", lean=0.025, squash=0.96)
        make("lose_c", "lose", lean=0.015, squash=0.94)
        anims["lose"] = {"frames": [loose(f) for f in ("lose_a*8", "lose_b*8", "lose*10", "lose_c*10", "lose*-1")]}
    if "intro0" in sheet.art and "intro1" in sheet.art and "intro" in anims:
        make("intro0_b", "intro0", breathe=2.5, lean=0.005)
        make("intro1_a", "intro1", lean=-0.025, squash=0.97)
        anims["intro"] = {"frames": [loose(f) for f in ("intro0*10", "intro0_b*10", "intro0*10", "intro1_a*6", "intro1*8", "idle1*5", "idle0*6")]}
    if "12_fall1" in sheet.art and "13_fall2" in sheet.art and "trip" in anims:
        make("trip_a", "12_fall1", lean=-0.06, squash=0.96)
        anims["trip"] = {"frames": [loose(f) for f in ("trip_a*3", "12_fall1*4", "13_fall2*-1")]}
    if "14_lie" in sheet.art and "lieDown" in anims:
        make("lie_a", "14_lie", squash=0.90, lean=0.015)
        make("lie_b", "14_lie", squash=0.96, lean=-0.01)
        anims["lieDown"] = {"frames": [loose(f) for f in ("lie_a*4", "lie_b*4", "14_lie*-1")]}
    if "13_fall2" in sheet.art and "bounce" in anims:
        make("bounce_s", "13_fall2", squash=0.88, lean=0.02)
        anims["bounce"] = {"frames": [loose(f) for f in ("bounce_s*3", "13_fall2*-1")]}

    # Replace reused combat poses while keeping exact frame counts and `at` indices
    remaps = [
        ("corvos", "corvos0", {"win0": "corvos0", "jab0": "corvos0_out"}),
        ("corvosEx", "corvos0", {"win0": "corvos0", "jab0": "corvos0_out"}),
        ("kageCounter", "counter0", {"guard_pre": "counter0_pre", "guard": "counter0", "crouchGuard": "counter0"}),
        ("espelhoStrike", "espelho0", {"guard_pre": "espelho0_pre", "guard": "espelho0"}),
        ("amaterasu", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("amaterasuEx", "amaterasu0", {"jab0_pre": "amaterasu0_pre", "jab0": "amaterasu0"}),
        ("seize", "seize0", {"04_special": "seize0", "05_projectile": "seize0_hold"}),
        ("tsukuyomi", "tsukuyomi0", {"15_power0_pre": "tsukuyomi0_pre", "15_power0": "tsukuyomi0", "win0": "tsukuyomi0", "win1": "tsukuyomi0_out"}),
        ("super", "susanoo0", {"16_power1_pre": "susanoo0_pre", "16_power1": "susanoo0"}),
        ("kyoka", "kyoka0", {"16_power1_pre": "kyoka0_pre", "16_power1": "kyoka0"}),
        ("kyoka", "tsukuyomi0", {"guard": "tsukuyomi0"}),
    ]
    made = set()
    for aname, stem, mapping in remaps:
        if stem not in sheet.art or aname not in anims:
            continue
        if stem not in made:
            make_variants(stem)
            made.add(stem)
        for f in anims[aname]["frames"]:
            p = sprite(f)
            if p in mapping:
                f["pose"] = mapping[p]
