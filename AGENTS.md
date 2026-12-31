# AGENTS.md

MUGEN characters and stages packed as `.zip` files for [ultimate-mugen](https://github.com/juninmd/ultimate-mugen). Content only, no application code. The [Raio-X dos zips](https://juninmd.github.io/mugen-assets/inventory.html) shows the contents, compression and 3D/audio requirements of every zip.

## Stack

- Python 3.12 tools (`tools/`), Pillow and NumPy for previews
- Assets: `chars/*.zip`, `stages/*.zip`, `umf/*.zip` (binary, see `.gitattributes`)

## Commands

```bash
pip install -r tools/requirements.txt                     # preview deps (pinned)
python tools/preview.py chars/NovoChar.zip stages/NovoStage.zip   # generate previews
python tools/pack_umf.py <Nome>                           # rebuild umf/<Nome>.zip from umf/<Nome>/
MUGEN2UMF=<path> python tools/native/build.py [Nome ...]  # rebuild umf/<Nome>_UMF.zip from the original + its spec (needs ffmpeg and oxipng: cargo install oxipng)
python tools/check_previews.py                            # CI gate: preview per zip, layout, .def refs, 50 MB
python tools/catalog.py                                   # regenerate catalog.json and README galleries (--check in CI)
python tools/cards.py [--check]                           # regenerate/check cards.json (UMF fighter cards for the gallery)
python tools/move_index.py [--check]                      # regenerate/check move-index.json (global UMF move index)
python tools/roster_ranking.py [--check]                  # regenerate/check roster-ranking.json (UMF roster ranking)
python tools/voice_lines.py [--check]                     # regenerate/check voice-lines.json (UMF fighter lines)
python tools/bond_map.py [--check]                        # regenerate/check bond-map.json (UMF bond map)
python tools/manual.py [--check]                          # regenerate/check manual.json (mechanics manual and glossary)
python tools/pack_atlas.py [--check]                      # regenerate/check pack-atlas.json (pack atlas for the gallery)
python tools/stage_guide.py [--check]                     # regenerate/check stage-guide.json (guia de trilhas dos estágios)
python tools/zip_inventory.py [--check]                   # regenerate/check zip-inventory.json (zip inventory for the gallery)
python tools/credits.py [--check]                         # regenerate/check credits.json (authors, packs and withheld characters)
python tools/evolution_tree.py [--check]                  # regenerate/check evolution-tree.json (transformation tree for the gallery)
python tools/install_plan.py [--check]                    # regenerate/check install/*.sh (verified download plans)
python -m unittest discover -s tools -p "test_*.py"       # CI: tests for the checker and preview

# Light clone (~40 MB) for gallery, tools and docs work. Checks that read the zips fail in it.
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/juninmd/mugen-assets && cd mugen-assets
git sparse-checkout set --no-cone '/*' '!/chars/' '!/stages/' '!/umf/' && git checkout

# Gallery at http://localhost:8000, assembled like pages.yml
mkdir -p _site && cp site/index.html site/moves.html site/packs.html site/roster.html site/evolution.html site/stages.html site/lines.html site/bonds.html site/inventory.html site/manual.html site/scale-ruler.html site/meter-combo-lab.html catalog.json cards.json move-index.json roster-ranking.json voice-lines.json bond-map.json manual.json tools/packs.json pack-atlas.json stage-guide.json zip-inventory.json evolution-tree.json scale-ruler.json meter-combo-lab.json _site/ && cp -r previews install _site/
python -m http.server 8000 -d _site
```

## Structure

- `chars/` - character zips, each containing `<Nome>/<Nome>.def`; empty today, every hosted one has its native version in `umf/`
- `stages/` - stage zips with paths relative to the MUGEN root (`stages/`, `sound/`)
- `umf/` - UMF 2 fighters: `<Nome>.zip`; the `<Nome>/` source folder is optional (legacy packs keep it)
- `previews/<chars|stages|umf>/` - one PNG per zip, same name
- `.agents/skills/` - skills for agents: `fighter-animation` (size, axis, timing and colour of the original fighters; its `references/` are copies, see `SOURCES.md`) and `wet-pixels-audit` (stray pixels and holes)
- `tools/pose_audit.py` - flags poses of a fighter that leave the axis or never move; `--sheet out.png` draws them at fight size
- `tools/` - packer, preview generator, `.sff`/`.def` readers, checker, catalog generator and tests
- `tools/overlays/` - CNS patches and extra files that rebuild the converted Goku SSJ4; some are pinned by the engine tests of ultimate-mugen (see its README)
- `tools/kits3d/` - source kits of the 3D fighters built on ready-made clips (Alvor, Véspera, Caburé); `tools/roster3d/kit.py` in ultimate-mugen lays one over the neutral `base.json` and writes the UMF file and `model.json`; `voices.json` is their voice cast for `tools/voices/generate.py` there
- `tools/native/` - turns a M.U.G.E.N character into a native fighter: `original.py` (finds the author's zip in `chars/` or in the git history), `specs/<Nome>.toml` (story, size, strength, new moves), `moves.py` (move templates), `lexicon.toml` (words in English, Portuguese and Spanish); `remake.py` + `remakes/<Nome>.toml` build a fighter from its drawings alone; `exact.py` + `exact/<Nome>.toml` keep the author's moves untouched and add size, words, transformations and a few extra moves; `goku_kit.py` + `kits/goku.toml` give every Goku the abilities of `Goku_SSJ4` (rebuild the Gokus after changing an overlay of his); `source` there builds the fighter from the original of another one and `[remix]` (`remix.py`) turns a look inside that original into a fighter of its own, with scripts from `tools/overlays/` (Vegeta SSJ4)
- `tools/originals/` - rebuilds the 22 original fighters from their old packs: `recipes/<Nome>.toml` (cleaning, blows), `fluid.py` (dizzy, taunt, win, lose and fall cycles made of existing drawings), `tunes/` (combo numbers, generated); see its README
- `tools/packs.json` - pack of origin for every zip (names or fnmatch patterns); credits come from here
- `catalog.json` - generated: one record per zip (author, pack, size, sha256, music, UMF parity)
- `cards.json` - generated from `umf/*.zip`: stats, passives, forms and command sheet of every UMF fighter for the gallery card
- `move-index.json` - generated from `cards.json` + `catalog.json`: every UMF move with original command, numpad command, kind, damage, cost and fighter
- `roster-ranking.json` - generated from `cards.json` + `catalog.json`: per-fighter attributes, forms, move totals and maxima for the roster ranking
- `site/roster.html` - UMF roster ranking page published by `pages.yml`, sortable/filterable with side-by-side comparison and URL state
- `tools/roster_ranking.py` - generates and `--check`s `roster-ranking.json` from `cards.json` and `catalog.json`
- `voice-lines.json` - generated from `tools/native/stories/*.toml`, `tools/native/words/*.toml` and `cards.json`/`catalog.json`: opening/taunt/win/low lines and motives of the hosted UMF fighters in PT/EN/ES (withheld fighters excluded)
- `site/lines.html` - "Falas dos lutadores" page published by `pages.yml`, searchable in three languages, filterable by moment and view, URL state
- `tools/voice_lines.py` - generates and `--check`s `voice-lines.json` from the story TOMLs, `cards.json` and `catalog.json`
- `tools/bond_map.py` - generates and `--check`s `bond-map.json` from `tools/native/bonds/*.toml`, `catalog.json` and `cards.json`; `site/bonds.html` is the published bond map page
- `site/manual.html` - mechanics manual and trilingual glossary page published by `pages.yml`, with search and URL state
- `tools/manual.py` - generates and `--check`s `manual.json` from `cards.json`, `catalog.json`, `move-index.json`, `roster-ranking.json`, `tools/native/lexicon.toml`, `tools/levels.toml`, `tools/balance_rules.py` and `tools/native/specs/*.toml`
- `manual.json` - generated mechanics manual: numpad notation, move kinds, elements, passives, archetypes, strength levels and PT/EN/ES glossary
- `site/moves.html` - global UMF move index page published by `pages.yml`, searchable by numpad/original command and filterable by kind
- `tools/move_index.py` - generates and `--check`s `move-index.json` from `cards.json` and `catalog.json`
- `tools/pack_atlas.py` - generates and `--check`s `pack-atlas.json` from `catalog.json` and `tools/packs.json`
- `pack-atlas.json` - generated from `catalog.json` and `tools/packs.json`: per-pack zips, bytes by kind, music, authors and cover previews
- `tools/stage_guide.py` - generates and `--check`s `stage-guide.json` from `catalog.json`, `tools/packs.json` and `stages/*.zip`
- `stage-guide.json` - generated from `catalog.json`, `tools/packs.json` and `stages/*.zip`: per-stage declared track, status (ok/silent/missing), format and bytes
- `zip-inventory.json` - generated from `catalog.json` and each zip: files, extensions, categories, uncompressed bytes, ratio, largest files, README/.def excerpt and 3D/voice/light/heavy flags
- `site/inventory.html` - static Raio-X dos zips page published by `pages.yml`, searchable/filterable/sortable
- `tools/zip_inventory.py` - generates and `--check`s `zip-inventory.json` from `catalog.json` and the zips
- `credits.json` - generated from `catalog.json`, `tools/packs.json`, `PERSONAGENS-NAO-HOSPEDADOS.md` and `tools/native/withheld.py`: authors, packs, totals and the withheld characters
- `site/credits.html` - credits and authors page published by `pages.yml`, searchable/sortable with copyable credit blocks and the withheld list
- `tools/credits.py` - generates and `--check`s `credits.json` from `catalog.json`, `tools/packs.json`, `PERSONAGENS-NAO-HOSPEDADOS.md` and `tools/native/withheld.py`
- `evolution-tree.json` - generated from `tools/native/ladders/*.toml`, `cards.json` and `catalog.json`: transformation chains, step costs, cumulative meter, trilingual lines, required zips and all forms
- `site/evolution.html` - static transformation tree and all-forms page published by `pages.yml`, with URL state and chain selection links
- `tools/evolution_tree.py` - generates and `--check`s `evolution-tree.json` from the ladders, `cards.json` and `catalog.json`
- `install/` - generated verified download plans: one `<NN>-<slug>.sh` per pack plus `all.sh`
- `tools/install_plan.py` - generates and `--check`s `install/*.sh` from `catalog.json` and `tools/packs.json`
- `site/` - static gallery, pack atlas (`site/packs.html`) and stage music guide (`site/stages.html`) deployed to GitHub Pages by `pages.yml` from `catalog.json`, `pack-atlas.json`, `stage-guide.json`, `previews/` and `install/`
- `.github/workflows/` - previews (PR and push), pages (gallery), SAST (semgrep), gitleaks

## Conventions

- Every `chars/`, `stages/` or `umf/` zip needs a matching preview in `previews/`. `check_previews.py` fails the PR otherwise.
- Zip layout must not contain absolute paths or `..` entries.
- `pack_umf.py` uses fixed timestamps for reproducible zips; keep it that way.
- Credit: every zip needs its pack in `tools/packs.json`; `catalog.py --check` fails otherwise.
- The README from `<!-- catalog:start -->` down is generated: edit `tools/catalog.py` or `tools/packs.json`, never the tables.
- `cards.json` is generated from `umf/*.zip` by `tools/cards.py` and checked in `previews.yml`: edit the fighter zips or the generator, never `cards.json` by hand.
- `move-index.json` is generated from `cards.json` and `catalog.json` by `tools/move_index.py` and checked in `previews.yml`: never edit it by hand.
- `roster-ranking.json` is generated from `cards.json` and `catalog.json` by `tools/roster_ranking.py` and checked in `previews.yml`: never edit it by hand.
- `bond-map.json` is generated from `tools/native/bonds/*.toml`, `catalog.json` and `cards.json` by `tools/bond_map.py` and checked in `previews.yml`: never edit it by hand. It never publishes withheld links/dialogue.
- `manual.json` is generated by `tools/manual.py` and checked in `previews.yml`: never edit `manual.json` by hand.
- `pack-atlas.json` is generated from `catalog.json` and `tools/packs.json` by `tools/pack_atlas.py` and checked in `previews.yml`: never edit it by hand. It carries no SHA-256 or download URLs; `install/` and SHA-256 belong to `tools/install_plan.py`.
- `voice-lines.json` is generated from `tools/native/stories/*.toml`, `tools/native/words/*.toml`, `cards.json` and `catalog.json` by `tools/voice_lines.py` and checked in `previews.yml`: never edit it by hand; withheld characters never appear in it.
- `stage-guide.json` is generated from `catalog.json`, `tools/packs.json` and `stages/*.zip` by `tools/stage_guide.py` and checked in `previews.yml`: never edit it by hand.
- `zip-inventory.json` is generated from `catalog.json` and the zips by `tools/zip_inventory.py` and checked in `previews.yml`: never edit it by hand.
- `credits.json` is generated from `catalog.json`, `tools/packs.json`, `PERSONAGENS-NAO-HOSPEDADOS.md` and `tools/native/withheld.py` by `tools/credits.py` and checked in `previews.yml`: never edit it by hand; never publish a zip link for a withheld character.
- `evolution-tree.json` is generated from `tools/native/ladders/*.toml`, `cards.json` and `catalog.json` by `tools/evolution_tree.py` and checked in `previews.yml`: never edit it by hand.
- `install/*.sh` is generated from `catalog.json` and `tools/packs.json` by `tools/install_plan.py` and checked in `previews.yml`: never edit those scripts by hand.
- Zip only: upload each character as one whole `.zip`. Do not also commit an extracted folder duplicating the zip's content; the zip keeps the repo organized and grouped. Existing folders are not deleted without an explicit request.
- `check_previews.py` compares a `umf/<Nome>.zip` with `umf/<Nome>/` only when that folder exists; zip-only UMF packs are valid.

## Regras (pt-BR)

- Só o zip: suba cada personagem como um único `.zip` completo. Não commite também a pasta extraída duplicando o conteúdo do zip; o zip deixa o repositório mais organizado e agrupado. Pastas já existentes não são apagadas sem pedido explícito.
- O `check_previews.py` só compara `umf/<Nome>.zip` com `umf/<Nome>/` quando a pasta existe; pacotes UMF só com zip são válidos.
- O `credits.json` é gerado de `catalog.json` + `tools/packs.json` + `PERSONAGENS-NAO-HOSPEDADOS.md` + `tools/native/withheld.py` por `tools/credits.py` e checado em `previews.yml`: nunca editá-lo à mão; nunca publicar link de zip de personagem não hospedado.

## Gotchas

- The original Ultimate MUGEN fighters (pack "Lutadores originais do Ultimate MUGEN") are zip only and this repo is their source of truth. ultimate-mugen builds fetch them at the commit pinned in its `fighters.lock.json`: after changing one, run `node scripts/fetch-fighters.mjs --pin <commit>` there. The zips are generated: edit `tools/originals/recipes/<Nome>.toml` (or `forms/<Nome>.json` for a form written from scratch, `kits/<Nome>.json` for a rebuilt move list) and run `tools/originals/rework.py` on the packs of commit `75ec742`, never on the current ones.
- A fighter zip is complete: `check_previews.py` fails a JSON whose `extends` or `spriteSet` names someone else. A form `character` may name another fighter, and only one whose zip is in `umf/`: the game hides the form of whoever does not have that one installed. Besides the JSON and the sprites, `sprites/voice.json` + `sprites/voice.ogg` hold its move voices (the 22 originals have none on purpose: theirs were low-quality AI audio) and `sprites/model.json` + `sprites/model*.glb` + `sprites/model_portrait.png` make it a 3D fighter. Keep the JSON in the layout written by `scripts/umf2-migrate.mjs` in ultimate-mugen.
- If `umf/<Nome>/` exists, `umf/<Nome>.zip` is generated from it: edit the folder, then run `pack_umf.py`; do not edit the zip by hand.
- `Goku_SSJ4_UMF` and `Goku_SSJ4_Vision_UMF` keep their moves in their own folder; profile, lines, relations and forms come from `tools/native/words/<Nome>.toml`: edit it and run `python tools/native/words.py`. The Vision's moves come from `tools/overlays/goku_ssj4_vision_extra.json`: edit it, run `python tools/overlays/layer.py goku_ssj4_vision` and then `pack_umf.py`.
- `umf/<Nome>_UMF.zip` of a fighter that has a `tools/native/specs/<Nome>.toml` is generated: edit the spec and run `tools/native/build.py`, never the zip. `MUGEN2UMF` is the `mugen2umf` binary of ultimate-mugen (`cargo build --release -p mugen2umf`).
- The strength of a converted fighter comes from `tools/levels.toml` (one level per fighter, universe by universe): edit it and run `python tools/balance.py --write <Nome>`, then `python tools/catalog.py`. `stats.attack` is that level and is what the menus show; `mugen.constants["data.attack"]` is the level times `gain`, the scale of the author's own damage numbers, so never compare two fighters by it.
- The game draws every fighter at the height of Goku SSJ4 Vision, whatever the size of the drawing. A giant or a short one of the stories gets `stature` in `tools/levels.toml` (1 = standard); `tools/balance.py --write <Nome>` puts it in the pack. `overhead` is the share of the standing pose that is a weapon or a raised hand above the head, so the body still gets the right height.
- What a fighter says lives in `tools/native/{stories,exact,words,ladders,bonds}/*.toml`, always `[en, pt, es]`. After editing any line run `python tools/native/words.py --packs`: it writes the lines into every hosted pack without the game binary and changes nothing else in the zip. After a merge conflict in a zip take the other side and run it again. A line has to make sense alone, from that fighter, to anyone: `intro` is said before the first blow, `taunt` in the middle of the fight. The same command empties the dialogue some authors drew as pictures (`tools/native/painted.py`), so run it after rebuilding one of those packs too.
- Transformations that turn a fighter into another one come from `tools/native/ladders/<name>.toml`: after changing a step, rebuild every fighter below it (`build.py`, or `words.py` for the ones that use it). `test_ladder.py` fails when a pack and its ladder differ.
- A spec with `from` is a new look of another spec: same original, colors changed by `tools/native/repaint.py` from its `[paint]` table.
- Once `umf/<Nome>_UMF.zip` is in, the original leaves `chars/`. `tools/native/original.py` reads it from the commit before the one that removed it, so never rewrite the history of this repository. It needs a full clone (`--filter=blob:none` works) and also covers Carnage, who came inside `Venom.zip`. A squash merge drops the source from `main`: list the commit in `SQUASHED` there, or merge with a merge commit.
- The credit lives in the `credit` field of the spec. The pack carries the author's own texts in `author/` (without e-mail addresses), the credit in the JSON and the comparison with the original in `parity.md`.
- Read the author's text before adding anything. A character whose author asks for permission before hosting goes to `PERSONAGENS-NAO-HOSPEDADOS.md` (with a download link) and to `tools/native/withheld.py`, never to `chars/` or `umf/`; `test_native_specs.py` fails otherwise. Its recipe (`specs/` or `remakes/`) and its relations stay. No Pokémon or Nintendo content.
- Every fighter in `remakes/` is withheld: `remake.py --out <folder>` builds it on your own machine from the author's zip in `chars/`, which must not be committed.
- Do not commit `__pycache__/` (already in `.gitignore`).
- The zips add up to more than 2 GB. Use the light clone above unless the task needs them.
- The gallery (`site/index.html`) and the pack atlas (`site/packs.html`) are single files with no build step or dependency; keep them that way.
