"""Every authored taunt, hit, VFX, sound and cancel of the roster points at something the fighter actually has."""
import glob
import json
import os
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UMF = os.path.join(ROOT, "umf")


def pack_paths():
    return sorted(glob.glob(os.path.join(UMF, "*_UMF.zip")))


def fighter_name(path):
    return os.path.basename(path)[:-8]


def moves_of(doc):
    yield from doc.get("moves") or []
    for form in (doc.get("abilities") or {}).get("forms") or []:
        yield from form.get("moves") or []


def has_hit_box(frame):
    hit = frame.get("hit") if isinstance(frame, dict) else None
    return isinstance(hit, dict) and ("box" in hit or "radius" in hit)


def animation_frames(doc, name):
    """Frames of an animation, whether it lives in the native list or in the imported M.U.G.E.N. block."""
    for source in (doc.get("anims"), (doc.get("mugen") or {}).get("anims"), doc.get("mugenAnims")):
        if isinstance(source, dict) and name in source:
            return source[name].get("frames") or []
    return None


class RosterContentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths = pack_paths()
        if not paths:
            raise unittest.SkipTest("zips are not in this clone")
        cls.entries = []
        for path in paths:
            name = fighter_name(path)
            with zipfile.ZipFile(path) as zf:
                entry = next(n for n in zf.namelist() if n.count("/") == 1 and n.endswith(".json"))
                doc = json.loads(zf.read(entry))
                model_path = f"{name}_UMF/sprites/model.json"
                model = json.loads(zf.read(model_path)) if model_path in zf.namelist() else {}
            cls.entries.append((name, doc, model))

    def test_every_3d_taunt_clip_has_its_animation_and_line(self):
        checked = 0
        for name, doc, model in self.entries:
            if "taunt" not in (model.get("anims") or {}):
                continue
            checked += 1
            with self.subTest(name):
                anim = (doc.get("anims") or {}).get("taunt")
                self.assertIsInstance(anim, dict, f"{name}: taunt clip has no animation")
                self.assertTrue(anim.get("frames"), f"{name}: taunt animation is empty")
                lines = (doc.get("speech") or {}).get("taunt") or []
                self.assertTrue(lines, f"{name}: taunt clip has no speech line")
                for line in lines:
                    for lang in ("en", "pt", "es"):
                        self.assertTrue(isinstance(line.get(lang), str) and line[lang].strip(),
                                        f"{name}: taunt line lacks {lang}")
        self.assertGreater(checked, 0, "no pack carries a 3D taunt clip")

    def test_vfx_and_sound_events_fit_their_animation(self):
        for name, doc, _model in self.entries:
            for move in moves_of(doc):
                frames = animation_frames(doc, move.get("anim"))
                if not frames:
                    continue
                for kind in ("vfx", "sounds"):
                    for item in move.get(kind) or []:
                        if not isinstance(item, dict) or "at" not in item:
                            continue
                        with self.subTest(name=name, move=move.get("id"), kind=kind, at=item["at"]):
                            self.assertGreaterEqual(item["at"], 1)
                            self.assertLessEqual(item["at"], len(frames),
                                                 f"{name}:{move.get('id')} {kind} at {item['at']} on {len(frames)}-frame {move.get('anim')}")

    def test_hits_land_on_a_hitbox_frame(self):
        for name, doc, _model in self.entries:
            anims = doc.get("anims") or {}
            for move in moves_of(doc):
                anim = move.get("anim")
                if anim not in anims:
                    continue
                frames = anims[anim].get("frames") or []
                for hit in move.get("hits") or []:
                    if not isinstance(hit, dict) or "at" not in hit:
                        continue
                    at = hit["at"]
                    with self.subTest(name=name, move=move.get("id"), at=at):
                        self.assertTrue(frames, f"{name}:{move.get('id')} has no animation frames")
                        self.assertTrue(1 <= at <= len(frames), f"{name}:{move.get('id')} hits at {at} on {len(frames)} frames")
                        frame = frames[at - 1]
                        self.assertTrue(has_hit_box(frame),
                                        f"{name}:{move.get('id')} hits at {at}, frame has no hit box")

    def test_cancels_name_real_moves(self):
        for name, doc, _model in self.entries:
            ids = {move.get("id") for move in moves_of(doc)}
            for move in moves_of(doc):
                for target in move.get("cancels") or []:
                    with self.subTest(name=name, move=move.get("id"), cancel=target):
                        self.assertIn(target, ids, f"{name}:{move.get('id')} cancels into unknown move {target}")


if __name__ == "__main__":
    unittest.main()
