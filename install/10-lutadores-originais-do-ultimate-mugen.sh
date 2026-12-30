#!/bin/sh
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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "82202e3d12fdb41852250c21af91152202f81f7c1d215f6265d19499292f9a02" 8298566
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "81c6b39564df331d8a6572180f01b491cb3cee132546e3d021c1da311937747c" 646420
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "51e8ab3bf9e6402a50f97680783db7b10b2148f22f714c83c2265a9db22fe77f" 12311662
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "1d809c6e62de62dab2ab4d8a77910f156be2bd2bf625a954c34c9b36b551b56e" 6173958
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "0d8fe25b3d6ffa527f3243540709971e9de8d4d03acdd2511c71c3939d23c990" 930638
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "f47252d64c664d2434444499a475db5c28b6cae8857ae951efaa156741fdec97" 9809164
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "dd32776fc5e67580633ee929ff04064d99f277cbdc2c320e82e2eb3d9bb60aef" 10282743
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "9b2bbe803d9232197e02a2f9fa4f793f0095047799a7daf3893c1ad2f369b9e9" 7155958
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "eca9faba5dc000584ddf9b9a742721562aec25e78a4aa07376c1c764bfe07c73" 1013308
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "51080f9b6e43a6d2b677af5e3b3da03ae67f5e1e1e86cc416c07986d85617ff5" 6609756
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "93918b2bf3d9170e7b2ccbaadaa103af9248d399450e0b52ff08a66498675ae9" 9957905
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "4b3cefa2b988095a76089bdb3e24a2cdce207c474ba21cf785104e722ddb22a3" 8812636
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "c10232847f84f6537a2fb3e0fee23351af3fbff954a1103e1c6dd4712f9a855e" 6166031
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "1cec8d9efaaba45d065da91b4d9158577180999d7142afa0fc9751124c56d7d5" 7412043
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "3ba291ee9506cecb580bde24183d7ce3dbb9d67532b9e37355621d483a1fce69" 7699837
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "51dc0320485e60dd02cf17efdd1cb93ffe6628bdbaab2a0212d1dba6e76b0a78" 11194971
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "f835c081260a84b9eaf5a483a00f48a1f3443ca7e32cc058944d3e2e3ee9cf89" 11193061
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "4059230357292707727e97fb0e17d0d75bfe0b16b349f20376781c3bfe1fa785" 11849590
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "0d33a2d812d900b18e71652648b0ae70583f5086ab125fefd9e24048c3ec06ec" 9935518
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "4cfff0d89bc8e6b722567284d39789fb88f8eea8380ccec733f8cfa8ef063d06" 642914
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "9275b2d232a096751cc11c40ab56d50ebcafb82c377dcbafa24118a408cd89cb" 6778031
echo "pronto: 26 zips verificados em $out"
