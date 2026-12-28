"""Generate verified download plans (install/*.sh) from catalog.json and tools/packs.json.

Usage: python tools/install_plan.py                  # write install/<NN>-<slug>.sh and install/all.sh
       python tools/install_plan.py --check          # CI: fail if install/ is out of date
       python tools/install_plan.py --names A --names B --out plan.sh
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://github.com/juninmd/mugen-assets/raw/main"
ZIP_RE = re.compile(r"^(chars|stages|umf)/[A-Za-z0-9_.+()-]+\.zip$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")

HEADER = """#!/bin/sh
# Gerado por tools/install_plan.py a partir de catalog.json. Não edite à mão.
set -eu
base="${MUGEN_ASSETS_BASE:-https://github.com/juninmd/mugen-assets/raw/main}"
out="${1:-.}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT INT TERM
fetch() { # zip url sha256 bytes
  dest="$out/$1"
  mkdir -p "$(dirname "$dest")"
  if [ -f "$dest" ] && [ "$(sha256sum "$dest" | cut -d' ' -f1)" = "$3" ]; then
    echo "ok      $1 (ja presente)"; return 0
  fi
  curl -fsSL --retry 2 "$base/$2" -o "$tmp/zip"
  [ "$(sha256sum "$tmp/zip" | cut -d' ' -f1)" = "$3" ] || { echo "erro: sha256 de $1 nao confere" >&2; rm -f "$tmp/zip"; exit 1; }
  [ "$(wc -c < "$tmp/zip")" = "$4" ] || { echo "erro: tamanho de $1 nao confere" >&2; rm -f "$tmp/zip"; exit 1; }
  mv "$tmp/zip" "$dest"
  echo "ok      $1"
}
"""


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def slug(pack_name, index):
    """Stable script name: deterministic index prefix plus an ASCII slug."""
    text = unicodedata.normalize("NFKD", str(pack_name or ""))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    words = re.findall(r"[a-z0-9]+", text)
    base = "-".join(words)[:48].rstrip("-")
    return f"{index + 1:02d}-{base}"


def validate(entries):
    errors = []
    if not entries:
        errors.append("empty selection")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append("invalid entry: not an object")
            continue
        zip_path = entry.get("zip")
        if not isinstance(zip_path, str) or not ZIP_RE.fullmatch(zip_path) or ".." in zip_path:
            errors.append(f"invalid zip path: {zip_path!r}")
            zip_path = None
        elif zip_path in seen:
            errors.append(f"duplicate zip: {zip_path}")
        else:
            seen.add(zip_path)
        sha = entry.get("sha256")
        if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
            errors.append(f"invalid sha256 for {zip_path or entry.get('zip')!r}: {sha!r}")
        size = entry.get("bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            errors.append(f"invalid bytes for {zip_path or entry.get('zip')!r}: {size!r}")
    return errors


def render_script(entries):
    """Return (script text, errors) for the given catalog entries."""
    errors = validate(entries)
    if errors:
        return "", errors
    lines = [HEADER.rstrip("\n")]
    for entry in entries:
        url = urllib.parse.quote(entry["zip"], safe="/")
        lines.append(f'fetch "{entry["zip"]}" "{url}" "{entry["sha256"]}" {entry["bytes"]}')
    lines.append(f'echo "pronto: {len(entries)} zips verificados em $out"')
    return "\n".join(lines) + "\n", []


def load_repo(root=ROOT):
    catalog = read_json(os.path.join(root, "catalog.json"))
    packs = read_json(os.path.join(root, "tools", "packs.json"))
    if not isinstance(catalog, list):
        return [], [], ["catalog.json must be a list"]
    if not isinstance(packs, list):
        return [], [], ["tools/packs.json must be a list"]
    return catalog, packs, []


def build_scripts(root=ROOT):
    """Return ({file name: text}, errors, zip count)."""
    catalog, packs, errors = load_repo(root)
    if errors:
        return {}, errors, 0
    scripts = {}
    for index, pack in enumerate(packs):
        name = pack.get("name") if isinstance(pack, dict) else None
        mine = [entry for entry in catalog if isinstance(entry, dict) and entry.get("pack") == name]
        if not mine:
            continue
        text, errs = render_script(mine)
        errors.extend(errs)
        scripts[f"{slug(name, index)}.sh"] = text
    text, errs = render_script(catalog)
    errors.extend(errs)
    scripts["all.sh"] = text
    return scripts, errors, len(catalog)


def select_entries(root, names, packs_wanted):
    catalog, packs, errors = load_repo(root)
    if errors:
        return [], errors
    unknown_names = [n for n in names if not any(isinstance(e, dict) and e.get("name") == n for e in catalog)]
    pack_names = {p.get("name") for p in packs if isinstance(p, dict)}
    unknown_packs = [p for p in packs_wanted if p not in pack_names]
    errors.extend(f"unknown name: {n}" for n in unknown_names)
    errors.extend(f"unknown pack: {p}" for p in unknown_packs)
    if errors:
        return [], errors
    wanted_names, wanted_packs = set(names), set(packs_wanted)
    entries = [e for e in catalog if isinstance(e, dict) and (e.get("name") in wanted_names or e.get("pack") in wanted_packs)]
    if not names and not packs_wanted:
        errors.append("empty selection")
    return entries, errors


def write_file(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chmod(path, 0o755)


def check(root=ROOT):
    scripts, errors, count = build_scripts(root)
    folder = os.path.join(root, "install")
    for name, text in sorted(scripts.items()):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            errors.append(f"missing: install/{name}")
            continue
        with open(path, "rb") as f:
            actual = f.read()
        if actual != text.encode("utf-8"):
            errors.append(f"out of date: install/{name} (run python tools/install_plan.py)")
        if os.stat(path).st_mode & 0o777 != 0o755:
            errors.append(f"mode != 0755: install/{name}")
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if name not in scripts:
                errors.append(f"unknown file: install/{name}")
    else:
        errors.append("missing: install/")
    for e in errors:
        print(e)
    if errors:
        print(f"install: FAIL ({len(errors)})")
        return 1
    print(f"install: OK ({len(scripts)} scripts, {count} zips)")
    return 0


def main(argv, root=ROOT):
    parser = argparse.ArgumentParser(description="Generate verified download plans from catalog.json.")
    parser.add_argument("--check", action="store_true", help="fail if install/ is out of date")
    parser.add_argument("--out", help="script file or output directory")
    parser.add_argument("--names", action="append", default=[], help="catalog entry name to include")
    parser.add_argument("--pack", action="append", default=[], help="pack name to include")
    args = parser.parse_args(argv)

    if args.check:
        return check(root)

    if args.names or args.pack:
        entries, errors = select_entries(root, args.names, args.pack)
        if not errors:
            text, errors = render_script(entries)
        if errors:
            for e in errors:
                print(e)
            print(f"install: FAIL ({len(errors)})")
            return 1
        if not args.out:
            print("selection requires --out")
            print("install: FAIL (1)")
            return 1
        target = args.out
        if os.path.isdir(target) or target.endswith(os.sep):
            target = os.path.join(target, "selection.sh")
        write_file(target, text)
        print(f"wrote {target} ({len(entries)} zips)")
        return 0

    scripts, errors, count = build_scripts(root)
    if errors:
        for e in errors:
            print(e)
        print(f"install: FAIL ({len(errors)})")
        return 1
    folder = args.out or os.path.join(root, "install")
    for name, text in sorted(scripts.items()):
        write_file(os.path.join(folder, name), text)
    print(f"install: wrote {len(scripts)} scripts ({count} zips)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
