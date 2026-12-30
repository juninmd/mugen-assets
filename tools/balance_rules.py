"""Shared balance budgets, archetypes and deterministic new-ability names for the UMF roster."""
import os
import re
import tomllib
import unicodedata

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "levels.toml"), "rb") as _fh:
    LEVELS = tomllib.load(_fh)
# A super grows less than a blow with the level: a full bar must not be worth two whole lives.
SUPER_CURVE = 0.75

BOSS = {"Oboro", "Darkseid", "Madara_Revived", "Thanos", "doomsday", "Goku_SSJ4_Vision"}
GLASS = {"Akio", "Ichigo3D", "TheFlashnew52", "Suzume", "Jin"}
RUSHDOWN = {
    "BlackPanther", "Byakuren", "Buckus_Asura", "Buckus_Axel", "Buckus_Dudley", "Buckus_Eins",
    "Buckus_Ghostkick", "Buckus_Marrow", "Buckus_Scorp", "Buckus_Sean", "Buckus_Yang", "Buckus_Yun",
    "Carnage", "Goku_Blue", "Goku_SS2", "Kaname", "Kid_Buu", "Lian", "Marlow", "Minato", "MvC2_Iori",
    "MvC_Harley_Quinn", "Naruto_Start", "Nightwing_MvC", "Sasuke_Akatsuki", "Shion", "Spiderman",
    "Supergirl", "Trunks_Future_SS", "Volta", "Wolverine",
}
BRUISER = {
    "Bruno", "Buckus_Haggar", "Buckus_Ortega", "Choujin_Android16", "Choujin_MrSatan", "Daichi",
    "Garan", "IncredibleHulk", "bane", "Venom", "Vespera",
}
ZONER = {
    "Batman_Rebirth", "BlackWidow", "Buckus_Cyclops", "Buckus_Gambit", "Buckus_Tiger",
    "Choujin_Biohazard", "Choujin_Bristol", "Choujin_Daimaoh", "Choujin_DrGero", "Cyclops", "Deadpool",
    "Deidara", "DoctorStrange", "Doctor_Doom", "Freezer_4_Form", "Ghost_Rider", "Goku_SS3",
    "GreenArrow_G", "Haruki", "Hawkeye", "Hiruzen", "Ironman", "Itachi", "JohnStewartwil", "Krilin",
    "Magneto", "MvC2_Cyborg", "MvC2_Sonson", "MvC_DeathstrokeEO", "Obito", "Orochimaru", "Pain",
    "Piccolo", "Silver_surfer", "Storm", "Sylene", "The_Joker", "Tobirama", "Valdric", "Vegeta_HD",
    "Vegeta_HD3", "Vegeta_Majin", "blackadam",
}
NPC = {"NPC_Brute", "NPC_Colossus", "NPC_Phantom", "NPC_Razor", "NPC_Spitfire"}

# Every budget is inclusive. Speeds are the fighter's own units used by stats.walk/run/jump.
ARCHETYPES = {
    "allrounder": {
        "life": (990, 1060), "attack": (100, 106), "defense": (100, 104),
        "walk_fwd": (3.1, 3.8), "walk_back": (2.6, 3.2), "run_fwd": (6.4, 7.6), "run_back": (4.8, 5.8),
        "jump_y": (-9.4, -8.8), "air_jumps": 1, "air_dashes": 1, "speed": (1.0, 1.12),
        "meter_regen": 0.40, "special_mult": 1.00, "super_mult": 1.00, "normal_mult": 1.00,
    },
    "rushdown": {
        "life": (930, 1000), "attack": (104, 110), "defense": (94, 99),
        "walk_fwd": (3.8, 4.6), "walk_back": (2.8, 3.4), "run_fwd": (7.8, 9.0), "run_back": (5.4, 6.6),
        "jump_y": (-9.8, -9.0), "air_jumps": 1, "air_dashes": 2, "speed": (1.08, 1.20),
        "meter_regen": 0.45, "special_mult": 0.94, "super_mult": 0.94, "normal_mult": 0.96,
    },
    "glass": {
        "life": (880, 950), "attack": (112, 120), "defense": (90, 95),
        "walk_fwd": (4.2, 5.2), "walk_back": (3.0, 3.8), "run_fwd": (9.0, 10.5), "run_back": (6.0, 7.4),
        "jump_y": (-10.0, -9.2), "air_jumps": 2, "air_dashes": 2, "speed": (1.12, 1.25),
        "meter_regen": 0.50, "special_mult": 1.12, "super_mult": 1.14, "normal_mult": 1.06,
    },
    "bruiser": {
        "life": (1120, 1280), "attack": (108, 118), "defense": (104, 112),
        "walk_fwd": (2.6, 3.3), "walk_back": (2.0, 2.7), "run_fwd": (5.2, 6.4), "run_back": (3.8, 4.8),
        "jump_y": (-9.0, -8.2), "air_jumps": 0, "air_dashes": 0, "speed": (0.92, 1.04),
        "meter_regen": 0.28, "special_mult": 1.10, "super_mult": 1.12, "normal_mult": 1.10,
    },
    "zoner": {
        "life": (970, 1040), "attack": (98, 106), "defense": (98, 102),
        "walk_fwd": (2.8, 3.5), "walk_back": (2.3, 3.0), "run_fwd": (6.0, 7.2), "run_back": (4.4, 5.4),
        "jump_y": (-9.4, -8.8), "air_jumps": 1, "air_dashes": 1, "speed": (1.0, 1.10),
        "meter_regen": 0.32, "special_mult": 0.96, "super_mult": 1.00, "normal_mult": 0.98,
    },
    "boss": {
        "life": (1400, 1550), "attack": (112, 122), "defense": (108, 114),
        "walk_fwd": (2.4, 3.2), "walk_back": (2.0, 2.8), "run_fwd": (5.4, 6.8), "run_back": (4.2, 5.2),
        "jump_y": (-9.2, -8.4), "air_jumps": 1, "air_dashes": 1, "speed": (1.0, 1.18),
        "meter_regen": 0.24, "special_mult": 1.05, "super_mult": 1.10, "normal_mult": 1.05,
    },
    "npc": {
        "life": (500, 1300), "attack": (75, 100), "defense": (92, 108),
        "walk_fwd": (1.7, 3.0), "walk_back": (1.5, 2.5), "run_fwd": (3.5, 6.5), "run_back": (2.8, 5.0),
        "jump_y": (-9.2, -7.5), "air_jumps": (0, 1), "air_dashes": (0, 1), "speed": (0.90, 1.25),
        "meter_regen": 0.15, "special_mult": 0.85, "super_mult": 0.90, "normal_mult": 0.85,
    },
}

# Oboro closes the arcade ladder: he keeps the budget of a boss, but outruns and outhits the whole original roster.
OWN_BUDGETS = {
    "Oboro": {
        "attack": (205, 215), "walk_fwd": (5.4, 5.6), "run_fwd": (10.6, 11.0), "run_back": (6.6, 7.4), "speed": (1.4, 1.4),
    },
}

TIERS = {
    "normal_light": 24.0, "normal_medium": 46.0, "normal_heavy": 70.0,
    "combo_light": 28.0, "combo_medium": 32.0, "combo_heavy": 48.0,
    "special_free": 84.0, "special_ex": 128.0, "escape": 34.0,
    "super": 330.0, "ult": 760.0, "throw": 85.0,
}
POWER_MAX = 3000
SUMMIT = 290.0
FORM_CEILING = 289.9
FORM_ATTACK = (1.10, 1.35)
FORM_DEFENSE = (1.10, 1.30)
MOTIFS = {
    "fire": "Ember", "water": "Tide", "lightning": "Volt", "ice": "Frost", "earth": "Stone",
    "wind": "Gale", "light": "Radiance", "shadow": "Umbra", "dark": "Umbra", "ki_blaze": "Blaze",
    "neutral": "Spirit", "ki": "Spirit",
}
SIGNATURE_ATTACK_MAX = 2.0
SIGNATURE_DEFENCE_MAX = 1.5
SIGNATURE_SPEED_MAX = 1.25
# Named momentum passives of the converted flagships: the HUD meter fills on hits and specials,
# decays when idle and grants three escalating tiers. Attack tiers are capped by signature_of()
# so no fighter passes the 290 summit.
SIGNATURES = {
    "Darkseid": {
        "name": "Anti-Life Equation", "max": 100,
        "gainHit": 18, "gainSpecial": 12, "gainHurt": 8,
        "decayDelaySeconds": 4.0, "decayPerSecond": 8, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.06, "defence": 1.03, "speed": 1.0},
            {"at": 67, "attack": 1.13, "defence": 1.06, "speed": 1.0},
            {"at": 100, "attack": 1.21, "defence": 1.10, "speed": 1.02},
        ],
    },
    "Madara_Revived": {
        "name": "Rinnegan", "max": 100,
        "gainHit": 18, "gainSpecial": 14, "gainHurt": 3,
        "decayDelaySeconds": 1.5, "decayPerSecond": 8, "drainOnSuper": True, "riskPerSecond": 14,
        "tiers": [
            {"at": 40, "attack": 1.08, "defence": 1.02, "speed": 1.03},
            {"at": 75, "attack": 1.18, "defence": 1.05, "speed": 1.06},
            {"at": 100, "attack": 1.30, "defence": 1.08, "speed": 1.10},
        ],
    },
    "Thanos": {
        "name": "Infinity Gauntlet", "max": 100,
        "gainHit": 18, "gainSpecial": 12, "gainHurt": 4,
        "decayDelaySeconds": 3.5, "decayPerSecond": 9, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.07, "defence": 1.04, "speed": 1.0},
            {"at": 67, "attack": 1.14, "defence": 1.08, "speed": 1.0},
            {"at": 100, "attack": 1.22, "defence": 1.12, "speed": 1.0},
        ],
    },
    "Naruto_Sennin": {
        "name": "Sage Mode", "max": 100,
        "gainHit": 16, "gainSpecial": 13, "gainHurt": 5,
        "decayDelaySeconds": 2.5, "decayPerSecond": 12, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.10, "defence": 1.04, "speed": 1.06},
            {"at": 67, "attack": 1.22, "defence": 1.08, "speed": 1.10},
            {"at": 100, "attack": 1.36, "defence": 1.12, "speed": 1.14},
        ],
    },
    "Vegeta_SSJ4": {
        "name": "Saiyan Pride", "max": 100,
        "gainHit": 25, "gainSpecial": 14, "gainHurt": 4,
        "decayDelaySeconds": 2.2, "decayPerSecond": 10, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.18, "defence": 1.02, "speed": 1.05},
            {"at": 67, "attack": 1.40, "defence": 1.05, "speed": 1.10},
            {"at": 100, "attack": 1.72, "defence": 1.08, "speed": 1.16},
        ],
    },
    "Ironman": {
        "name": "Arc Reactor", "max": 100,
        "gainHit": 12, "gainSpecial": 16, "gainHurt": 3,
        "decayDelaySeconds": 2.5, "decayPerSecond": 12, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.08, "defence": 1.05, "speed": 1.0},
            {"at": 67, "attack": 1.18, "defence": 1.10, "speed": 1.0},
            {"at": 100, "attack": 1.30, "defence": 1.15, "speed": 1.04},
        ],
    },
    "TheFlashnew52": {
        "name": "Speed Force", "max": 100,
        "gainHit": 16, "gainSpecial": 12, "gainHurt": 2,
        "decayDelaySeconds": 1.8, "decayPerSecond": 15, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.10, "defence": 1.0, "speed": 1.10},
            {"at": 67, "attack": 1.22, "defence": 1.0, "speed": 1.18},
            {"at": 100, "attack": 1.36, "defence": 1.0, "speed": 1.25},
        ],
    },
    "Spiderman": {
        "name": "Spider-Sense", "max": 100,
        "gainHit": 18, "gainSpecial": 10, "gainHurt": 6,
        "decayDelaySeconds": 1.5, "decayPerSecond": 16, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.08, "defence": 1.0, "speed": 1.05},
            {"at": 67, "attack": 1.16, "defence": 1.03, "speed": 1.09},
            {"at": 100, "attack": 1.26, "defence": 1.06, "speed": 1.14},
        ],
    },
    "Batman_Rebirth": {
        "name": "Preparedness", "max": 100,
        "gainHit": 12, "gainSpecial": 15, "gainHurt": 4,
        "decayDelaySeconds": 2.6, "decayPerSecond": 11, "drainOnSuper": True,
        "tiers": [
            {"at": 34, "attack": 1.06, "defence": 1.05, "speed": 1.0},
            {"at": 67, "attack": 1.14, "defence": 1.12, "speed": 1.0},
            {"at": 100, "attack": 1.24, "defence": 1.20, "speed": 1.03},
        ],
    },
}
TEMPLATES = {
    "allrounder": ("{} {} Step", "{} {} Art"),
    "rushdown": ("{} {} Rush", "{} {} Tempest"),
    "glass": ("{} {} Flurry", "{} {} Overdrive"),
    "bruiser": ("{} {} Breaker", "{} {} Quake"),
    "zoner": ("{} {} Lance", "{} {} Judgement"),
    "boss": ("{} {} Decree", "{} {} Cataclysm"),
    "npc": ("{} {} Strike", "{} {} Burst"),
}


def drawn_stature(known):
    """Height the game gives to the whole standing pose, or None for the standard one."""
    if "stature" in known or "overhead" in known:
        return round(known.get("stature", 1) / (1 - known.get("overhead", 0)), 3)
    return None


def form_curve(level, count):
    """Attack and defense of each own form, climbing from 1.10 to a cap that stays under the summit."""
    if count <= 0:
        return []
    top_attack = min(FORM_ATTACK[1], FORM_CEILING / level) if level else FORM_ATTACK[1]
    top_attack = int(top_attack * 1000) / 1000
    top_defense = min(FORM_DEFENSE[1], top_attack + 0.05)
    top_defense = int(top_defense * 1000) / 1000
    if count == 1:
        return [(top_attack, top_defense)]
    steps = count - 1
    return [(round(FORM_ATTACK[0] + (top_attack - FORM_ATTACK[0]) * i / steps, 3),
             round(FORM_DEFENSE[0] + (top_defense - FORM_DEFENSE[0]) * i / steps, 3))
            for i in range(count)]


def signature_of(name, level):
    """Signature passive of a fighter, with its attack tiers capped so no blow passes the summit."""
    base = SIGNATURES.get(name)
    if not base:
        return None
    cap = min(SIGNATURE_ATTACK_MAX, FORM_CEILING / level) if level else SIGNATURE_ATTACK_MAX
    tiers = []
    for tier in base["tiers"]:
        attack = min(tier.get("attack", 1.0), cap)
        tiers.append({
            "at": tier["at"],
            "attack": int(attack * 1000) / 1000,
            "defence": min(tier.get("defence", 1.0), SIGNATURE_DEFENCE_MAX),
            "speed": min(tier.get("speed", 1.0), SIGNATURE_SPEED_MAX),
        })
    rule = {key: value for key, value in base.items() if key != "tiers"}
    rule["tiers"] = tiers
    return rule


def slug(name):
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_")


def classify(name, doc):
    if name in NPC or doc.get("npc"):
        return "npc"
    tags = (doc.get("profile") or {}).get("tags") or []
    if name in BOSS or doc.get("boss") or "boss" in tags:
        return "boss"
    if name in GLASS:
        return "glass"
    if name in RUSHDOWN:
        return "rushdown"
    if name in BRUISER:
        return "bruiser"
    if name in ZONER:
        return "zoner"
    return "allrounder"


def budget_of(name, doc):
    """The budget of the class, with the strength of the universe in place of the one of the class."""
    known = LEVELS.get(name)
    if not known:
        return {**ARCHETYPES[classify(name, doc)], **OWN_BUDGETS.get(name, {})}
    budget = ARCHETYPES[known.get("budget") or classify(name, doc)]
    return {**budget, "attack": (known["level"], known["level"]), "level": known["level"] / 100, "strength": attack_constant(known) / 100 * known.get("script", 1.0)}


def attack_constant(known):
    """The `data.attack` the fight multiplies every blow of a converted fighter by."""
    return round(known["level"] * known["gain"])


def motif(doc):
    element = doc.get("element")
    if not element:
        awakening = doc.get("awakening") or {}
        element = awakening.get("element")
    return MOTIFS.get(element, "Spirit")


def new_moves(name, doc):
    """The two deterministic new abilities of a fighter: a special and a super."""
    arch = classify(name, doc)
    who = doc.get("name") or name.replace("_", " ")
    word = motif(doc)
    special_name, super_name = LEVELS.get(name, {}).get("signature") or [text.format(who, word) for text in TEMPLATES[arch]]
    return [
        {"kind": "special", "name": special_name, "id": slug(special_name), "cost": 0},
        {"kind": "super", "name": super_name, "id": slug(super_name), "cost": 1000},
    ]
