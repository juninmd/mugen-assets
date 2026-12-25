# mugen-assets

Personagens, stages e lutadores UMF empacotados em `.zip` para o [ultimate-mugen](https://github.com/juninmd/ultimate-mugen). Conteúdo apenas: ferramentas Python geram prévias, catálogo e a galeria estática.

**[Abrir a galeria](https://juninmd.github.io/mugen-assets/)**: busca, filtros por tipo e por pack, créditos e download de cada zip.

[![Galeria filtrada pelos lutadores do Ultimate MUGEN](docs/screenshots/gallery.png)](https://juninmd.github.io/mugen-assets/)

## Baixar

Um pacote só, sem clonar (troque a pasta e o nome; a lista está no [`catalog.json`](catalog.json)):

```bash
curl -LO https://github.com/juninmd/mugen-assets/raw/main/umf/Cabure_UMF.zip
```

O repositório inteiro passa de 2 GB. Para mexer só na galeria, nas ferramentas ou na documentação, este clone baixa cerca de 40 MB:

```bash
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/juninmd/mugen-assets
cd mugen-assets
git sparse-checkout set --no-cone '/*' '!/chars/' '!/stages/' '!/umf/'
git checkout
```

Nesse clone leve, `catalog.py --check`, `check_previews.py` e o teste das fichas nativas falham, porque precisam dos zips.

## Layout

- `chars/<Nome>.zip` — `<Nome>/<Nome>.def` e os arquivos do personagem.
- `stages/<Nome>.zip` — caminhos relativos à raiz do MUGEN: `stages/*.def`, `stages/*.sff` e `sound/*` (música, quando existe).
- `umf/<Nome>.zip` — lutador `umf/2` do ultimate-mugen: `<id>.json` e `sprites/` (`01_idle.png` ou `meta.json` + imagens). A pasta `umf/<Nome>/` é opcional; quando existe, o zip é gerado a partir dela por `python tools/pack_umf.py <Nome>` e o CI confere que os dois batem.
- Os lutadores originais do Ultimate MUGEN (pack "Lutadores originais do Ultimate MUGEN" em `tools/packs.json`) moram aqui em `umf/`. O build do jogo baixa esses zips no commit fixado em `fighters.lock.json` do ultimate-mugen; quem quer só personagens M.U.G.E.N compila sem eles.
- `umf/<Nome>_UMF.zip` com ficha em `tools/native/specs/` é a versão nativa do personagem de mesmo nome em `chars/`: golpes originais iguais aos do autor, tamanho acertado entre os lutadores, perfil em três idiomas e cinco habilidades novas tiradas da história dele, feitas com os próprios quadros do personagem. O original continua em `chars/`, e os créditos e textos do autor vão dentro do pacote.
- `previews/<chars|stages|umf>/<Nome>.png` — uma prévia por zip, mesmo nome.
- `tools/` — gerador de prévias, empacotador UMF, leitor de `.sff`/`.def`, verificador, gerador do catálogo e testes.
- `tools/packs.json` — pack de origem de cada zip (nomes exatos ou padrões `fnmatch`), com créditos.
- `catalog.json` — gerado: autor, pack, tamanho, sha256, música e paridade UMF de cada zip.
- `site/index.html` — galeria estática publicada no GitHub Pages por `.github/workflows/pages.yml`.

## Requisitos

- Python 3.12+
- Dependências de prévia: `pip install -r tools/requirements.txt` (Pillow e NumPy fixados). `check_previews.py` e `catalog.py` usam só a biblioteca padrão.

## Comandos

```bash
pip install -r tools/requirements.txt
python tools/preview.py chars/NovoChar.zip stages/NovoStage.zip   # gera prévias
python tools/pack_umf.py <Nome>                                   # reconstrói umf/<Nome>.zip a partir da pasta
MUGEN2UMF=<caminho> python tools/native/build.py <Nome>            # refaz umf/<Nome>_UMF.zip a partir de chars/ e da ficha
python tools/check_previews.py                                    # confere zips, prévias, layout e .def
python tools/catalog.py                                           # regenera catalog.json e as galerias abaixo
python tools/catalog.py --check                                   # CI: falha se algo estiver desatualizado
python -m unittest discover -s tools -p "test_*.py"               # testes das ferramentas
```

Para ver a galeria no computador, monte a pasta como o `pages.yml` faz e abra http://localhost:8000:

```bash
mkdir -p _site && cp site/index.html catalog.json tools/packs.json _site/ && cp -r previews _site/
python -m http.server 8000 -d _site
```

O gerador de prévias lê `.sff` (v1 e v2): personagem mostra retrato `(9000,1)` e pose parada `(0,0)`; stage monta as camadas do `[BGdef]`.

## Lutadores nativos

Cada lutador convertido nasce de uma ficha curta em `tools/native/specs/<Nome>.toml`. Para mudar um golpe, o tamanho ou a história, edite a ficha e rode o `build.py`; o zip nunca é editado à mão.

| Campo | O que define |
|---|---|
| `height`, `scale` | altura na tela (113 é a referência) e o fator aplicado ao desenho original, com distâncias e efeitos juntos |
| `attack`, `life` | força e vida em relação ao original |
| `bio`, `title`, `quotes`, `nation`, `team`, `style` | perfil; as palavras comuns vêm de `lexicon.toml` |
| `element`, `fx`, `color`, `form`, `passive` | elemento, cor dos efeitos, transformação e habilidade passiva |
| `specials`, `super`, `ultimate` | golpes novos: `do` escolhe o modelo em `moves.py` e `pose` diz qual ação original do personagem é usada; `damage` compensa o autor que já corta o dano de combos longos |

O `build.py` precisa do binário `mugen2umf` do ultimate-mugen (`cargo build --release -p mugen2umf`, caminho em `MUGEN2UMF`) e do `ffmpeg`. Ele escolhe sozinho um comando livre para cada golpe novo, para nunca tomar o lugar de um golpe do autor.

A história do lutador fica em dois lugares, sempre em inglês, português e espanhol, e `python tools/native/story.py` confere tudo:

| Arquivo | O que guarda |
|---|---|
| `tools/native/stories/<Nome>.toml` | por que ele entrou no torneio, as transformações (cada uma com um golpe só dela), o golpe extra e as falas de abertura, provocação, vitória, transformação e vida baixa |
| `tools/native/bonds/<universo>.toml` | quem conhece quem: rival, inimigo, família, amigo, mestre, companheiro de time ou amor, com o diálogo dos dois lados |

A Black Widow tem golpes escritos à mão em `tools/black_widow_extra.json`; `python tools/native/hand.py` soma a esses golpes a história dela, com as mesmas formas, combo, falas e relações dos outros.

Os dois Goku SSJ4 têm golpes feitos fora daqui. `python tools/native/words.py` lê `tools/native/words/<Nome>.toml` e põe no pacote o perfil, as falas, as relações e o nome das transformações, sem mexer em nenhum golpe. Ele também atualiza as relações dentro do pacote de quem os conhece.

### Refeitos do zero

Superman, Mulher-Maravilha, Lobo, Caçador de Marte e Thor não são convertidos: `tools/native/remake.py` monta cada um a partir de `tools/native/remakes/<Nome>.toml` e usa só os desenhos do zip de `chars/`. Movimento, tempos, caixas de acerto, comandos, golpes, efeitos, sons, história e falas são nossos.

```bash
python tools/native/remake.py                                # refaz os cinco zips em umf/
python tools/native/remake.py --out /tmp/refeitos superman   # um só, aberto numa pasta, para testar
```

Na ficha, `stand`, `crouch` e `air` dizem qual desenho cada botão usa (`"240@3"` é o terceiro quadro da ação 240, o que acerta), `strings` são as sequências do mesmo botão, `throw` é o agarrão e `scenes` são entrada, vitória, provocação e derrota.

Os autores desses desenhos pedem autorização antes de alguém hospedar ou reaproveitar as sprites. Os cinco pacotes ficam aqui porque o repositório é privado e de uso pessoal: o crédito vai na ficha e no `README.txt`, e os textos do autor vão em `author/`. Eles não podem entrar no jogo público, nem este repositório pode voltar a ser público com eles, sem a autorização dos autores.

## Adicionar conteúdo

Todo zip em `chars/`, `stages/` ou `umf/` precisa de uma print em `previews/<chars|stages|umf>/<mesmo nome>.png` e de uma entrada em `tools/packs.json` com o pack de origem (nome exato ou padrão como `Buckus_*`). O CI bloqueia o PR se:

- faltar print, o zip estiver corrompido, não seguir o layout acima, tiver caminhos absolutos/`..` ou passar de 50 MB (`tools/check_previews.py`);
- o `.def` citar um arquivo que não está no zip (`[Files]` do personagem, `spr` do stage). Arquivos do motor, como `common1.cns`, são aceitos. Música de stage ausente só gera aviso;
- o README ou o `catalog.json` não baterem com os zips (`tools/catalog.py --check`);
- os testes falharem (`python -m unittest discover -s tools -p "test_*.py"`).

## CI e publicação

- `.github/workflows/previews.yml` roda em PRs e pushes na `main`: `check_previews.py`, `catalog.py --check` e a suíte de testes.
- `.github/workflows/validate.yml` chama o `reusable-validate.yml` do `juninmd/base-actions` em PRs, rodando validação e auditoria do repositório.
- `.github/workflows/security.yml`, `sast.yml` e `comments-scan.yml` chamam os guardrails de segurança do `juninmd/base-actions` (histórico git, filesystem e comentários/issues).
- `.github/workflows/pages.yml` monta e publica a galeria em https://juninmd.github.io/mugen-assets/ a partir de `site/`, `catalog.json`, `tools/packs.json` e `previews/`.

<!-- catalog:start -->
<!-- Gerado por tools/catalog.py a partir dos zips e de tools/packs.json. Não edite à mão. -->
## Origem

Pack de origem de cada zip (mapa em `tools/packs.json`):

| Pack | Conteúdo usado |
|---|---|
| [Dragon Ball x Naruto Storm Budokai Mugen](https://archive.org/details/dragon-ball-x-naruto-storm-budokai-mugen) | 30 chars, 8 stages (8 com música), 29 lutadores UMF |
| [DC Comics Mugenation Project](https://archive.org/details/dc-comics-mugenation-project-for-android-pc-unotag.-7z) | 20 chars, 5 stages (5 com música), 20 lutadores UMF |
| [Marvel Mugenation Project 2021](https://archive.org/details/marvel-mugenation-project-2021-for-android-pc.-7z) | 20 chars, 5 stages (4 com música), 19 lutadores UMF |
| [Ferchogt X's Mugen Characters](https://archive.org/details/ferchogt-x-mugen-characters) | 2 chars, 2 lutadores UMF |
| [Buckus's Mugen Characters](https://archive.org/details/Buckus-mugen-characters) | 16 chars, 16 lutadores UMF |
| [Rikard's Mugen Characters](https://archive.org/details/Rikard-mugen-characters) | 3 chars, 3 lutadores UMF |
| [Choujin's Mugen Stuff](https://archive.org/details/choujin-mugen-stuff) | 6 chars, 12 stages (0 com música), 6 lutadores UMF |
| [Pokemon Type Stage (MUGEN)](https://archive.org/details/pokemon-type-stage_202508) | 13 stages (13 com música) |
| Stages avulsos no archive.org | 8 stages (5 com música) |
| Goku SSJ4 por _Vision (enviado pelo dono do repositório) | 1 chars |
| [Lutadores originais do Ultimate MUGEN](https://github.com/juninmd/ultimate-mugen) | 26 lutadores UMF |
| [Conversões umf/2 com mugen2umf (ultimate-mugen)](https://github.com/juninmd/ultimate-mugen) | 3 lutadores UMF |

Personagens e stages pertencem aos seus autores originais (veja o readme dentro de cada zip). Franquias são marcas de seus donos; uso pessoal, não comercial.

Galeria com busca e filtros: https://juninmd.github.io/mugen-assets/ · catálogo legível por máquina: [`catalog.json`](catalog.json)

## Personagens (98)

<table>
<tr><td align="center"><img src="previews/chars/Aquaman.png" width="200"><br><sub>Aquaman</sub></td><td align="center"><img src="previews/chars/bane.png" width="200"><br><sub>bane</sub></td><td align="center"><img src="previews/chars/Batman_Rebirth.png" width="200"><br><sub>Batman_Rebirth</sub></td><td align="center"><img src="previews/chars/blackadam.png" width="200"><br><sub>blackadam</sub></td></tr>
<tr><td align="center"><img src="previews/chars/BlackPanther.png" width="200"><br><sub>BlackPanther</sub></td><td align="center"><img src="previews/chars/BlackWidow.png" width="200"><br><sub>BlackWidow</sub></td><td align="center"><img src="previews/chars/Buckus_Asura.png" width="200"><br><sub>Buckus_Asura</sub></td><td align="center"><img src="previews/chars/Buckus_Axel.png" width="200"><br><sub>Buckus_Axel</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Buckus_CapAmerica.png" width="200"><br><sub>Buckus_CapAmerica</sub></td><td align="center"><img src="previews/chars/Buckus_Cyclops.png" width="200"><br><sub>Buckus_Cyclops</sub></td><td align="center"><img src="previews/chars/Buckus_Dudley.png" width="200"><br><sub>Buckus_Dudley</sub></td><td align="center"><img src="previews/chars/Buckus_Eins.png" width="200"><br><sub>Buckus_Eins</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Buckus_Gambit.png" width="200"><br><sub>Buckus_Gambit</sub></td><td align="center"><img src="previews/chars/Buckus_Ghostkick.png" width="200"><br><sub>Buckus_Ghostkick</sub></td><td align="center"><img src="previews/chars/Buckus_Haggar.png" width="200"><br><sub>Buckus_Haggar</sub></td><td align="center"><img src="previews/chars/Buckus_Marrow.png" width="200"><br><sub>Buckus_Marrow</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Buckus_Ortega.png" width="200"><br><sub>Buckus_Ortega</sub></td><td align="center"><img src="previews/chars/Buckus_Scorp.png" width="200"><br><sub>Buckus_Scorp</sub></td><td align="center"><img src="previews/chars/Buckus_Sean.png" width="200"><br><sub>Buckus_Sean</sub></td><td align="center"><img src="previews/chars/Buckus_Tiger.png" width="200"><br><sub>Buckus_Tiger</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Buckus_Yang.png" width="200"><br><sub>Buckus_Yang</sub></td><td align="center"><img src="previews/chars/Buckus_Yun.png" width="200"><br><sub>Buckus_Yun</sub></td><td align="center"><img src="previews/chars/CaptainAmerica.png" width="200"><br><sub>CaptainAmerica</sub></td><td align="center"><img src="previews/chars/Cell_Perfect_Form.png" width="200"><br><sub>Cell_Perfect_Form</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Choujin_Android16.png" width="200"><br><sub>Choujin_Android16</sub></td><td align="center"><img src="previews/chars/Choujin_Biohazard.png" width="200"><br><sub>Choujin_Biohazard</sub></td><td align="center"><img src="previews/chars/Choujin_Bristol.png" width="200"><br><sub>Choujin_Bristol</sub></td><td align="center"><img src="previews/chars/Choujin_Daimaoh.png" width="200"><br><sub>Choujin_Daimaoh</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Choujin_DrGero.png" width="200"><br><sub>Choujin_DrGero</sub></td><td align="center"><img src="previews/chars/Choujin_MrSatan.png" width="200"><br><sub>Choujin_MrSatan</sub></td><td align="center"><img src="previews/chars/Cyclops.png" width="200"><br><sub>Cyclops</sub></td><td align="center"><img src="previews/chars/Darkseid.png" width="200"><br><sub>Darkseid</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Deadpool.png" width="200"><br><sub>Deadpool</sub></td><td align="center"><img src="previews/chars/Deidara.png" width="200"><br><sub>Deidara</sub></td><td align="center"><img src="previews/chars/Doctor_Doom.png" width="200"><br><sub>Doctor_Doom</sub></td><td align="center"><img src="previews/chars/DoctorStrange.png" width="200"><br><sub>DoctorStrange</sub></td></tr>
<tr><td align="center"><img src="previews/chars/doomsday.png" width="200"><br><sub>doomsday</sub></td><td align="center"><img src="previews/chars/Freezer_4_Form.png" width="200"><br><sub>Freezer_4_Form</sub></td><td align="center"><img src="previews/chars/Future_Trunks.png" width="200"><br><sub>Future_Trunks</sub></td><td align="center"><img src="previews/chars/Ghost_Rider.png" width="200"><br><sub>Ghost_Rider</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Gohan_Teen_SS2.png" width="200"><br><sub>Gohan_Teen_SS2</sub></td><td align="center"><img src="previews/chars/Gohan_Ultimate.png" width="200"><br><sub>Gohan_Ultimate</sub></td><td align="center"><img src="previews/chars/Goku_Base.png" width="200"><br><sub>Goku_Base</sub></td><td align="center"><img src="previews/chars/Goku_SS.png" width="200"><br><sub>Goku_SS</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Goku_SS2.png" width="200"><br><sub>Goku_SS2</sub></td><td align="center"><img src="previews/chars/Goku_SS3.png" width="200"><br><sub>Goku_SS3</sub></td><td align="center"><img src="previews/chars/Goku_SS4.png" width="200"><br><sub>Goku_SS4</sub></td><td align="center"><img src="previews/chars/Goku_SSJ4_Vision.png" width="200"><br><sub>Goku_SSJ4_Vision</sub></td></tr>
<tr><td align="center"><img src="previews/chars/GreenArrow_G.png" width="200"><br><sub>GreenArrow_G</sub></td><td align="center"><img src="previews/chars/Hashirama.png" width="200"><br><sub>Hashirama</sub></td><td align="center"><img src="previews/chars/Hawkeye.png" width="200"><br><sub>Hawkeye</sub></td><td align="center"><img src="previews/chars/Hiruzen.png" width="200"><br><sub>Hiruzen</sub></td></tr>
<tr><td align="center"><img src="previews/chars/IncredibleHulk.png" width="200"><br><sub>IncredibleHulk</sub></td><td align="center"><img src="previews/chars/Ironman.png" width="200"><br><sub>Ironman</sub></td><td align="center"><img src="previews/chars/Itachi.png" width="200"><br><sub>Itachi</sub></td><td align="center"><img src="previews/chars/Jiraiya.png" width="200"><br><sub>Jiraiya</sub></td></tr>
<tr><td align="center"><img src="previews/chars/JohnStewartwil.png" width="200"><br><sub>JohnStewartwil</sub></td><td align="center"><img src="previews/chars/Kid_Buu.png" width="200"><br><sub>Kid_Buu</sub></td><td align="center"><img src="previews/chars/Krilin.png" width="200"><br><sub>Krilin</sub></td><td align="center"><img src="previews/chars/Lobo.png" width="200"><br><sub>Lobo</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Loki.png" width="200"><br><sub>Loki</sub></td><td align="center"><img src="previews/chars/Madara_Revived.png" width="200"><br><sub>Madara_Revived</sub></td><td align="center"><img src="previews/chars/Magneto.png" width="200"><br><sub>Magneto</sub></td><td align="center"><img src="previews/chars/MartianManhunter.png" width="200"><br><sub>MartianManhunter</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Minato.png" width="200"><br><sub>Minato</sub></td><td align="center"><img src="previews/chars/MvC2_Cyborg.png" width="200"><br><sub>MvC2_Cyborg</sub></td><td align="center"><img src="previews/chars/MvC2_Iori.png" width="200"><br><sub>MvC2_Iori</sub></td><td align="center"><img src="previews/chars/MvC2_Sonson.png" width="200"><br><sub>MvC2_Sonson</sub></td></tr>
<tr><td align="center"><img src="previews/chars/MvC_DeathstrokeEO.png" width="200"><br><sub>MvC_DeathstrokeEO</sub></td><td align="center"><img src="previews/chars/MvC_Harley_Quinn.png" width="200"><br><sub>MvC_Harley_Quinn</sub></td><td align="center"><img src="previews/chars/Naruto_Sennin.png" width="200"><br><sub>Naruto_Sennin</sub></td><td align="center"><img src="previews/chars/Naruto_Start.png" width="200"><br><sub>Naruto_Start</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Nightwing_MvC.png" width="200"><br><sub>Nightwing_MvC</sub></td><td align="center"><img src="previews/chars/Obito.png" width="200"><br><sub>Obito</sub></td><td align="center"><img src="previews/chars/Orochimaru.png" width="200"><br><sub>Orochimaru</sub></td><td align="center"><img src="previews/chars/Pain.png" width="200"><br><sub>Pain</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Piccolo.png" width="200"><br><sub>Piccolo</sub></td><td align="center"><img src="previews/chars/Rikard_Kyashan.png" width="200"><br><sub>Rikard_Kyashan</sub></td><td align="center"><img src="previews/chars/Rikard_Mika.png" width="200"><br><sub>Rikard_Mika</sub></td><td align="center"><img src="previews/chars/Rikard_Sachiel.png" width="200"><br><sub>Rikard_Sachiel</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Sasuke_Akatsuki.png" width="200"><br><sub>Sasuke_Akatsuki</sub></td><td align="center"><img src="previews/chars/Shazam_G.png" width="200"><br><sub>Shazam_G</sub></td><td align="center"><img src="previews/chars/Silver_surfer.png" width="200"><br><sub>Silver_surfer</sub></td><td align="center"><img src="previews/chars/Spiderman.png" width="200"><br><sub>Spiderman</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Storm.png" width="200"><br><sub>Storm</sub></td><td align="center"><img src="previews/chars/Supergirl.png" width="200"><br><sub>Supergirl</sub></td><td align="center"><img src="previews/chars/superman.png" width="200"><br><sub>superman</sub></td><td align="center"><img src="previews/chars/Thanos.png" width="200"><br><sub>Thanos</sub></td></tr>
<tr><td align="center"><img src="previews/chars/The_Joker.png" width="200"><br><sub>The_Joker</sub></td><td align="center"><img src="previews/chars/TheFlashnew52.png" width="200"><br><sub>TheFlashnew52</sub></td><td align="center"><img src="previews/chars/Thor_Odinson.png" width="200"><br><sub>Thor_Odinson</sub></td><td align="center"><img src="previews/chars/Tobirama.png" width="200"><br><sub>Tobirama</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Trunks_Future_SS.png" width="200"><br><sub>Trunks_Future_SS</sub></td><td align="center"><img src="previews/chars/Tsunade.png" width="200"><br><sub>Tsunade</sub></td><td align="center"><img src="previews/chars/Vegeta_Majin.png" width="200"><br><sub>Vegeta_Majin</sub></td><td align="center"><img src="previews/chars/Venom.png" width="200"><br><sub>Venom</sub></td></tr>
<tr><td align="center"><img src="previews/chars/Wolverine.png" width="200"><br><sub>Wolverine</sub></td><td align="center"><img src="previews/chars/Wonder_Woman_New52.png" width="200"><br><sub>Wonder_Woman_New52</sub></td></tr>
</table>

## Stages (51)

<table>
<tr><td align="center"><img src="previews/stages/Abandoned_Bus_Station.png" width="260"><br><sub>Abandoned_Bus_Station</sub></td><td align="center"><img src="previews/stages/Academia_Ninja.png" width="260"><br><sub>Academia_Ninja</sub></td><td align="center"><img src="previews/stages/Amys_Room.png" width="260"><br><sub>Amys_Room</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Android_Market.png" width="260"><br><sub>Android_Market</sub></td><td align="center"><img src="previews/stages/AvengersDay_1.1Zoom.png" width="260"><br><sub>AvengersDay_1.1Zoom</sub></td><td align="center"><img src="previews/stages/Barney_Music_Town.png" width="260"><br><sub>Barney_Music_Town</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Campo3.png" width="260"><br><sub>Campo3</sub></td><td align="center"><img src="previews/stages/Choujin_Armageddon.png" width="260"><br><sub>Choujin_Armageddon</sub></td><td align="center"><img src="previews/stages/Choujin_Bamboo.png" width="260"><br><sub>Choujin_Bamboo</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Dino_Desert.png" width="260"><br><sub>Choujin_Dino_Desert</sub></td><td align="center"><img src="previews/stages/Choujin_Frieza_Spaceship.png" width="260"><br><sub>Choujin_Frieza_Spaceship</sub></td><td align="center"><img src="previews/stages/Choujin_Hope.png" width="260"><br><sub>Choujin_Hope</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Inside_Spaceship.png" width="260"><br><sub>Choujin_Inside_Spaceship</sub></td><td align="center"><img src="previews/stages/Choujin_Jurassic_Jungle.png" width="260"><br><sub>Choujin_Jurassic_Jungle</sub></td><td align="center"><img src="previews/stages/Choujin_Northern_Capital.png" width="260"><br><sub>Choujin_Northern_Capital</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Room_of_Spirit_and_Time.png" width="260"><br><sub>Choujin_Room_of_Spirit_and_Time</sub></td><td align="center"><img src="previews/stages/Choujin_Shinden.png" width="260"><br><sub>Choujin_Shinden</sub></td><td align="center"><img src="previews/stages/Choujin_Suikoenbu_Shijin.png" width="260"><br><sub>Choujin_Suikoenbu_Shijin</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Tsuki.png" width="260"><br><sub>Choujin_Tsuki</sub></td><td align="center"><img src="previews/stages/Christ_the_Redeemer.png" width="260"><br><sub>Christ_the_Redeemer</sub></td><td align="center"><img src="previews/stages/DarkCerebro-X3TOG%28GBA%29_1.1Zoom.png" width="260"><br><sub>DarkCerebro-X3TOG(GBA)_1.1Zoom</sub></td></tr>
<tr><td align="center"><img src="previews/stages/dbcity.png" width="260"><br><sub>dbcity</sub></td><td align="center"><img src="previews/stages/dbnamek.png" width="260"><br><sub>dbnamek</sub></td><td align="center"><img src="previews/stages/dbz_kame_house.png" width="260"><br><sub>dbz_kame_house</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Examendechunnin.png" width="260"><br><sub>Examendechunnin</sub></td><td align="center"><img src="previews/stages/Final_Destination.png" width="260"><br><sub>Final_Destination</sub></td><td align="center"><img src="previews/stages/Gotham-City.png" width="260"><br><sub>Gotham-City</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Grand_Fisher_Stage.png" width="260"><br><sub>Grand_Fisher_Stage</sub></td><td align="center"><img src="previews/stages/Hall_of_Justice.png" width="260"><br><sub>Hall_of_Justice</sub></td><td align="center"><img src="previews/stages/HydraAircraftBase_1.1Zoom.png" width="260"><br><sub>HydraAircraftBase_1.1Zoom</sub></td></tr>
<tr><td align="center"><img src="previews/stages/KryptonDestroyed.png" width="260"><br><sub>KryptonDestroyed</sub></td><td align="center"><img src="previews/stages/Liu_Kang_Tomb_MKD.png" width="260"><br><sub>Liu_Kang_Tomb_MKD</sub></td><td align="center"><img src="previews/stages/LTDsLexcorpDemolished.png" width="260"><br><sub>LTDsLexcorpDemolished</sub></td></tr>
<tr><td align="center"><img src="previews/stages/OscorpLab_1.1Zoom.png" width="260"><br><sub>OscorpLab_1.1Zoom</sub></td><td align="center"><img src="previews/stages/Pokemon_DragonType.png" width="260"><br><sub>Pokemon_DragonType</sub></td><td align="center"><img src="previews/stages/Pokemon_ElectricType.png" width="260"><br><sub>Pokemon_ElectricType</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Pokemon_FairyType.png" width="260"><br><sub>Pokemon_FairyType</sub></td><td align="center"><img src="previews/stages/Pokemon_FireType.png" width="260"><br><sub>Pokemon_FireType</sub></td><td align="center"><img src="previews/stages/Pokemon_FlyingType.png" width="260"><br><sub>Pokemon_FlyingType</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Pokemon_GhostType.png" width="260"><br><sub>Pokemon_GhostType</sub></td><td align="center"><img src="previews/stages/Pokemon_GroundType.png" width="260"><br><sub>Pokemon_GroundType</sub></td><td align="center"><img src="previews/stages/Pokemon_IceType.png" width="260"><br><sub>Pokemon_IceType</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Pokemon_NormalType.png" width="260"><br><sub>Pokemon_NormalType</sub></td><td align="center"><img src="previews/stages/Pokemon_PoisonType.png" width="260"><br><sub>Pokemon_PoisonType</sub></td><td align="center"><img src="previews/stages/Pokemon_PsychicType.png" width="260"><br><sub>Pokemon_PsychicType</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Pokemon_RockType.png" width="260"><br><sub>Pokemon_RockType</sub></td><td align="center"><img src="previews/stages/Pokemon_WaterType.png" width="260"><br><sub>Pokemon_WaterType</sub></td><td align="center"><img src="previews/stages/Sunset_Bliss.png" width="260"><br><sub>Sunset_Bliss</sub></td></tr>
<tr><td align="center"><img src="previews/stages/tenkaichiHR.png" width="260"><br><sub>tenkaichiHR</sub></td><td align="center"><img src="previews/stages/WayneManorRuins_1.1Zoom.png" width="260"><br><sub>WayneManorRuins_1.1Zoom</sub></td><td align="center"><img src="previews/stages/xmagneto.png" width="260"><br><sub>xmagneto</sub></td></tr>
</table>

## Lutadores UMF (124)

<table>
<tr><td align="center"><img src="previews/umf/Akio_UMF.png" width="260"><br><sub>Akio_UMF</sub></td><td align="center"><img src="previews/umf/Alvor_UMF.png" width="260"><br><sub>Alvor_UMF</sub></td><td align="center"><img src="previews/umf/Aquaman_UMF.png" width="260"><br><sub>Aquaman_UMF<br>paridade IDENTICAL · 31/31 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/bane_UMF.png" width="260"><br><sub>bane_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td><td align="center"><img src="previews/umf/Batman_Rebirth_UMF.png" width="260"><br><sub>Batman_Rebirth_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td><td align="center"><img src="previews/umf/blackadam_UMF.png" width="260"><br><sub>blackadam_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/BlackPanther_UMF.png" width="260"><br><sub>BlackPanther_UMF<br>paridade IDENTICAL · 48/48 golpes</sub></td><td align="center"><img src="previews/umf/BlackWidow_UMF.png" width="260"><br><sub>BlackWidow_UMF<br>paridade IDENTICAL · 43/43 golpes</sub></td><td align="center"><img src="previews/umf/Bruno_UMF.png" width="260"><br><sub>Bruno_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Asura_UMF.png" width="260"><br><sub>Buckus_Asura_UMF<br>paridade IDENTICAL · 49/49 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Axel_UMF.png" width="260"><br><sub>Buckus_Axel_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_CapAmerica_UMF.png" width="260"><br><sub>Buckus_CapAmerica_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Cyclops_UMF.png" width="260"><br><sub>Buckus_Cyclops_UMF<br>paridade IDENTICAL · 45/45 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Dudley_UMF.png" width="260"><br><sub>Buckus_Dudley_UMF<br>paridade IDENTICAL · 43/43 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Eins_UMF.png" width="260"><br><sub>Buckus_Eins_UMF<br>paridade IDENTICAL · 45/45 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Gambit_UMF.png" width="260"><br><sub>Buckus_Gambit_UMF<br>paridade IDENTICAL · 45/45 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Ghostkick_UMF.png" width="260"><br><sub>Buckus_Ghostkick_UMF<br>paridade IDENTICAL · 49/49 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Haggar_UMF.png" width="260"><br><sub>Buckus_Haggar_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Marrow_UMF.png" width="260"><br><sub>Buckus_Marrow_UMF<br>paridade IDENTICAL · 51/51 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Ortega_UMF.png" width="260"><br><sub>Buckus_Ortega_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Scorp_UMF.png" width="260"><br><sub>Buckus_Scorp_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Sean_UMF.png" width="260"><br><sub>Buckus_Sean_UMF<br>paridade IDENTICAL · 47/47 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Tiger_UMF.png" width="260"><br><sub>Buckus_Tiger_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td><td align="center"><img src="previews/umf/Buckus_Yang_UMF.png" width="260"><br><sub>Buckus_Yang_UMF<br>paridade IDENTICAL · 43/43 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Buckus_Yun_UMF.png" width="260"><br><sub>Buckus_Yun_UMF<br>paridade IDENTICAL · 45/45 golpes</sub></td><td align="center"><img src="previews/umf/Byakuren_UMF.png" width="260"><br><sub>Byakuren_UMF</sub></td><td align="center"><img src="previews/umf/Cabure_UMF.png" width="260"><br><sub>Cabure_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/CaptainAmerica_UMF.png" width="260"><br><sub>CaptainAmerica_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td><td align="center"><img src="previews/umf/Cell_Perfect_Form_UMF.png" width="260"><br><sub>Cell_Perfect_Form_UMF<br>paridade IDENTICAL · 19/19 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_Android16_UMF.png" width="260"><br><sub>Choujin_Android16_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Choujin_Biohazard_UMF.png" width="260"><br><sub>Choujin_Biohazard_UMF<br>paridade IDENTICAL · 4/4 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_Bristol_UMF.png" width="260"><br><sub>Choujin_Bristol_UMF<br>paridade IDENTICAL · 40/40 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_Daimaoh_UMF.png" width="260"><br><sub>Choujin_Daimaoh_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Choujin_DrGero_UMF.png" width="260"><br><sub>Choujin_DrGero_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_MrSatan_UMF.png" width="260"><br><sub>Choujin_MrSatan_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/Cyclops_UMF.png" width="260"><br><sub>Cyclops_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Daichi_UMF.png" width="260"><br><sub>Daichi_UMF</sub></td><td align="center"><img src="previews/umf/Darkseid_UMF.png" width="260"><br><sub>Darkseid_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td><td align="center"><img src="previews/umf/Deadpool_UMF.png" width="260"><br><sub>Deadpool_UMF<br>paridade IDENTICAL · 51/51 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Deidara_UMF.png" width="260"><br><sub>Deidara_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Doctor_Doom_UMF.png" width="260"><br><sub>Doctor_Doom_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td><td align="center"><img src="previews/umf/DoctorStrange_UMF.png" width="260"><br><sub>DoctorStrange_UMF<br>paridade IDENTICAL · 42/42 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/doomsday_UMF.png" width="260"><br><sub>doomsday_UMF<br>paridade IDENTICAL · 29/29 golpes</sub></td><td align="center"><img src="previews/umf/Freezer_4_Form_UMF.png" width="260"><br><sub>Freezer_4_Form_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td><td align="center"><img src="previews/umf/Future_Trunks_UMF.png" width="260"><br><sub>Future_Trunks_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Garan_UMF.png" width="260"><br><sub>Garan_UMF</sub></td><td align="center"><img src="previews/umf/Ghost_Rider_UMF.png" width="260"><br><sub>Ghost_Rider_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/Gohan_Teen_SS2_UMF.png" width="260"><br><sub>Gohan_Teen_SS2_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Gohan_Ultimate_UMF.png" width="260"><br><sub>Gohan_Ultimate_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_Base_UMF.png" width="260"><br><sub>Goku_Base_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SS2_UMF.png" width="260"><br><sub>Goku_SS2_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Goku_SS3_UMF.png" width="260"><br><sub>Goku_SS3_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SS_UMF.png" width="260"><br><sub>Goku_SS_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SSJ4_UMF.png" width="260"><br><sub>Goku_SSJ4_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Goku_SSJ4_Vision_UMF.png" width="260"><br><sub>Goku_SSJ4_Vision_UMF<br>paridade IDENTICAL · 61/61 golpes</sub></td><td align="center"><img src="previews/umf/GreenArrow_G_UMF.png" width="260"><br><sub>GreenArrow_G_UMF<br>paridade IDENTICAL · 16/16 golpes</sub></td><td align="center"><img src="previews/umf/Haruki_UMF.png" width="260"><br><sub>Haruki_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Hashirama_UMF.png" width="260"><br><sub>Hashirama_UMF<br>paridade IDENTICAL · 13/13 golpes</sub></td><td align="center"><img src="previews/umf/Hawkeye_UMF.png" width="260"><br><sub>Hawkeye_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Hiruzen_UMF.png" width="260"><br><sub>Hiruzen_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Ichigo3D_UMF.png" width="260"><br><sub>Ichigo3D_UMF</sub></td><td align="center"><img src="previews/umf/IncredibleHulk_UMF.png" width="260"><br><sub>IncredibleHulk_UMF<br>paridade IDENTICAL · 46/46 golpes</sub></td><td align="center"><img src="previews/umf/Ironman_UMF.png" width="260"><br><sub>Ironman_UMF<br>paridade IDENTICAL · 34/34 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Itachi_UMF.png" width="260"><br><sub>Itachi_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td><td align="center"><img src="previews/umf/Jin_UMF.png" width="260"><br><sub>Jin_UMF</sub></td><td align="center"><img src="previews/umf/Jiraiya_UMF.png" width="260"><br><sub>Jiraiya_UMF<br>paridade IDENTICAL · 14/14 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/JohnStewartwil_UMF.png" width="260"><br><sub>JohnStewartwil_UMF<br>paridade IDENTICAL · 46/46 golpes</sub></td><td align="center"><img src="previews/umf/Kaito_UMF.png" width="260"><br><sub>Kaito_UMF</sub></td><td align="center"><img src="previews/umf/Kaname_UMF.png" width="260"><br><sub>Kaname_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Kid_Buu_UMF.png" width="260"><br><sub>Kid_Buu_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td><td align="center"><img src="previews/umf/Krilin_UMF.png" width="260"><br><sub>Krilin_UMF<br>paridade IDENTICAL · 18/18 golpes</sub></td><td align="center"><img src="previews/umf/Lian_UMF.png" width="260"><br><sub>Lian_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Lobo_UMF.png" width="260"><br><sub>Lobo_UMF</sub></td><td align="center"><img src="previews/umf/Loki_UMF.png" width="260"><br><sub>Loki_UMF<br>paridade IDENTICAL · 46/46 golpes</sub></td><td align="center"><img src="previews/umf/Madara_Revived_UMF.png" width="260"><br><sub>Madara_Revived_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Magneto_UMF.png" width="260"><br><sub>Magneto_UMF<br>paridade IDENTICAL · 34/34 golpes</sub></td><td align="center"><img src="previews/umf/Marlow_UMF.png" width="260"><br><sub>Marlow_UMF</sub></td><td align="center"><img src="previews/umf/MartianManhunter_UMF.png" width="260"><br><sub>MartianManhunter_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Minato_UMF.png" width="260"><br><sub>Minato_UMF<br>paridade IDENTICAL · 15/15 golpes</sub></td><td align="center"><img src="previews/umf/MvC2_Cyborg_UMF.png" width="260"><br><sub>MvC2_Cyborg_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/MvC2_Iori_UMF.png" width="260"><br><sub>MvC2_Iori_UMF<br>paridade IDENTICAL · 5/5 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/MvC2_Sonson_UMF.png" width="260"><br><sub>MvC2_Sonson_UMF<br>paridade IDENTICAL · 7/7 golpes</sub></td><td align="center"><img src="previews/umf/MvC_DeathstrokeEO_UMF.png" width="260"><br><sub>MvC_DeathstrokeEO_UMF<br>paridade IDENTICAL · 28/28 golpes</sub></td><td align="center"><img src="previews/umf/MvC_Harley_Quinn_UMF.png" width="260"><br><sub>MvC_Harley_Quinn_UMF<br>paridade IDENTICAL · 30/30 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Naruto_Sennin_UMF.png" width="260"><br><sub>Naruto_Sennin_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td><td align="center"><img src="previews/umf/Naruto_Start_UMF.png" width="260"><br><sub>Naruto_Start_UMF<br>paridade IDENTICAL · 13/13 golpes</sub></td><td align="center"><img src="previews/umf/Nightwing_MvC_UMF.png" width="260"><br><sub>Nightwing_MvC_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/NPC_Brute_UMF.png" width="260"><br><sub>NPC_Brute_UMF</sub></td><td align="center"><img src="previews/umf/NPC_Colossus_UMF.png" width="260"><br><sub>NPC_Colossus_UMF</sub></td><td align="center"><img src="previews/umf/NPC_Phantom_UMF.png" width="260"><br><sub>NPC_Phantom_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/NPC_Razor_UMF.png" width="260"><br><sub>NPC_Razor_UMF</sub></td><td align="center"><img src="previews/umf/NPC_Spitfire_UMF.png" width="260"><br><sub>NPC_Spitfire_UMF</sub></td><td align="center"><img src="previews/umf/Obito_UMF.png" width="260"><br><sub>Obito_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Oboro_UMF.png" width="260"><br><sub>Oboro_UMF</sub></td><td align="center"><img src="previews/umf/Orochimaru_UMF.png" width="260"><br><sub>Orochimaru_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Pain_UMF.png" width="260"><br><sub>Pain_UMF<br>paridade IDENTICAL · 14/14 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Piccolo_UMF.png" width="260"><br><sub>Piccolo_UMF<br>paridade IDENTICAL · 18/18 golpes</sub></td><td align="center"><img src="previews/umf/Rikard_Kyashan_UMF.png" width="260"><br><sub>Rikard_Kyashan_UMF<br>paridade IDENTICAL · 24/24 golpes</sub></td><td align="center"><img src="previews/umf/Rikard_Mika_UMF.png" width="260"><br><sub>Rikard_Mika_UMF<br>paridade IDENTICAL · 28/28 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Rikard_Sachiel_UMF.png" width="260"><br><sub>Rikard_Sachiel_UMF<br>paridade IDENTICAL · 25/25 golpes</sub></td><td align="center"><img src="previews/umf/Sasuke_Akatsuki_UMF.png" width="260"><br><sub>Sasuke_Akatsuki_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td><td align="center"><img src="previews/umf/Shazam_G_UMF.png" width="260"><br><sub>Shazam_G_UMF<br>paridade IDENTICAL · 25/25 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Shion_UMF.png" width="260"><br><sub>Shion_UMF</sub></td><td align="center"><img src="previews/umf/Silver_surfer_UMF.png" width="260"><br><sub>Silver_surfer_UMF<br>paridade IDENTICAL · 57/57 golpes</sub></td><td align="center"><img src="previews/umf/Spiderman_UMF.png" width="260"><br><sub>Spiderman_UMF<br>paridade IDENTICAL · 55/55 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Storm_UMF.png" width="260"><br><sub>Storm_UMF<br>paridade IDENTICAL · 49/49 golpes</sub></td><td align="center"><img src="previews/umf/Supergirl_UMF.png" width="260"><br><sub>Supergirl_UMF<br>paridade IDENTICAL · 33/33 golpes</sub></td><td align="center"><img src="previews/umf/superman_UMF.png" width="260"><br><sub>superman_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Suzume_UMF.png" width="260"><br><sub>Suzume_UMF</sub></td><td align="center"><img src="previews/umf/Sylene_UMF.png" width="260"><br><sub>Sylene_UMF</sub></td><td align="center"><img src="previews/umf/Thanos_UMF.png" width="260"><br><sub>Thanos_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/The_Joker_UMF.png" width="260"><br><sub>The_Joker_UMF<br>paridade IDENTICAL · 32/32 golpes</sub></td><td align="center"><img src="previews/umf/TheFlashnew52_UMF.png" width="260"><br><sub>TheFlashnew52_UMF<br>paridade IDENTICAL · 25/25 golpes</sub></td><td align="center"><img src="previews/umf/Thor_Odinson_UMF.png" width="260"><br><sub>Thor_Odinson_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Tobirama_UMF.png" width="260"><br><sub>Tobirama_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Trunks_Future_SS_UMF.png" width="260"><br><sub>Trunks_Future_SS_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Tsunade_UMF.png" width="260"><br><sub>Tsunade_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Valdric_UMF.png" width="260"><br><sub>Valdric_UMF</sub></td><td align="center"><img src="previews/umf/Vegeta_Majin_UMF.png" width="260"><br><sub>Vegeta_Majin_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Venom_UMF.png" width="260"><br><sub>Venom_UMF<br>paridade IDENTICAL · 39/39 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Vespera_UMF.png" width="260"><br><sub>Vespera_UMF</sub></td><td align="center"><img src="previews/umf/Volta_UMF.png" width="260"><br><sub>Volta_UMF</sub></td><td align="center"><img src="previews/umf/Wolverine_UMF.png" width="260"><br><sub>Wolverine_UMF<br>paridade IDENTICAL · 32/32 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Wonder_Woman_New52_UMF.png" width="260"><br><sub>Wonder_Woman_New52_UMF</sub></td></tr>
</table>
<!-- catalog:end -->
