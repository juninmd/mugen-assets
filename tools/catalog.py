"""Generate catalog.json and the README galleries from the zips.

Usage: python tools/catalog.py           # write catalog.json and README.md
       python tools/catalog.py --check   # CI: fail if either is out of date
Each zip's pack of origin comes from tools/packs.json (names or fnmatch patterns).
"""
import fnmatch
import hashlib
import html
import json
import os
import re
import sys
import urllib.parse
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mugen_def import info, stage_refs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("chars", "stages", "umf")
START, END = "<!-- catalog:start -->", "<!-- catalog:end -->"
PARITY = re.compile(r"\*\*[^*:]+:\s*(\w+)\s*\|\s*data sections identical (\d+/\d+)\s*\|\s*moves identical (\d+/\d+)\*\*")
PAGES_URL = "https://juninmd.github.io/mugen-assets/"


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def zips(root, kind):
    d = os.path.join(root, kind)
    return sorted((f[:-4] for f in os.listdir(d) if f.lower().endswith(".zip")), key=str.lower) if os.path.isdir(d) else []


def pack_of(packs, kind, name):
    return next((p for p in packs if any(fnmatch.fnmatchcase(name, pat) for pat in p[kind])), None)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def details(zf, kind, name):
    """Author, title and kind-specific fields read from inside the zip."""
    lower = {n.replace("\\", "/").lower(): n for n in zf.namelist()}

    def read(key):
        return zf.read(lower[key]).decode("latin-1") if key in lower else ""

    if kind == "chars":
        author, title = info(read(f"{name}/{name}.def".lower()))
        return {"author": author, "title": title}
    if kind == "stages":
        d = next((n for n in sorted(lower) if n.startswith("stages/") and n.endswith(".def")), "")
        author, title = info(read(d))
        _, music, missing = stage_refs(lower, read(d))
        return {"author": author, "title": title, "music": music if music and not missing else ""}
    jsons = [n for n in lower if n.startswith(name.lower() + "/") and n.count("/") == 1 and n.endswith(".json")]
    fighter = json.loads(zf.read(lower[jsons[0]])) if len(jsons) == 1 else {}
    m = PARITY.search(read(f"{name}/parity.md".lower()))
    parity = {"result": m.group(1), "data": m.group(2), "moves": m.group(3)} if m else None
    return {"author": fighter.get("author", ""), "title": fighter.get("name", ""), "parity": parity}


def build(root=ROOT):
    """Return (catalog entries, errors)."""
    with open(os.path.join(root, "tools", "packs.json"), encoding="utf-8") as f:
        packs = json.load(f)
    items, errors = [], []
    for kind in KINDS:
        names = zips(root, kind)
        for name in names:
            pack = pack_of(packs, kind, name)
            if pack is None:
                errors.append(f"no pack: {kind}/{name}.zip is not listed in tools/packs.json")
            path = os.path.join(root, kind, name + ".zip")
            with zipfile.ZipFile(path) as zf:
                extra = details(zf, kind, name)
            items.append({"kind": kind, "name": name, "pack": pack["name"] if pack else "", **extra,
                          "bytes": os.path.getsize(path), "sha256": sha256(path),
                          "zip": f"{kind}/{name}.zip", "preview": f"previews/{kind}/{name}.png"})
        for p in packs:
            for pat in p[kind]:
                if not any(fnmatch.fnmatchcase(n, pat) for n in names):
                    errors.append(f"stale pack entry: {kind} '{pat}' of '{p['name']}' matches no zip")
    return items, errors, packs


def gallery(items, kind, cols, width):
    cells = []
    for it in items:
        if it["kind"] != kind:
            continue
        label = html.escape(it["name"])
        if it.get("parity"):
            p = it["parity"]
            label += f"<br>paridade {html.escape(p['result'])} · {html.escape(p['moves'])} golpes"
        src = urllib.parse.quote(it["preview"])
        cells.append(f'<td align="center"><img src="{src}" width="{width}"><br><sub>{label}</sub></td>')
    rows = ["<tr>" + "".join(cells[i:i + cols]) + "</tr>" for i in range(0, len(cells), cols)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def origin(items, packs):
    lines = ["| Pack | Conteúdo usado |", "|---|---|"]
    for p in packs:
        mine = [it for it in items if it["pack"] == p["name"]]
        parts = []
        for kind, word in (("chars", "chars"), ("stages", "stages"), ("umf", "lutadores UMF")):
            n = sum(it["kind"] == kind for it in mine)
            if n:
                music = sum(bool(it.get("music")) for it in mine if it["kind"] == kind)
                parts.append(f"{n} {word}" + (f" ({music} com música)" if kind == "stages" else ""))
        name = f"[{p['name']}]({p['url']})" if p["url"] else p["name"]
        lines.append(f"| {name} | {', '.join(parts)} |")
    return "\n".join(lines)


def readme_block(items, packs):
    count = {k: sum(it["kind"] == k for it in items) for k in KINDS}
    return "\n".join([
        START,
        "<!-- Gerado por tools/catalog.py a partir dos zips e de tools/packs.json. Não edite à mão. -->",
        "## Origem", "",
        "Pack de origem de cada zip (mapa em `tools/packs.json`):", "",
        origin(items, packs), "",
        ("Personagens e stages pertencem aos seus autores originais (veja o readme dentro de cada zip). "
         "Franquias são marcas de seus donos; uso pessoal, não comercial."), "",
        f"Galeria com busca e filtros: {PAGES_URL} · catálogo legível por máquina: [`catalog.json`](catalog.json)", "",
        *([f"## Personagens ({count['chars']})", "", gallery(items, "chars", 4, 200), ""] if count["chars"] else []),
        f"## Stages ({count['stages']})", "", gallery(items, "stages", 3, 260), "",
        f"## Lutadores UMF ({count['umf']})", "", gallery(items, "umf", 3, 260),
        END, ""])


def render(root=ROOT):
    """Return ({path: expected text}, errors)."""
    items, errors, packs = build(root)
    readme = read_text(os.path.join(root, "README.md"))
    if START in readme and END in readme:
        head = readme[:readme.index(START)]
    elif "## Origem" in readme:
        head = readme[:readme.index("## Origem")]
    else:
        errors.append(f"README.md has no {START} marker")
        head = readme
    return {"catalog.json": json.dumps(items, indent=1, ensure_ascii=False) + "\n",
            "README.md": head + readme_block(items, packs)}, errors


def main(argv, root=ROOT):
    files, errors = render(root)
    for name, text in files.items():
        path = os.path.join(root, name)
        current = read_text(path) if os.path.exists(path) else None
        if current == text:
            continue
        if "--check" in argv:
            errors.append(f"out of date: {name} (run python tools/catalog.py)")
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(f"wrote {name}")
    for e in errors:
        print(e)
    print(f"catalog: FAIL ({len(errors)})" if errors else "catalog: OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
