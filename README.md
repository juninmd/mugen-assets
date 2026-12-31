# mugen-assets

Personagens, stages e lutadores UMF empacotados em `.zip` para o [ultimate-mugen](https://github.com/juninmd/ultimate-mugen). Conteúdo apenas: ferramentas Python geram prévias, catálogo e a galeria estática. O [Atlas de packs](https://juninmd.github.io/mugen-assets/packs.html) reúne origem, prévias e créditos de cada pacote. O [**Guia dos estágios**](https://juninmd.github.io/mugen-assets/stages.html) mostra a trilha declarada, o formato e o estado de cada stage.

**[Abrir a galeria](https://juninmd.github.io/mugen-assets/)**: busca, filtros por tipo e por pack, créditos, download de cada zip e, nos lutadores UMF, a ficha com atributos, formas e lista de golpes. Quer procurar um golpe entre todos os lutadores? Use o [**Índice de golpes**](https://juninmd.github.io/mugen-assets/moves.html): busca global por comando numpad ou original, filtro por tipo e link direto para a ficha do lutador. Para comparar atributos antes de baixar, use o [**Ranking do roster**](https://juninmd.github.io/mugen-assets/roster.html): ordene os 121 lutadores UMF, filtre por série/elemento e compare dois lado a lado. Já o [**Falas dos lutadores**](https://juninmd.github.io/mugen-assets/lines.html) reúne falas de abertura, provocação, vitória e derrota e os motivos dos 93 lutadores UMF hospedados em português, inglês e espanhol, com busca em qualquer idioma. Antes de montar o roster, explore o [**Mapa de vínculos**](https://juninmd.github.io/mugen-assets/bonds.html): 159 vínculos entre os 95 lutadores UMF com história, rede em SVG e diálogos trilíngues (23 vínculos de 9 personagens não hospedados omitidos). Antes de baixar, abra também o [**Raio-X dos zips**](https://juninmd.github.io/mugen-assets/inventory.html): conteúdo, compressão e requisitos 3D/áudio de cada zip. Quem criou o quê? O [**Créditos e autores**](https://juninmd.github.io/mugen-assets/credits.html) reúne 47 criadores, 157 zips e 987,1 MB, além dos 10 personagens não hospedados e o link oficial de cada autor. Para entender o que significa cada número e comando, use o [**Manual de mecânicas**](https://juninmd.github.io/mugen-assets/manual.html): notação numpad, tipos de golpe, passivas, arquétipos, força por universo e glossário PT/EN/ES. Cada forma de transformação exige o zip do lutador seguinte instalado; veja a [**Árvore de transformações**](https://juninmd.github.io/mugen-assets/evolution.html) com cadeias, custos e zips necessários.

[![Galeria filtrada pelos lutadores do Ultimate MUGEN](docs/screenshots/gallery.png)](https://juninmd.github.io/mugen-assets/)

## Baixar

### Baixar um pack ou uma seleção

Cada pack em `tools/packs.json` tem um script POSIX em `install/` que baixa só os zips do pack, confere SHA-256 e tamanho pelo `catalog.json` e pula o que já está instalado. Para instalar o pack Dragon Ball x Naruto na pasta atual (ou passe a pasta do M.U.G.E.N como argumento):

```bash
curl -fsSL https://juninmd.github.io/mugen-assets/install/01-dragon-ball-x-naruto-storm-budokai-mugen.sh | sh
```

Na [galeria](https://juninmd.github.io/mugen-assets/), filtre por um pack para ver o botão **Baixar script do pack** ou marque lutadores, stages e personagens com o `+` em cada cartão: a barra de seleção mostra o total em zips e MB e gera um `.sh` só com a sua seleção (`?sel=...` também fica no endereço para compartilhar). Os scripts são gerados por `python tools/install_plan.py`; para baixar tudo, use `install/all.sh`.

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

- `chars/<Nome>.zip` — `<Nome>/<Nome>.def` e os arquivos do personagem. Hoje vazia: todos os hospedados já têm versão nativa em `umf/`.
- `stages/<Nome>.zip` — caminhos relativos à raiz do MUGEN: `stages/*.def`, `stages/*.sff` e `sound/*` (música, quando existe).
- `umf/<Nome>.zip` — lutador `umf/2` do ultimate-mugen: `<id>.json` e `sprites/` (`01_idle.png` ou `meta.json` + imagens). A pasta `umf/<Nome>/` é opcional; quando existe, o zip é gerado a partir dela por `python tools/pack_umf.py <Nome>` e o CI confere que os dois batem.
- Os lutadores originais do Ultimate MUGEN (pack "Lutadores originais do Ultimate MUGEN" em `tools/packs.json`) moram aqui em `umf/`. O build do jogo baixa esses zips no commit fixado em `fighters.lock.json` do ultimate-mugen; quem quer só personagens M.U.G.E.N compila sem eles.
- `umf/<Nome>_UMF.zip` com ficha em `tools/native/specs/` é a versão nativa de um personagem de M.U.G.E.N: golpes originais iguais aos do autor, tamanho acertado entre os lutadores, perfil em três idiomas e cinco habilidades novas tiradas da história dele, feitas com os próprios quadros do personagem. Os créditos e textos do autor vão dentro do pacote. O zip original sai de `chars/` quando a versão nativa entra; ele continua no histórico do git, de onde `tools/native/original.py` o lê para refazer o pacote.
- `previews/<chars|stages|umf>/<Nome>.png` — uma prévia por zip, mesmo nome.
- `tools/` — gerador de prévias, empacotador UMF, leitor de `.sff`/`.def`, verificador, gerador do catálogo e testes.
- `tools/packs.json` — pack de origem de cada zip (nomes exatos ou padrões `fnmatch`), com créditos.
- `catalog.json` — gerado: autor, pack, tamanho, sha256, música e paridade UMF de cada zip.
- `cards.json` — gerado dos `umf/*.zip`: atributos, passiva, formas e lista de golpes de cada lutador UMF para a ficha da galeria.
- `tools/move_index.py` — gera `move-index.json` a partir de `cards.json` e `catalog.json`.
- `move-index.json` — gerado: todos os golpes dos lutadores UMF com comando original, comando numpad, tipo, dano, custo e lutador.
- `site/moves.html` — índice global de golpes publicado no GitHub Pages por `.github/workflows/pages.yml`.
- `tools/roster_ranking.py` — gera e confere `roster-ranking.json` a partir de `cards.json` e `catalog.json`.
- `roster-ranking.json` — gerado: atributos, formas, golpes e totais por lutador UMF para ranking e comparação.
- `site/roster.html` — ranking do roster com busca, filtros, ordenação e comparação de dois lutadores lado a lado.
- `tools/bond_map.py`, `bond-map.json` e `site/bonds.html` — gerador/verificador, dados e página do mapa de vínculos (rivalidades, alianças e diálogos entre os lutadores UMF com história).
- `pack-atlas.json` — gerado de `catalog.json` + `tools/packs.json`: por pack, zips, MB por tipo, música, autores e prévias do mosaico.
- `tools/stage_guide.py` — gera e confere (`--check`) `stage-guide.json` a partir de `catalog.json`, `tools/packs.json` e `stages/*.zip`.
- `stage-guide.json` — gerado: por stage, trilha declarada, estado (`ok`/`silent`/`missing`), formato e bytes da música.
- `zip-inventory.json` — gerado de `catalog.json` + cada zip: arquivos, extensões, categorias, tamanho descompactado, compressão, maiores arquivos, trecho do README/DEF e flags 3D/voz/leve/pesado. Nunca editar `zip-inventory.json` à mão.
- `tools/zip_inventory.py` — gera `zip-inventory.json` e o `--check` usado no CI a partir de `catalog.json` e dos zips.
- `site/index.html` — galeria estática publicada no GitHub Pages por `.github/workflows/pages.yml`.
- `site/packs.html` — atlas estático de packs com busca por pack/autor, mosaico de prévias, créditos e link de origem.
- `site/stages.html` — guia estático de trilhas dos estágios.
- `site/inventory.html` — Raio-X dos zips: busca, filtros por 3D/voz/áudio/leve/pesado, ordenação e detalhes do conteúdo de cada zip.
- `tools/credits.py` — gera `credits.json` e o `--check` usado no CI a partir de `catalog.json`, `tools/packs.json`, `PERSONAGENS-NAO-HOSPEDADOS.md` e `tools/native/withheld.py`.
- `credits.json` — gerado: criadores, packs, totais e os 10 personagens não hospedados com o pedido de cada autor. Nunca editar à mão.
- `site/credits.html` — diretório de créditos e autores: busca, ordenação por zips/MB, blocos de crédito copiáveis e a lista dos personagens não hospedados.
- `tools/manual.py` — gera e confere `manual.json` a partir de `cards.json`, `catalog.json`, `move-index.json`, `roster-ranking.json`, `tools/native/lexicon.toml`, `tools/levels.toml`, `tools/balance_rules.py` e `tools/native/specs/*.toml`.
- `manual.json` — gerado: notação numpad, tipos de golpe, elementos, passivas, arquétipos, força por universo e glossário PT/EN/ES. Nunca editar `manual.json` à mão.
- `site/manual.html` — manual de mecânicas e glossário trilíngue com busca, abas e estado na URL.

## Requisitos

- Python 3.12+
- Dependências de prévia: `pip install -r tools/requirements.txt` (Pillow e NumPy fixados). `check_previews.py`, `catalog.py` e `cards.py` usam só a biblioteca padrão.

## Comandos

```bash
pip install -r tools/requirements.txt
python tools/preview.py chars/NovoChar.zip stages/NovoStage.zip   # gera prévias
python tools/pack_umf.py <Nome>                                   # reconstrói umf/<Nome>.zip a partir da pasta
MUGEN2UMF=<caminho> python tools/native/build.py <Nome>            # refaz umf/<Nome>_UMF.zip a partir do original e da ficha
python tools/check_previews.py                                    # confere zips, prévias, layout e .def
python tools/catalog.py                                           # regenera catalog.json e as galerias abaixo
python tools/catalog.py --check                                   # CI: falha se algo estiver desatualizado
python tools/cards.py                                            # regenera cards.json (fichas dos lutadores UMF)
python tools/cards.py --check                                    # CI: falha se cards.json estiver desatualizado
python tools/move_index.py [--check]                             # regenera/confere move-index.json (índice global de golpes)
python tools/roster_ranking.py [--check]                         # regenera/confere roster-ranking.json (ranking do roster UMF)
python tools/bond_map.py [--check]                              # regenera/confere bond-map.json (mapa de vínculos dos lutadores UMF)
python tools/manual.py [--check]                                # regenera/confere manual.json (manual de mecânicas e glossário)
python tools/pack_atlas.py                                       # regenera pack-atlas.json (atlas de packs)
python tools/pack_atlas.py --check                               # CI: falha se pack-atlas.json estiver desatualizado
python tools/stage_guide.py                                      # regenera stage-guide.json (guia de trilhas dos estágios)
python tools/stage_guide.py --check                              # CI: falha se stage-guide.json estiver desatualizado
python tools/zip_inventory.py                                    # regenera zip-inventory.json (raio-x dos zips)
python tools/zip_inventory.py --check                            # CI: falha se zip-inventory.json estiver desatualizado
python tools/credits.py [--check]                                # regenera/confere credits.json (créditos, autores e não hospedados)
python -m unittest discover -s tools -p "test_*.py"               # testes das ferramentas
```

Para ver a galeria no computador, monte a pasta como o `pages.yml` faz e abra http://localhost:8000:

```bash
mkdir -p _site && cp site/index.html site/packs.html site/stages.html site/moves.html site/roster.html site/lines.html site/bonds.html site/inventory.html site/manual.html site/scale-ruler.html site/meter-combo-lab.html catalog.json cards.json move-index.json roster-ranking.json voice-lines.json bond-map.json manual.json tools/packs.json pack-atlas.json stage-guide.json zip-inventory.json scale-ruler.json meter-combo-lab.json _site/ && cp -r previews _site/
python -m http.server 8000 -d _site
```

O gerador de prévias lê `.sff` (v1 e v2): personagem mostra retrato `(9000,1)` e pose parada `(0,0)`; stage monta as camadas do `[BGdef]`.

## Lutadores nativos

Cada lutador convertido nasce de uma ficha curta em `tools/native/specs/<Nome>.toml`. Para mudar um golpe, o tamanho ou a história, edite a ficha e rode o `build.py`; o zip nunca é editado à mão.

| Campo | O que define |
|---|---|
| `height`, `scale` | altura do desenho e o fator aplicado a ele, com distâncias e efeitos juntos; na luta o jogo iguala todos à altura do Goku SSJ4 Vision, e só gigantes e baixinhos saem dela (`stature` em `tools/levels.toml`) |
| `attack`, `life` | força e vida em relação ao original |
| `boost` | multiplicador de dano que o código do autor deixa sempre ligado, descontado dos golpes novos |
| `palette`, `portrait` | cor inicial e retrato tirado de um desenho do próprio personagem, quando o do pacote é de outro |
| `bio`, `title`, `quotes`, `nation`, `team`, `style` | perfil; as palavras comuns vêm de `lexicon.toml` |
| `element`, `fx`, `color`, `form`, `passive` | elemento, cor dos efeitos, transformação e habilidade passiva |
| `from`, `[paint]` | lutador feito com os desenhos de outro da mesma ficha: `repaint.py` troca a cor do cabelo, dos olhos, das auras e do retrato sem mover nenhum pixel |
| `specials`, `super`, `ultimate` | golpes novos: `do` escolhe o modelo em `moves.py` e `pose` diz qual ação original do personagem é usada; `damage` compensa o autor que já corta o dano de combos longos |

O `build.py` precisa do binário `mugen2umf` do ultimate-mugen (`cargo build --release -p mugen2umf`, caminho em `MUGEN2UMF`), do `ffmpeg` e do `oxipng` (`cargo install oxipng`), que grava os mesmos desenhos em menos bytes. Ele escolhe sozinho um comando livre para cada golpe novo, para nunca tomar o lugar de um golpe do autor.

A história do lutador fica em dois lugares, sempre em inglês, português e espanhol, e `python tools/native/story.py` confere tudo:

| Arquivo | O que guarda |
|---|---|
| `tools/native/stories/<Nome>.toml` | por que ele entrou no torneio, as transformações (cada uma com um golpe só dela), o golpe extra e as falas de abertura, provocação, vitória, transformação e vida baixa |
| `tools/native/bonds/<universo>.toml` | quem conhece quem: rival, inimigo, família, amigo, mestre, companheiro de time ou amor, com o diálogo dos dois lados |

### Níveis de força

`tools/levels.toml` diz a força de cada lutador convertido, universo por universo: 100 é um campeão humano, os ninjas de Naruto ficam entre 104 e 122, os guerreiros de Dragon Ball começam em 129 e o Instinto Superior chega a 182. `python tools/balance.py --write` leva a tabela para dentro dos pacotes: força dos golpes, dano dos supers, vida e os números que o jogo mostra na escolha e na tela de versus. `gain` é outra coisa: corrige a escala do autor original, que pode ter escrito um soco fraco de 15 ou de 60.

### Transformações entre lutadores

`tools/native/ladders/<nome>.toml` põe os lutadores de um mesmo personagem em ordem, e cada um se transforma em todos os que vêm depois. Goku começa na forma base e chega ao Instinto Superior passando por Super Saiyajin 1, 2, 3 e 4, God e Blue. A forma ligada é o lutador de verdade: golpes, desenhos, scripts, sons e retrato são os dele, e na roda (`T`) cada opção mostra esse lutador.

| Campo do degrau | O que define |
|---|---|
| `fighter` | nome da ficha do lutador |
| `cost` | ki para subir só esse degrau; a roda soma os degraus pulados |
| `attack`, `defense` | multiplicam a força do lutador em que ele se transforma e não acumulam com a forma anterior; `attack` fica em 1.0, porque a força de cada um já está em `tools/levels.toml` |
| `element`, `emblem`, `color`, `accent` | aura e cor da transformação |
| `line` | fala em inglês, português e espanhol |

`[cost.<Nome>]` muda o preço para quem tem formas próprias no caminho. A roda mostra no máximo oito opções, contando a forma atual. Quem não instalou um dos lutadores apenas não vê aquela opção. As ligações precisam do Ultimate MUGEN com suporte a `characterForm`.

A Black Widow tem golpes escritos à mão em `tools/black_widow_extra.json`; `python tools/native/hand.py` soma a esses golpes a história dela, com as mesmas formas, combo, falas e relações dos outros.

Depois de mudar qualquer fala, `python tools/native/words.py --packs` atualiza todos os pacotes de uma vez. Os dois Goku SSJ4 têm golpes feitos fora daqui. `python tools/native/words.py` lê `tools/native/words/<Nome>.toml` e põe no pacote o perfil, as falas, as relações e o nome das transformações, sem mexer em nenhum golpe. Ele também atualiza as relações dentro do pacote de quem os conhece.

### Refeitos do zero

Superman, Mulher-Maravilha, Lobo, Caçador de Marte e Thor têm receita própria, e não conversão: `tools/native/remake.py` monta cada um a partir de `tools/native/remakes/<Nome>.toml` e usa só os desenhos do personagem original. Movimento, tempos, caixas de acerto, comandos, golpes, efeitos, sons, história e falas são nossos.

Os autores desses desenhos pedem autorização antes de alguém hospedar as sprites, então nem o original nem o pacote pronto ficam aqui: veja [PERSONAGENS-NAO-HOSPEDADOS.md](PERSONAGENS-NAO-HOSPEDADOS.md). Quem baixar o original pode montar o lutador no próprio computador: coloque o zip em `chars/`, sem dar commit, e rode:

```bash
python tools/native/remake.py --out /tmp/refeitos superman
```

Na ficha, `stand`, `crouch` e `air` dizem qual desenho cada botão usa (`"240@3"` é o terceiro quadro da ação 240, o que acerta), `strings` são as sequências do mesmo botão, `throw` é o agarrão e `scenes` são entrada, vitória, provocação e derrota.

## Adicionar conteúdo

Leia antes o texto que vem com o personagem ou cenário. Se o autor pede autorização para hospedar, ele não entra aqui: vai para [PERSONAGENS-NAO-HOSPEDADOS.md](PERSONAGENS-NAO-HOSPEDADOS.md) e para `tools/native/withheld.py`, e aparece na página [Créditos e autores](https://juninmd.github.io/mugen-assets/credits.html) com o link oficial do autor. Conteúdo de Pokémon e Nintendo também não entra.

Todo zip em `chars/`, `stages/` ou `umf/` precisa de uma print em `previews/<chars|stages|umf>/<mesmo nome>.png` e de uma entrada em `tools/packs.json` com o pack de origem (nome exato ou padrão como `Buckus_*`). O CI bloqueia o PR se:

- faltar print, o zip estiver corrompido, não seguir o layout acima, tiver caminhos absolutos/`..` ou passar de 50 MB (`tools/check_previews.py`);
- o `.def` citar um arquivo que não está no zip (`[Files]` do personagem, `spr` do stage). Arquivos do motor, como `common1.cns`, são aceitos. Música de stage ausente só gera aviso;
- o README ou o `catalog.json` não baterem com os zips (`tools/catalog.py --check`);
- os testes falharem (`python -m unittest discover -s tools -p "test_*.py"`).

## CI e publicação

- `.github/workflows/previews.yml` roda em PRs e pushes na `main`: `check_previews.py`, `catalog.py --check`, `stage_guide.py --check` e a suíte de testes.
- `.github/workflows/validate.yml` chama o `reusable-validate.yml` do `juninmd/base-actions` em PRs, rodando validação e auditoria do repositório.
- `.github/workflows/security.yml`, `sast.yml` e `comments-scan.yml` chamam os guardrails de segurança do `juninmd/base-actions` (histórico git, filesystem e comentários/issues).
- `.github/workflows/pages.yml` monta e publica a galeria e o guia dos estágios em https://juninmd.github.io/mugen-assets/ a partir de `site/`, `catalog.json`, `tools/packs.json`, `stage-guide.json` e `previews/`.

<!-- catalog:start -->
<!-- Gerado por tools/catalog.py a partir dos zips e de tools/packs.json. Não edite à mão. -->
## Origem

Pack de origem de cada zip (mapa em `tools/packs.json`):

| Pack | Conteúdo usado |
|---|---|
| [Dragon Ball x Naruto Storm Budokai Mugen](https://archive.org/details/dragon-ball-x-naruto-storm-budokai-mugen) | 8 stages (8 com música), 33 lutadores UMF |
| [DC Comics Mugenation Project](https://archive.org/details/dc-comics-mugenation-project-for-android-pc-unotag.-7z) | 5 stages (5 com música), 16 lutadores UMF |
| [Marvel Mugenation Project 2021](https://archive.org/details/marvel-mugenation-project-2021-for-android-pc.-7z) | 5 stages (4 com música), 18 lutadores UMF |
| [Ferchogt X's Mugen Characters](https://archive.org/details/ferchogt-x-mugen-characters) | 2 lutadores UMF |
| [Buckus's Mugen Characters](https://archive.org/details/Buckus-mugen-characters) | 16 lutadores UMF |
| [Choujin's Mugen Stuff](https://archive.org/details/choujin-mugen-stuff) | 12 stages (0 com música), 6 lutadores UMF |
| Stages avulsos no archive.org | 6 stages (3 com música) |
| Goku SSJ4 por _Vision (enviado pelo dono do repositório) |  |
| Vegeta HD por OverMind (enviado pelo dono do repositório) | 3 lutadores UMF |
| [Lutadores originais do Ultimate MUGEN](https://github.com/juninmd/ultimate-mugen) | 26 lutadores UMF |
| [Conversões umf/2 com mugen2umf (ultimate-mugen)](https://github.com/juninmd/ultimate-mugen) | 3 lutadores UMF |

Personagens e stages pertencem aos seus autores originais (veja o readme dentro de cada zip). Franquias são marcas de seus donos; uso pessoal, não comercial.

Galeria com busca e filtros: https://juninmd.github.io/mugen-assets/ · catálogo legível por máquina: [`catalog.json`](catalog.json)

## Stages (36)

<table>
<tr><td align="center"><img src="previews/stages/Abandoned_Bus_Station.png" width="260"><br><sub>Abandoned_Bus_Station</sub></td><td align="center"><img src="previews/stages/Academia_Ninja.png" width="260"><br><sub>Academia_Ninja</sub></td><td align="center"><img src="previews/stages/Amys_Room.png" width="260"><br><sub>Amys_Room</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Android_Market.png" width="260"><br><sub>Android_Market</sub></td><td align="center"><img src="previews/stages/AvengersDay_1.1Zoom.png" width="260"><br><sub>AvengersDay_1.1Zoom</sub></td><td align="center"><img src="previews/stages/Barney_Music_Town.png" width="260"><br><sub>Barney_Music_Town</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Campo3.png" width="260"><br><sub>Campo3</sub></td><td align="center"><img src="previews/stages/Choujin_Armageddon.png" width="260"><br><sub>Choujin_Armageddon</sub></td><td align="center"><img src="previews/stages/Choujin_Bamboo.png" width="260"><br><sub>Choujin_Bamboo</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Dino_Desert.png" width="260"><br><sub>Choujin_Dino_Desert</sub></td><td align="center"><img src="previews/stages/Choujin_Frieza_Spaceship.png" width="260"><br><sub>Choujin_Frieza_Spaceship</sub></td><td align="center"><img src="previews/stages/Choujin_Hope.png" width="260"><br><sub>Choujin_Hope</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Inside_Spaceship.png" width="260"><br><sub>Choujin_Inside_Spaceship</sub></td><td align="center"><img src="previews/stages/Choujin_Jurassic_Jungle.png" width="260"><br><sub>Choujin_Jurassic_Jungle</sub></td><td align="center"><img src="previews/stages/Choujin_Northern_Capital.png" width="260"><br><sub>Choujin_Northern_Capital</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Room_of_Spirit_and_Time.png" width="260"><br><sub>Choujin_Room_of_Spirit_and_Time</sub></td><td align="center"><img src="previews/stages/Choujin_Shinden.png" width="260"><br><sub>Choujin_Shinden</sub></td><td align="center"><img src="previews/stages/Choujin_Suikoenbu_Shijin.png" width="260"><br><sub>Choujin_Suikoenbu_Shijin</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Choujin_Tsuki.png" width="260"><br><sub>Choujin_Tsuki</sub></td><td align="center"><img src="previews/stages/Christ_the_Redeemer.png" width="260"><br><sub>Christ_the_Redeemer</sub></td><td align="center"><img src="previews/stages/DarkCerebro-X3TOG%28GBA%29_1.1Zoom.png" width="260"><br><sub>DarkCerebro-X3TOG(GBA)_1.1Zoom</sub></td></tr>
<tr><td align="center"><img src="previews/stages/dbcity.png" width="260"><br><sub>dbcity</sub></td><td align="center"><img src="previews/stages/dbnamek.png" width="260"><br><sub>dbnamek</sub></td><td align="center"><img src="previews/stages/dbz_kame_house.png" width="260"><br><sub>dbz_kame_house</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Examendechunnin.png" width="260"><br><sub>Examendechunnin</sub></td><td align="center"><img src="previews/stages/Gotham-City.png" width="260"><br><sub>Gotham-City</sub></td><td align="center"><img src="previews/stages/Grand_Fisher_Stage.png" width="260"><br><sub>Grand_Fisher_Stage</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Hall_of_Justice.png" width="260"><br><sub>Hall_of_Justice</sub></td><td align="center"><img src="previews/stages/HydraAircraftBase_1.1Zoom.png" width="260"><br><sub>HydraAircraftBase_1.1Zoom</sub></td><td align="center"><img src="previews/stages/KryptonDestroyed.png" width="260"><br><sub>KryptonDestroyed</sub></td></tr>
<tr><td align="center"><img src="previews/stages/Liu_Kang_Tomb_MKD.png" width="260"><br><sub>Liu_Kang_Tomb_MKD</sub></td><td align="center"><img src="previews/stages/LTDsLexcorpDemolished.png" width="260"><br><sub>LTDsLexcorpDemolished</sub></td><td align="center"><img src="previews/stages/OscorpLab_1.1Zoom.png" width="260"><br><sub>OscorpLab_1.1Zoom</sub></td></tr>
<tr><td align="center"><img src="previews/stages/tenkaichiHR.png" width="260"><br><sub>tenkaichiHR</sub></td><td align="center"><img src="previews/stages/WayneManorRuins_1.1Zoom.png" width="260"><br><sub>WayneManorRuins_1.1Zoom</sub></td><td align="center"><img src="previews/stages/xmagneto.png" width="260"><br><sub>xmagneto</sub></td></tr>
</table>

## Lutadores UMF (123)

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
<tr><td align="center"><img src="previews/umf/CaptainAmerica_UMF.png" width="260"><br><sub>CaptainAmerica_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td><td align="center"><img src="previews/umf/Carnage_UMF.png" width="260"><br><sub>Carnage_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/Cell_Perfect_Form_UMF.png" width="260"><br><sub>Cell_Perfect_Form_UMF<br>paridade IDENTICAL · 19/19 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Choujin_Android16_UMF.png" width="260"><br><sub>Choujin_Android16_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_Biohazard_UMF.png" width="260"><br><sub>Choujin_Biohazard_UMF<br>paridade IDENTICAL · 4/4 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_Bristol_UMF.png" width="260"><br><sub>Choujin_Bristol_UMF<br>paridade IDENTICAL · 40/40 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Choujin_Daimaoh_UMF.png" width="260"><br><sub>Choujin_Daimaoh_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_DrGero_UMF.png" width="260"><br><sub>Choujin_DrGero_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Choujin_MrSatan_UMF.png" width="260"><br><sub>Choujin_MrSatan_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Cyclops_UMF.png" width="260"><br><sub>Cyclops_UMF<br>paridade IDENTICAL · 38/38 golpes</sub></td><td align="center"><img src="previews/umf/Daichi_UMF.png" width="260"><br><sub>Daichi_UMF</sub></td><td align="center"><img src="previews/umf/Darkseid_UMF.png" width="260"><br><sub>Darkseid_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Deadpool_UMF.png" width="260"><br><sub>Deadpool_UMF<br>paridade IDENTICAL · 51/51 golpes</sub></td><td align="center"><img src="previews/umf/Deidara_UMF.png" width="260"><br><sub>Deidara_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Doctor_Doom_UMF.png" width="260"><br><sub>Doctor_Doom_UMF<br>paridade IDENTICAL · 44/44 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/DoctorStrange_UMF.png" width="260"><br><sub>DoctorStrange_UMF<br>paridade IDENTICAL · 42/42 golpes</sub></td><td align="center"><img src="previews/umf/doomsday_UMF.png" width="260"><br><sub>doomsday_UMF<br>paridade IDENTICAL · 29/29 golpes</sub></td><td align="center"><img src="previews/umf/Freezer_4_Form_UMF.png" width="260"><br><sub>Freezer_4_Form_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Future_Trunks_UMF.png" width="260"><br><sub>Future_Trunks_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Garan_UMF.png" width="260"><br><sub>Garan_UMF</sub></td><td align="center"><img src="previews/umf/Ghost_Rider_UMF.png" width="260"><br><sub>Ghost_Rider_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Gohan_Beast_UMF.png" width="260"><br><sub>Gohan_Beast_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Gohan_Teen_SS2_UMF.png" width="260"><br><sub>Gohan_Teen_SS2_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Gohan_Ultimate_UMF.png" width="260"><br><sub>Gohan_Ultimate_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Goku_Base_UMF.png" width="260"><br><sub>Goku_Base_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_Blue_UMF.png" width="260"><br><sub>Goku_Blue_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_God_UMF.png" width="260"><br><sub>Goku_God_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Goku_SS2_UMF.png" width="260"><br><sub>Goku_SS2_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SS3_UMF.png" width="260"><br><sub>Goku_SS3_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SS_UMF.png" width="260"><br><sub>Goku_SS_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Goku_SSJ4_UMF.png" width="260"><br><sub>Goku_SSJ4_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td><td align="center"><img src="previews/umf/Goku_SSJ4_Vision_UMF.png" width="260"><br><sub>Goku_SSJ4_Vision_UMF<br>paridade IDENTICAL · 61/61 golpes</sub></td><td align="center"><img src="previews/umf/Goku_UI_UMF.png" width="260"><br><sub>Goku_UI_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/GreenArrow_G_UMF.png" width="260"><br><sub>GreenArrow_G_UMF<br>paridade IDENTICAL · 16/16 golpes</sub></td><td align="center"><img src="previews/umf/Haruki_UMF.png" width="260"><br><sub>Haruki_UMF</sub></td><td align="center"><img src="previews/umf/Hashirama_UMF.png" width="260"><br><sub>Hashirama_UMF<br>paridade IDENTICAL · 13/13 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Hawkeye_UMF.png" width="260"><br><sub>Hawkeye_UMF<br>paridade IDENTICAL · 41/41 golpes</sub></td><td align="center"><img src="previews/umf/Hiruzen_UMF.png" width="260"><br><sub>Hiruzen_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Ichigo3D_UMF.png" width="260"><br><sub>Ichigo3D_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/IncredibleHulk_UMF.png" width="260"><br><sub>IncredibleHulk_UMF<br>paridade IDENTICAL · 46/46 golpes</sub></td><td align="center"><img src="previews/umf/Ironman_UMF.png" width="260"><br><sub>Ironman_UMF<br>paridade IDENTICAL · 34/34 golpes</sub></td><td align="center"><img src="previews/umf/Itachi_UMF.png" width="260"><br><sub>Itachi_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Jin_UMF.png" width="260"><br><sub>Jin_UMF</sub></td><td align="center"><img src="previews/umf/Jiraiya_UMF.png" width="260"><br><sub>Jiraiya_UMF<br>paridade IDENTICAL · 14/14 golpes</sub></td><td align="center"><img src="previews/umf/JohnStewartwil_UMF.png" width="260"><br><sub>JohnStewartwil_UMF<br>paridade IDENTICAL · 46/46 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Kaito_UMF.png" width="260"><br><sub>Kaito_UMF</sub></td><td align="center"><img src="previews/umf/Kaname_UMF.png" width="260"><br><sub>Kaname_UMF</sub></td><td align="center"><img src="previews/umf/Kid_Buu_UMF.png" width="260"><br><sub>Kid_Buu_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Krilin_UMF.png" width="260"><br><sub>Krilin_UMF<br>paridade IDENTICAL · 18/18 golpes</sub></td><td align="center"><img src="previews/umf/Lian_UMF.png" width="260"><br><sub>Lian_UMF</sub></td><td align="center"><img src="previews/umf/Madara_Revived_UMF.png" width="260"><br><sub>Madara_Revived_UMF<br>paridade IDENTICAL · 20/20 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Magneto_UMF.png" width="260"><br><sub>Magneto_UMF<br>paridade IDENTICAL · 34/34 golpes</sub></td><td align="center"><img src="previews/umf/Marlow_UMF.png" width="260"><br><sub>Marlow_UMF</sub></td><td align="center"><img src="previews/umf/Minato_UMF.png" width="260"><br><sub>Minato_UMF<br>paridade IDENTICAL · 15/15 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/MvC2_Cyborg_UMF.png" width="260"><br><sub>MvC2_Cyborg_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/MvC2_Iori_UMF.png" width="260"><br><sub>MvC2_Iori_UMF<br>paridade IDENTICAL · 5/5 golpes</sub></td><td align="center"><img src="previews/umf/MvC2_Sonson_UMF.png" width="260"><br><sub>MvC2_Sonson_UMF<br>paridade IDENTICAL · 7/7 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/MvC_DeathstrokeEO_UMF.png" width="260"><br><sub>MvC_DeathstrokeEO_UMF<br>paridade IDENTICAL · 28/28 golpes</sub></td><td align="center"><img src="previews/umf/MvC_Harley_Quinn_UMF.png" width="260"><br><sub>MvC_Harley_Quinn_UMF<br>paridade IDENTICAL · 30/30 golpes</sub></td><td align="center"><img src="previews/umf/Naruto_Sennin_UMF.png" width="260"><br><sub>Naruto_Sennin_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Naruto_Start_UMF.png" width="260"><br><sub>Naruto_Start_UMF<br>paridade IDENTICAL · 13/13 golpes</sub></td><td align="center"><img src="previews/umf/Nightwing_MvC_UMF.png" width="260"><br><sub>Nightwing_MvC_UMF<br>paridade IDENTICAL · 37/37 golpes</sub></td><td align="center"><img src="previews/umf/NPC_Brute_UMF.png" width="260"><br><sub>NPC_Brute_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/NPC_Colossus_UMF.png" width="260"><br><sub>NPC_Colossus_UMF</sub></td><td align="center"><img src="previews/umf/NPC_Phantom_UMF.png" width="260"><br><sub>NPC_Phantom_UMF</sub></td><td align="center"><img src="previews/umf/NPC_Razor_UMF.png" width="260"><br><sub>NPC_Razor_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/NPC_Spitfire_UMF.png" width="260"><br><sub>NPC_Spitfire_UMF</sub></td><td align="center"><img src="previews/umf/Obito_UMF.png" width="260"><br><sub>Obito_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Oboro_UMF.png" width="260"><br><sub>Oboro_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Orochimaru_UMF.png" width="260"><br><sub>Orochimaru_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Pain_UMF.png" width="260"><br><sub>Pain_UMF<br>paridade IDENTICAL · 14/14 golpes</sub></td><td align="center"><img src="previews/umf/Piccolo_UMF.png" width="260"><br><sub>Piccolo_UMF<br>paridade IDENTICAL · 18/18 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Sasuke_Akatsuki_UMF.png" width="260"><br><sub>Sasuke_Akatsuki_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td><td align="center"><img src="previews/umf/Shazam_G_UMF.png" width="260"><br><sub>Shazam_G_UMF<br>paridade IDENTICAL · 25/25 golpes</sub></td><td align="center"><img src="previews/umf/Shion_UMF.png" width="260"><br><sub>Shion_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Silver_surfer_UMF.png" width="260"><br><sub>Silver_surfer_UMF<br>paridade IDENTICAL · 57/57 golpes</sub></td><td align="center"><img src="previews/umf/Spiderman_UMF.png" width="260"><br><sub>Spiderman_UMF<br>paridade IDENTICAL · 55/55 golpes</sub></td><td align="center"><img src="previews/umf/Storm_UMF.png" width="260"><br><sub>Storm_UMF<br>paridade IDENTICAL · 49/49 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Supergirl_UMF.png" width="260"><br><sub>Supergirl_UMF<br>paridade IDENTICAL · 33/33 golpes</sub></td><td align="center"><img src="previews/umf/Suzume_UMF.png" width="260"><br><sub>Suzume_UMF</sub></td><td align="center"><img src="previews/umf/Sylene_UMF.png" width="260"><br><sub>Sylene_UMF</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Thanos_UMF.png" width="260"><br><sub>Thanos_UMF<br>paridade IDENTICAL · 35/35 golpes</sub></td><td align="center"><img src="previews/umf/The_Joker_UMF.png" width="260"><br><sub>The_Joker_UMF<br>paridade IDENTICAL · 32/32 golpes</sub></td><td align="center"><img src="previews/umf/TheFlashnew52_UMF.png" width="260"><br><sub>TheFlashnew52_UMF<br>paridade IDENTICAL · 25/25 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Tobirama_UMF.png" width="260"><br><sub>Tobirama_UMF<br>paridade IDENTICAL · 11/11 golpes</sub></td><td align="center"><img src="previews/umf/Trunks_Future_SS_UMF.png" width="260"><br><sub>Trunks_Future_SS_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Tsunade_UMF.png" width="260"><br><sub>Tsunade_UMF<br>paridade IDENTICAL · 12/12 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Valdric_UMF.png" width="260"><br><sub>Valdric_UMF</sub></td><td align="center"><img src="previews/umf/Vegeta_HD3_UMF.png" width="260"><br><sub>Vegeta_HD3_UMF<br>paridade IDENTICAL · 52/52 golpes</sub></td><td align="center"><img src="previews/umf/Vegeta_HD_UMF.png" width="260"><br><sub>Vegeta_HD_UMF<br>paridade IDENTICAL · 47/47 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Vegeta_Majin_UMF.png" width="260"><br><sub>Vegeta_Majin_UMF<br>paridade IDENTICAL · 17/17 golpes</sub></td><td align="center"><img src="previews/umf/Vegeta_SSJ4_UMF.png" width="260"><br><sub>Vegeta_SSJ4_UMF<br>paridade IDENTICAL · 52/52 golpes</sub></td><td align="center"><img src="previews/umf/Venom_UMF.png" width="260"><br><sub>Venom_UMF<br>paridade IDENTICAL · 39/39 golpes</sub></td></tr>
<tr><td align="center"><img src="previews/umf/Vespera_UMF.png" width="260"><br><sub>Vespera_UMF</sub></td><td align="center"><img src="previews/umf/Volta_UMF.png" width="260"><br><sub>Volta_UMF</sub></td><td align="center"><img src="previews/umf/Wolverine_UMF.png" width="260"><br><sub>Wolverine_UMF<br>paridade IDENTICAL · 32/32 golpes</sub></td></tr>
</table>
<!-- catalog:end -->
