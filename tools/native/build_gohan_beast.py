"""Build umf/Gohan_Beast_UMF.zip from umf/Gohan_Ultimate_UMF.zip using tools/native/repaint.py.

Gohan Beast is inspired by Goku SSJ4 Vision (3 transformation forms, high speed,
afterimage/teleport aggression) pushed further into a violent, blazing-fast,
overwhelming powerhouse with repainted silver-white hair, Demon Clan purple gi,
crimson belt/boots, and red-lightning aura effects.
"""
import copy
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import repaint  # noqa: E402

SRC_ZIP = ROOT / "umf" / "Gohan_Ultimate_UMF.zip"
DST_ZIP = ROOT / "umf" / "Gohan_Beast_UMF.zip"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)

BEAST_HAIR = ["#2e3654", "#8a96be", "#cdd6ee", "#f7f9ff"]
BEAST_LIGHTNING = ["#000000", "#3a0014", "#b0082c", "#ff1f45", "#ff96aa", "#ffffff"]
GI_DYE = {
    "235": "#7b3cc9",  # Piccolo Demon Clan purple highlight (was orange #f24400)
    "239": "#4b1d85",  # Deep purple mid-shadow (was dark red-orange #8d0b05)
    "248": "#220a42",  # Deep night violet shadow (was #3f0501)
    "243": "#ff1a35",  # Savage crimson sash/boots highlight (was blue #01189e)
    "249": "#6e0514",  # Deep blood-crimson shadow (was dark blue #000035)
}
AURA_GROUPS = [
    550, 560, 1150, 1260, 1360, 1450, 1460, 1681,
    3030, 3041, 3050, 7000, 7052, 7053, 8200, 9007, 9008, 9021, 9026,
]


def _repaint_portrait(path: Path, is_large: bool = False):
    """Recolor portrait PNG: orange gi -> purple, blue -> crimson, black hair -> shaded silver-white."""
    im = Image.open(path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    fg = arr[..., 3] > 0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]

    orig_rgb = np.array(im.convert("RGB"), dtype=np.float32)
    or_, og, ob = orig_rgb[..., 0], orig_rgb[..., 1], orig_rgb[..., 2]

    # 1) Orange/red-orange gi -> Piccolo Demon Clan purple (preserve light/shadow cleanly)
    is_gi = fg & (or_ > 55) & (or_ > og * 1.45) & (or_ > ob * 1.9) & (og < 135) & (ob < 85)
    # Exclude warm skin highlights/shadows (higher green relative to red)
    is_gi &= ~((or_ > 155) & (og > 85) & (ob > 40))
    # Exclude thin red shadow lines inside ear/mouth
    if is_large:
        h, w = fg.shape
        is_gi[:int(h * 0.50), :] &= False
        is_gi[int(h * 0.50):int(h * 0.72), int(w * 0.35):int(w * 0.80)] &= False
    if is_gi.any():
        lum = np.clip((or_[is_gi] * 0.75 + og[is_gi] * 0.25) / 255.0, 0.0, 1.0)
        arr[is_gi, 0] = np.clip(28 + lum * 110, 0, 255)
        arr[is_gi, 1] = np.clip(10 + lum * 45, 0, 255)
        arr[is_gi, 2] = np.clip(62 + lum * 165, 0, 255)

    # 2) Blue undershirt/trim (from original RGB!) -> ferocious crimson
    blue = fg & (ob > or_ + 18) & (ob > og + 14) & (ob > 35)
    if blue.any():
        lum = np.clip(ob[blue] / 255.0, 0.0, 1.0)
        arr[blue, 0] = np.clip(110 + lum * 145, 0, 255)
        arr[blue, 1] = np.clip(8 + lum * 28, 0, 255)
        arr[blue, 2] = np.clip(18 + lum * 42, 0, 255)

    # 3) Dark hair mass (keep crisp dark outlines & inner strands) -> shaded silver-white Beast hair
    h, w = fg.shape
    dark = fg & (orig_rgb.max(axis=-1) < 90) & ((orig_rgb.max(axis=-1) - orig_rgb.min(axis=-1)) < 30)
    mass = repaint.mass_of(dark)
    if is_large:
        # Keep eyebrows and eyes untouched
        mass[int(h * 0.45):, :] &= False
        # Exclude the outer 1px outline so the portrait silhouette stays crisp
        interior = repaint.shrink(mass)
        if interior.any():
            # Preserve internal strand highlights (original dark brown/grey sheen)
            inner2 = repaint.shrink(interior)
            tone = np.zeros_like(interior, dtype=np.int32)
            tone[interior] = 1
            tone[inner2] = 2
            sheen = interior & (orig_rgb.max(axis=-1) > 18)
            tone[sheen] = 3
            pal = np.array([repaint.rgb(c) for c in ["#1e2438", "#6f7ca6", "#b8c6e8", "#f0f4ff"]], dtype=np.float32)
            arr[interior, :3] = pal[tone[interior]]
            # Keep the dark border line slightly tinted cool slate
            rim = mass & ~interior
            arr[rim, :3] = np.array([22.0, 26.0, 42.0], dtype=np.float32)
    elif mass.any():
        interior = repaint.shrink(mass)
        if interior.any():
            arr[interior, :3] = np.array([218.0, 226.0, 248.0], dtype=np.float32)

    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(path, optimize=True)


def _repaint_body_hair(sprites_dir: Path, hair_ramp):
    """Recolor black hair mass (indices 250/252/254) on Gohan body sprites while keeping 1px outlines black."""
    meta = json.loads((sprites_dir / "meta.json").read_text(encoding="utf-8"))
    s0 = next(s for s in meta["sff"]["sprites"] if (s["g"], s["i"]) == (0, 0))
    body_pal = s0["pal"]
    bodies = [s["file"] for s in meta["sff"]["sprites"] if s.get("file") and s["pal"] == body_pal and s["g"] != 9000]

    # Pick 4 unused palette indices in FREE range
    taken = set()
    pics = {}
    for fn in bodies:
        im = Image.open(sprites_dir / fn)
        arr = np.array(im)
        pics[fn] = arr
        taken |= set(np.unique(arr).tolist())
    spare = [k for k in repaint.FREE if k not in taken][:len(hair_ramp)]
    if len(spare) < len(hair_ramp):
        spare = [k for k in range(180, 226) if k not in taken][:len(hair_ramp)]
    spare_arr = np.array(spare, dtype=np.uint8)

    paint_obj = repaint.Paint(str(sprites_dir), {})
    dark_idx = (250, 252, 254)
    for fn, pixels in pics.items():
        dark = np.isin(pixels, dark_idx)
        # Hair mass = pixels that survive 1px shrink + 1px dilation back inside dark
        # (eliminates thin 1px body outlines while capturing Gohan's spiky hair!)
        core = repaint.shrink(dark)
        if not core.any():
            continue
        # Grow core inside dark by 1 step to fill hair spikes, keeping lower-half outline untouched
        h = pixels.shape[0]
        # Exclude lower body dark masses (boots/belt shadow) below 48% height on tall standing poses
        hair_core = core.copy()
        if h >= 36:
            hair_core[int(h * 0.45):, :] = False
        if not hair_core.any():
            continue
        hair = repaint.grow(hair_core, dark, 2) & ~((pixels == 252) & ~repaint.grow(hair_core, dark, 1))
        # Shade: rim=0, mid=1, inner=2, original idx 250 highlight=3
        first = repaint.shrink(hair)
        second = repaint.shrink(first)
        tone = np.zeros(hair.shape, dtype=np.uint8)
        tone[first] = 1
        tone[second] = 2
        tone[hair & (pixels == 250)] = 3
        new_px = np.where(hair, spare_arr[tone], pixels)
        im = Image.open(sprites_dir / fn)
        paint_obj.write(fn, im, new_px, np.array(im.getpalette()).reshape(-1, 3))

    paint_obj.set_entries(dict(zip(spare, map(repaint.rgb, hair_ramp))))
    return spare


def _repaint_body_sprites(sprites_dir: Path):
    """Apply Gohan Beast palette: purple gi, crimson belt/boots, silver-white hair, red lightning."""
    plan = {
        "dye": GI_DYE,
        "tint": [{"groups": AURA_GROUPS, "ramp": BEAST_LIGHTNING}],
    }
    repaint.repaint(str(sprites_dir), plan)
    locks = _repaint_body_hair(sprites_dir, BEAST_HAIR)

    # Extra form palettes (act 7: Presa Carmesim, act 8: Predador Alfa)
    paint_obj = repaint.Paint(str(sprites_dir), {})
    paint_obj.locks = locks
    paint_obj.look(7, hair=["#52081a", "#a81430", "#ff2a4d", "#ffd6de"], dye={"235": "#5e1599", "243": "#ff0033"})
    paint_obj.look(8, hair=["#6e7ca8", "#b8c8ee", "#e8efff", "#ffffff"], wash=["#ff1a35", 0.14])
    paint_obj.finish()

    # Also update portrait sprites cleanly and flag rgba in meta.json
    meta_path = sprites_dir / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for s in meta["sff"]["sprites"]:
        if s["g"] == 9000 and s.get("file"):
            p = sprites_dir / s["file"]
            if p.exists():
                _repaint_portrait(p, is_large=(s["i"] in (1, 2)))
                s["rgba"] = True
    meta_path.write_text(json.dumps(meta, separators=(",", ":")), encoding="utf-8")


def _build_json(src_doc: dict) -> dict:
    """Create the violent, fast, strong Gohan Beast UMF 2 document inspired by Goku SSJ4 Vision."""
    doc = copy.deepcopy(src_doc)
    doc["id"] = "gohan_beast_umf"
    doc["name"] = "Gohan Beast"
    doc["series"] = "Dragon Ball Super"
    doc["color"] = "#dce6ff"
    doc["form"] = "Beast Awakened"
    doc["author"] = src_doc.get("author", "Mikel8888")

    # Vision-inspired, turned up to 11: blazing fast, savage, overwhelming power
    doc["stats"] = {
        "airDashes": 2,
        "airJumps": 2,
        "attack": 248,
        "defense": 118,
        "height": 40.0,
        "jump": [-10.2, -5.0, 0.0, 5.0],
        "life": 1400,
        "power": 3000,
        "run": [8.8, 7.2],
        "superDamage": 1550,
        "walk": [4.8, 4.1],
        "width": [10.0, 10.0],
    }
    doc["passives"] = {
        "meterRegen": 0.55,
        "rage": {"maxMultiplier": 1.65, "startRatio": 0.75},
    }

    # Scale MUGEN constants to match the violent, fast, strong profile
    consts = doc["mugen"]["constants"]
    consts["data.attack"] = 627.4
    consts["data.life"] = 1400.0
    consts["velocity.walk.fwd.x"] = 2.75
    consts["velocity.walk.back.x"] = -2.65
    consts["velocity.jump.fwd.x"] = 2.85
    consts["velocity.jump.back.x"] = -2.85
    consts["velocity.jump.y"] = -5.45

    doc["awakening"] = {
        "accent": "#ff1f3d",
        "color": "#dce6ff",
        "element": "lightning",
        "emblem": "wolf",
    }

    # Trilingual lore & violent battle lines
    doc["description"] = "When rage shatters every limit, Gohan becomes a silver-haired predator faster than sight and merciless in close range."
    doc["intro"] = "My turn. Don't blink."
    doc["taunt"] = "Is that all? You're too slow."
    doc["winQuote"] = "It's already over. Next."
    doc["speech"] = {
        "intro": [
            ["My turn. Don't blink.", "Minha vez. Não pisque.", "Mi turno. No parpadees."],
            ["I won't hold back anymore.", "Não vou mais me segurar.", "Ya no me voy a contener."],
        ],
        "taunt": [
            ["Is that all? You're too slow.", "Só isso? Você é lento demais.", "¿Eso es todo? Eres demasiado lento."],
            ["Come on—show me if you can survive.", "Vem—mostre se aguenta sobreviver.", "Vamos, demuestra si puedes sobrevivir."],
        ],
        "win": [
            ["It's already over. Next.", "Já acabou. Próximo.", "Ya terminó. El siguiente."],
            ["My rage moved faster than your eyes.", "Minha fúria foi mais rápida que seus olhos.", "Mi furia fue más rápida que tus ojos."],
        ],
        "low": [
            ["NOW you made me angry!", "AGORA você me deixou furioso!", "¡AHORA sí me hiciste enojar!"],
        ],
    }

    profile = doc.get("profile", {})
    profile["nation"] = "earthling"
    profile["team"] = "z_fighters"
    profile["style"] = "ki"
    profile["align"] = "hero"
    profile["tags"] = ["speed", "rushdown", "power", "ki"]
    profile["element"] = "lightning"
    profile["weak"] = "earth"
    profile["title"] = ["The Awakened Rage", "A Fúria Desperta", "La Furia Despierta"]
    profile["bio"] = [
        "When every limit snaps, silver hair erupts and crimson lightning tears the sky. Inspired by the relentless speed of Vision, this Gohan fights like a violent apex predator who ends battles before the opponent can react.",
        "Quando todo limite se rompe, o cabelo prateado explode e relâmpagos carmesim rasgam o céu. Inspirado na velocidade implacável do Vision, este Gohan luta como um predador violento que encerra o combate antes que o inimigo reaja.",
        "Cuando cada límite se rompe, el cabello plateado estalla y rayos carmesí desgarran el cielo. Inspirado en la velocidad implacable de Vision, este Gohan lucha como un depredador violento que termina la pelea antes de que el rival reaccione.",
    ]
    profile["motive"] = [
        "He felt a rift tear open with the echo of a crimson fighter and refused to let anything threaten his family again.",
        "Ele sentiu uma fenda se abrir com o eco de um guerreiro carmesim e se recusou a deixar qualquer ameaça se aproximar da família.",
        "Sintió abrirse una grieta con el eco de un guerrero carmesí y se negó a permitir que nada vuelva a amenazar a su familia.",
    ]
    doc["profile"] = profile

    # 3 Vision-inspired ferocious transformation forms
    # Borrow the red_eyed_storm super move from Gohan Ultimate's existing gohan_beast form
    orig_forms = src_doc.get("abilities", {}).get("forms", [])
    beast_moves = []
    surprise_moves = []
    for fm in orig_forms:
        if fm.get("id") == "gohan_beast":
            beast_moves = copy.deepcopy(fm.get("moves", []))
        elif fm.get("id") == "mystic_unleashed":
            surprise_moves = copy.deepcopy(fm.get("moves", []))

    # Crank up damage and aggression on the borrowed form moves
    for mv in beast_moves:
        mv["name"] = "Red-Eyed Storm"
        for proj in mv.get("projectile", []):
            proj["damage"] = round(proj.get("damage", 17.4) * 1.45, 2)
    for mv in surprise_moves:
        mv["id"] = "beast_blink_slash"
        mv["name"] = "Predator Blink"
        for hit in mv.get("hits", []):
            hit["damage"] = round(hit.get("damage", 33.19) * 1.4, 2)
            hit["hitstun"] = max(28, hit.get("hitstun", 24))

    doc["abilities"] = {
        "charge": {"state": 90200},
        "forms": [
            {
                "id": "beast_frenzy",
                "name": "Frenesi Bestial",
                "attack": 1.14,
                "defense": 1.14,
                "cost": 1000,
                "awakening": {"accent": "#ff1f3d", "color": "#dce6ff", "element": "lightning", "emblem": "wolf"},
                "moves": surprise_moves,
            },
            {
                "id": "crimson_fang",
                "name": "Presa Carmesim",
                "attack": 1.22,
                "defense": 1.18,
                "cost": 1000,
                "awakening": {"accent": "#ffd4dc", "color": "#ff1a35", "element": "fire", "emblem": "ki_blaze"},
                "moves": beast_moves,
            },
            {
                "id": "apex_predator",
                "name": "Predador Alfa",
                "attack": 1.34,
                "defense": 1.28,
                "cost": 1000,
                "awakening": {"accent": "#ff0033", "color": "#f4f7ff", "element": "lightning", "emblem": "bolt"},
                "moves": beast_moves,
            },
        ],
    }

    # Rename & supercharge moveset to be brutal, fast, violent
    rename_map = {
        "ult_beast_awakening": ("ult_apocalyptic_beast", "Apocalyptic Beast Awakening"),
        "mystic_kamehameha": ("beast_special_beam", "Special Beam Cannon: Beast"),
        "mystic_flash": ("crimson_flash", "Crimson Flash"),
        "scholar_s_combo": ("feral_blitz", "Feral Blitz"),
        "elder_kai_s_insight": ("apex_counter", "Apex Counter"),
        "honor_roll_upper": ("savage_upper", "Savage Upper"),
        "combo_1": ("beast_combo_1", "Beast Fang 1"),
        "combo_2": ("beast_combo_2", "Beast Fang 2"),
        "combo_3": ("beast_combo_3", "Beast Fang 3"),
        "ultimate_gohan_radiance_step": ("predator_step", "Predator Step"),
        "ultimate_gohan_radiance_art": ("beast_cataclysm", "Beast Cataclysm"),
    }
    new_moves = []
    for mv in doc.get("moves", []):
        m = copy.deepcopy(mv)
        old_id = m.get("id")
        if old_id in rename_map:
            m["id"], m["name"] = rename_map[old_id]
        # Boost direct hit damage & make hits snappier
        for hit in m.get("hits", []):
            if "damage" in hit:
                hit["damage"] = round(hit["damage"] * 1.35, 2)
            if "hitstun" in hit:
                hit["hitstun"] = min(40, int(round(hit["hitstun"] * 1.15)))
        for proj in m.get("projectile", []):
            if "damage" in proj:
                proj["damage"] = round(proj["damage"] * 1.35, 2)
        new_moves.append(m)
    doc["moves"] = new_moves

    # Ensure Beast form-switch palette trigger is present cleanly
    extra_script = (
        "\n[State -2, Beast Colors]\n"
        "type = RemapPal\n"
        "trigger1 = !IsHelper && Form = 1\n"
        "source = 1,1\n"
        "dest = 1,7\n"
        "\n[State -2, Apex Colors]\n"
        "type = RemapPal\n"
        "trigger1 = !IsHelper && Form >= 2\n"
        "source = 1,1\n"
        "dest = 1,8\n"
    )
    scripts = doc.setdefault("scripts", {})
    cns_list = scripts.get("cns") or []
    updated_cns = []
    for block in cns_list:
        for old_id, (new_id, _) in rename_map.items():
            block = block.replace(old_id, new_id)
        updated_cns.append(block)
    updated_cns.append(extra_script.strip() + "\n")
    scripts["cns"] = updated_cns
    return doc


def _pack_dir(src_dir: Path, dst_zip: Path, prefix: str):
    """Write a reproducible zip with fixed timestamps (matching tools/pack_umf.py)."""
    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(src_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = f"{prefix}/{p.relative_to(src_dir).as_posix()}"
            zi = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, p.read_bytes())


def main():
    if not SRC_ZIP.exists():
        raise SystemExit(f"missing source zip: {SRC_ZIP}")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "Gohan_Beast_UMF"
        work.mkdir(parents=True)
        with zipfile.ZipFile(SRC_ZIP) as z:
            for n in z.namelist():
                if not n.startswith("Gohan_Ultimate_UMF/") or n.endswith("/"):
                    continue
                rel = n[len("Gohan_Ultimate_UMF/"):]
                if rel == "gohan_ultimate_umf.json":
                    src_doc = json.loads(z.read(n))
                    dst_doc = _build_json(src_doc)
                    (work / "gohan_beast_umf.json").write_text(
                        json.dumps(dst_doc, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                else:
                    dst = work / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(z.read(n))

        _repaint_body_sprites(work / "sprites")

        (work / "README.txt").write_text(
            "Gohan Beast (UMF 2)\n"
            "Base sprites & scripts: Mikel8888 (from Gohan_Ultimate_UMF).\n"
            "Repaint, Vision-inspired 3-form progression, aggressive stats and moveset: tools/native/build_gohan_beast.py.\n",
            encoding="utf-8",
        )
        _pack_dir(work, DST_ZIP, "Gohan_Beast_UMF")
    print(f"Built {DST_ZIP} ({DST_ZIP.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
