# AGENTS.md

MUGEN characters and stages packed as `.zip` files for [ultimate-mugen](https://github.com/juninmd/ultimate-mugen). Content only, no application code.

## Stack

- Python 3.12 tools (`tools/`), Pillow and NumPy for previews
- Assets: `chars/*.zip`, `stages/*.zip`, `umf/*.zip` (binary, see `.gitattributes`)

## Commands

```bash
pip install -r tools/requirements.txt                     # preview deps (pinned)
python tools/preview.py chars/NovoChar.zip stages/NovoStage.zip   # generate previews
python tools/pack_umf.py <Nome>                           # rebuild umf/<Nome>.zip from umf/<Nome>/
python tools/check_previews.py                            # CI gate: preview per zip, layout, .def refs, 50 MB
python tools/catalog.py                                   # regenerate catalog.json and README galleries (--check in CI)
python -m unittest discover -s tools -p "test_*.py"       # CI: tests for the checker and preview
```

## Structure

- `chars/` - character zips, each containing `<Nome>/<Nome>.def`
- `stages/` - stage zips with paths relative to the MUGEN root (`stages/`, `sound/`)
- `umf/` - UMF 2 fighters: `<Nome>.zip`; the `<Nome>/` source folder is optional (legacy packs keep it)
- `previews/<chars|stages|umf>/` - one PNG per zip, same name
- `tools/` - packer, preview generator, `.sff`/`.def` readers, checker, catalog generator and tests
- `tools/packs.json` - pack of origin for every zip (names or fnmatch patterns); credits come from here
- `catalog.json` - generated: one record per zip (author, pack, size, sha256, music, UMF parity)
- `site/` - static gallery deployed to GitHub Pages by `pages.yml` from `catalog.json` and `previews/`
- `.github/workflows/` - previews (PR and push), pages (gallery), SAST (semgrep), gitleaks

## Conventions

- Every `chars/`, `stages/` or `umf/` zip needs a matching preview in `previews/`. `check_previews.py` fails the PR otherwise.
- Zip layout must not contain absolute paths or `..` entries.
- `pack_umf.py` uses fixed timestamps for reproducible zips; keep it that way.
- Credit: every zip needs its pack in `tools/packs.json`; `catalog.py --check` fails otherwise.
- The README from `<!-- catalog:start -->` down is generated: edit `tools/catalog.py` or `tools/packs.json`, never the tables.
- Zip only: upload each character as one whole `.zip`. Do not also commit an extracted folder duplicating the zip's content; the zip keeps the repo organized and grouped. Existing folders are not deleted without an explicit request.
- `check_previews.py` compares a `umf/<Nome>.zip` with `umf/<Nome>/` only when that folder exists; zip-only UMF packs are valid.

## Regras (pt-BR)

- Só o zip: suba cada personagem como um único `.zip` completo. Não commite também a pasta extraída duplicando o conteúdo do zip; o zip deixa o repositório mais organizado e agrupado. Pastas já existentes não são apagadas sem pedido explícito.
- O `check_previews.py` só compara `umf/<Nome>.zip` com `umf/<Nome>/` quando a pasta existe; pacotes UMF só com zip são válidos.

## Gotchas

- The 23 original Ultimate MUGEN fighters are zip only and this repo is their source of truth. ultimate-mugen builds fetch them at the commit pinned in its `fighters.lock.json`: after changing one, run `node scripts/fetch-fighters.mjs --pin <commit>` there.
- A fighter zip is complete: besides the JSON and the sprites, `sprites/voice.json` + `sprites/voice.ogg` hold its move voices and `sprites/model.json` + `sprites/model*.glb` + `sprites/model_portrait.png` make it a 3D fighter. Keep the JSON in the layout written by `scripts/umf2-migrate.mjs` in ultimate-mugen.
- If `umf/<Nome>/` exists, `umf/<Nome>.zip` is generated from it: edit the folder, then run `pack_umf.py`; do not edit the zip by hand.
- Do not commit `__pycache__/` (already in `.gitignore`).
- Repo is about 1 GB of binary assets. Use shallow or sparse clones.
