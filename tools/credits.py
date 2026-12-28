"""Generate credits.json from catalog.json, tools/packs.json and the withheld list.

Usage: python tools/credits.py           # write credits.json
       python tools/credits.py --check   # CI: fail if credits.json is out of date
"""
import json
import os
import re
import sys
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "native"))
import install_plan  # noqa: E402
import pack_atlas  # noqa: E402
from withheld import WITHHELD  # noqa: E402

KINDS = ("chars", "stages", "umf")
UNCREDITED = "(sem crédito no .def)"
SUFFIX_RE = re.compile(r"\s*\(M\.U\.G\.E\.N\);\s*UMF conversion\s*$", re.IGNORECASE)
URL_RE = re.compile(r'^https?://[^\s<>"\']+$')
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
SEP_RE = re.compile(r"^:?-+:?$")
HEADER = ("personagem", "nome aqui", "autor", "onde baixar", "o que o autor pede")
DISCLAIMER = (
    "Personagens e stages pertencem aos seus autores originais (veja o readme dentro de cada zip). "
    "Franquias são marcas de seus donos; uso pessoal, não comercial."
)


def normalize_author(raw):
    """Group the conversion suffix without inventing or merging different names."""
    text = str(raw or "").strip()
    text = SUFFIX_RE.sub("", text).strip()
    return text or UNCREDITED


def _load_json(path, label, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        errors.append(f"bad {label}: {exc}")
        return None


def _safe_url(url):
    if not isinstance(url, str) or not URL_RE.fullmatch(url):
        return False
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname)


def _cells(line):
    text = line.strip()
    if not text.startswith("|"):
        return None
    if not text.endswith("|"):
        text += "|"
    return [cell.strip() for cell in text[1:-1].split("|")]


def parse_withheld(md_path):
    """Return (rows, errors) parsed from the 5-column withheld table."""
    errors = []
    try:
        with open(md_path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError as exc:
        return [], [f"PERSONAGENS-NAO-HOSPEDADOS.md: {exc}"]

    rows = [_cells(line) for line in lines if line.strip().startswith("|")]
    if len(rows) < 2:
        return [], ["PERSONAGENS-NAO-HOSPEDADOS.md: missing table"]
    header = [cell.casefold() for cell in rows[0]]
    if len(header) != 5 or tuple(header) != HEADER:
        errors.append("PERSONAGENS-NAO-HOSPEDADOS.md: expected 5-column header")
        return [], errors
    if len(rows[1]) != 5 or not all(SEP_RE.match(cell) for cell in rows[1]):
        errors.append("PERSONAGENS-NAO-HOSPEDADOS.md: missing separator row")
        return [], errors

    out = []
    for lineno, cells in enumerate(rows[2:], start=3):
        where = f"PERSONAGENS-NAO-HOSPEDADOS.md row {lineno}"
        if len(cells) != 5:
            errors.append(f"{where}: expected 5 columns")
            continue
        character, name_cell, author, links_cell, request = cells
        name_match = re.search(r"`([^`]+)`", name_cell)
        links = LINK_RE.findall(links_cell)
        if not name_match:
            errors.append(f"{where}: missing `Nome`")
            continue
        if not links:
            errors.append(f"{where}: missing download link")
            continue
        bad_url = False
        for _label, url in links:
            if not _safe_url(url):
                errors.append(f"{where}: invalid url {url!r}")
                bad_url = True
        if bad_url:
            continue
        if not character or not author or not request:
            errors.append(f"{where}: empty column")
            continue
        request = request.strip()
        if len(request) >= 2 and request[0] == '"' and request[-1] == '"':
            request = request[1:-1]
        url_label, url = links[0]
        out.append({
            "name": name_match.group(1),
            "character": character,
            "author": author,
            "url": url,
            "url_label": url_label,
            "request": request,
        })
    return out, errors


def _covers(items, limit=3):
    """Up to `limit` previews, round-robin across kinds like pack_atlas.covers."""
    by_kind = {}
    for kind in KINDS:
        group = [it for it in items if it["kind"] == kind]
        group.sort(key=lambda it: (it["name"].lower(), it["name"]))
        by_kind[kind] = group
    indexes = {kind: 0 for kind in KINDS}
    out, seen = [], set()
    order = pack_atlas.COVER_ORDER
    while len(out) < limit:
        advanced = False
        for kind in order:
            group = by_kind[kind]
            while indexes[kind] < len(group):
                it = group[indexes[kind]]
                indexes[kind] += 1
                advanced = True
                preview = it["preview"]
                if preview not in seen:
                    seen.add(preview)
                    out.append(preview)
                    break
            if len(out) == limit:
                break
        if not advanced:
            break
    return out


def _empty():
    return {
        "generated_by": "tools/credits.py",
        "version": 1,
        "totals": {
            "zips": 0, "bytes": 0, "creators": 0, "uncredited_zips": 0,
            "raw_author_strings": 0, "packs": 0, "origin_urls": 0,
            "withheld": 0, "omitted_bonds": 0, "omitted_bond_fighters": 0,
        },
        "authors": [],
        "packs": [],
        "withheld": [],
        "disclaimer": DISCLAIMER,
    }


def build(root=ROOT):
    """Return (credits data, errors)."""
    errors = []
    packs_raw = _load_json(os.path.join(root, "tools", "packs.json"), "tools/packs.json", errors)
    if packs_raw is None:
        packs_raw = []
    if not isinstance(packs_raw, list):
        errors.append("tools/packs.json: expected a list")
        packs_raw = []

    known = {}
    pack_order = []
    for i, pack in enumerate(packs_raw):
        if not isinstance(pack, dict) or not isinstance(pack.get("name"), str) or not pack["name"]:
            errors.append(f"tools/packs.json[{i}]: missing pack name")
            continue
        name = pack["name"]
        if name in known:
            errors.append(f"tools/packs.json[{i}]: duplicate pack {name!r}")
            continue
        short = pack.get("short") if isinstance(pack.get("short"), str) and pack["short"] else name
        url = pack.get("url", "")
        if not isinstance(url, str) or not pack_atlas.URL_RE.match(url):
            errors.append(f"invalid url for pack '{name}': {url!r}")
            url = ""
        known[name] = (short, url)
        pack_order.append(name)

    catalog = _load_json(os.path.join(root, "catalog.json"), "catalog.json", errors)
    if catalog is None:
        catalog = []
    if not isinstance(catalog, list):
        errors.append("catalog.json: expected a list")
        catalog = []

    entries = []
    for i, it in enumerate(catalog):
        where = f"catalog.json[{i}]"
        if not isinstance(it, dict):
            errors.append(f"{where}: expected an object")
            continue
        bad = False
        kind = it.get("kind")
        if kind not in KINDS:
            errors.append(f"{where}: invalid kind {kind!r}")
            bad = True
        name = it.get("name")
        if not isinstance(name, str) or not name:
            errors.append(f"{where}: invalid name {name!r}")
            bad = True
        author = it.get("author")
        if not isinstance(author, str):
            errors.append(f"{where}: invalid author {author!r}")
            bad = True
        pack = it.get("pack")
        if not isinstance(pack, str) or pack not in known:
            errors.append(f"{where}: unknown pack {pack!r}")
            bad = True
        preview = it.get("preview")
        if not isinstance(preview, str) or not pack_atlas.PREVIEW_RE.match(preview) or ".." in preview:
            errors.append(f"{where}: invalid preview {preview!r}")
            bad = True
        zip_path = it.get("zip")
        probe = {"zip": zip_path, "bytes": it.get("bytes"), "sha256": "0" * 64}
        for err in install_plan.validate([probe]):
            errors.append(f"{where}: {err}")
            bad = True
        if not bad:
            entries.append(it)

    present_kinds = {it["kind"] for it in entries}
    author_map = {}
    for it in entries:
        raw = it["author"]
        norm = normalize_author(raw)
        rec = author_map.get(norm)
        if rec is None:
            rec = author_map[norm] = {
                "name": norm, "raw_names": set(), "zips": 0, "bytes": 0,
                "kinds": {kind: 0 for kind in KINDS if kind in present_kinds},
                "packs": set(), "previews": set(), "items": [],
            }
        rec["raw_names"].add(raw)
        rec["zips"] += 1
        rec["bytes"] += it["bytes"]
        rec["kinds"][it["kind"]] += 1
        rec["packs"].add(it["pack"])
        rec["previews"].add(it["preview"])
        rec["items"].append({
            "id": f"{it['kind']}/{it['name']}",
            "name": it["name"],
            "title": it["title"] if isinstance(it.get("title"), str) else "",
            "kind": it["kind"],
            "pack": it["pack"],
            "bytes": it["bytes"],
            "preview": it["preview"],
            "zip": it["zip"],
        })

    authors = []
    for name, rec in author_map.items():
        rec["raw_names"] = sorted(rec["raw_names"])
        rec["packs"] = [pack for pack in pack_order if pack in rec["packs"]]
        rec["previews"] = sorted(rec["previews"])[:4]
        rec["items"].sort(key=lambda item: (KINDS.index(item["kind"]), item["name"].lower(), item["name"]))
        authors.append(rec)
    authors.sort(key=lambda rec: (-rec["zips"], -rec["bytes"], rec["name"].casefold(), rec["name"]))

    packs = []
    for name in pack_order:
        mine = [it for it in entries if it["pack"] == name]
        if not mine:
            continue
        short, url = known[name]
        pack_authors = sorted(
            {normalize_author(it["author"]) for it in mine} - {UNCREDITED},
            key=lambda value: (value.casefold(), value),
        )
        packs.append({
            "name": name,
            "short": short,
            "url": url,
            "zips": len(mine),
            "bytes": sum(it["bytes"] for it in mine),
            "authors": pack_authors,
            "covers": _covers(mine),
        })

    withheld, withheld_errors = parse_withheld(os.path.join(root, "PERSONAGENS-NAO-HOSPEDADOS.md"))
    errors.extend(withheld_errors)
    withheld_names = {row["name"] for row in withheld}
    if withheld_names != set(WITHHELD):
        missing = sorted(set(WITHHELD) - withheld_names)
        extra = sorted(withheld_names - set(WITHHELD))
        errors.append(f"withheld list differs from withheld.py: missing={missing} extra={extra}")
    in_catalog = sorted(withheld_names & {it["name"] for it in entries})
    for name in in_catalog:
        errors.append(f"withheld character in catalog: {name}")

    omitted_bonds, omitted_fighters = 0, 0
    bond_path = os.path.join(root, "bond-map.json")
    if os.path.isfile(bond_path):
        bond_data = _load_json(bond_path, "bond-map.json", errors)
        omitted = bond_data.get("omitted") if isinstance(bond_data, dict) else None
        if isinstance(omitted, dict):
            if isinstance(omitted.get("bonds"), int) and not isinstance(omitted.get("bonds"), bool):
                omitted_bonds = omitted["bonds"]
            if isinstance(omitted.get("fighters"), int) and not isinstance(omitted.get("fighters"), bool):
                omitted_fighters = omitted["fighters"]

    data = _empty()
    data["totals"] = {
        "zips": len(entries),
        "bytes": sum(it["bytes"] for it in entries),
        "creators": sum(1 for rec in authors if rec["name"] != UNCREDITED),
        "uncredited_zips": sum(rec["zips"] for rec in authors if rec["name"] == UNCREDITED),
        "raw_author_strings": len({it["author"] for it in entries}),
        "packs": len(packs),
        "origin_urls": sum(1 for pack in packs if pack["url"]),
        "withheld": len(withheld),
        "omitted_bonds": omitted_bonds,
        "omitted_bond_fighters": omitted_fighters,
    }
    data["authors"] = authors
    data["packs"] = packs
    data["withheld"] = withheld
    return data, errors


def render(data):
    return json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv, root=ROOT):
    data, errors = build(root)
    if errors:
        for err in errors:
            print(f"error: {err}")
        print(f"credits: FAIL ({len(errors)})")
        return 1
    expected = render(data)
    path = os.path.join(root, "credits.json")
    totals = data["totals"]
    summary = f"({totals['creators']} autores, {totals['zips']} zips, {totals['withheld']} não hospedados)"
    if "--check" in argv:
        try:
            with open(path, encoding="utf-8", newline="") as f:
                current = f.read()
        except OSError:
            current = None
        if current != expected:
            print("credits: FAIL (1)")
            return 1
        print(f"credits: OK {summary}")
        return 0
    try:
        with open(path, encoding="utf-8", newline="") as f:
            current = f.read()
    except OSError:
        current = None
    if current == expected:
        print(f"credits: unchanged {summary}")
        return 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(expected)
    print(f"wrote credits.json {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
