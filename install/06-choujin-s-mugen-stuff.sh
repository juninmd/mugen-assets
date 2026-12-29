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
fetch "stages/Choujin_Armageddon.zip" "stages/Choujin_Armageddon.zip" "5150d4229baea12cbbaa643f7e8cce9ed953f0a6c445de1d2066b4d104641c43" 44415
fetch "stages/Choujin_Bamboo.zip" "stages/Choujin_Bamboo.zip" "1f4e131d0d592bc30752b4f77e15dccdd36e03c87cec2f911bc0e85409818f7d" 132159
fetch "stages/Choujin_Dino_Desert.zip" "stages/Choujin_Dino_Desert.zip" "93008c5a965889294b8c0b00ce1749bc9fb789563e6d1e951a629fa7d429ea3e" 93214
fetch "stages/Choujin_Frieza_Spaceship.zip" "stages/Choujin_Frieza_Spaceship.zip" "490a462292099cc3725664870797fd3e1369067727b421f9b00f1e611edcacd4" 71520
fetch "stages/Choujin_Hope.zip" "stages/Choujin_Hope.zip" "2fc7789a4acb235c7fc4c18649d6f62b112191758c1259834cb9256637387deb" 88491
fetch "stages/Choujin_Inside_Spaceship.zip" "stages/Choujin_Inside_Spaceship.zip" "ad9d82785db14ab4a3a55fcc38e447331ec4e0c5b76593d0a400e69c89b477a4" 101474
fetch "stages/Choujin_Jurassic_Jungle.zip" "stages/Choujin_Jurassic_Jungle.zip" "6f7d86080b804f761ed1425f46c4efc0f1f96817525c04fa86ffbcce6f6420d2" 117978
fetch "stages/Choujin_Northern_Capital.zip" "stages/Choujin_Northern_Capital.zip" "7946989f32195108d9bea490d4e19196894bbeee87cadf36f43b95640a22b0ef" 71291
fetch "stages/Choujin_Room_of_Spirit_and_Time.zip" "stages/Choujin_Room_of_Spirit_and_Time.zip" "363856a08aaeb6b851ea168519bd0e648c85b608c04757ff33a3c349f27751fc" 21625
fetch "stages/Choujin_Shinden.zip" "stages/Choujin_Shinden.zip" "870061954dc42b3654d340465adafed9cbc3500c11a50e81e79bef8a30a6be20" 47846
fetch "stages/Choujin_Suikoenbu_Shijin.zip" "stages/Choujin_Suikoenbu_Shijin.zip" "3f50d87c1a0a75b41e6020148b8b36ceadbbaa3112cc7a9340682e4481df4e1c" 158712
fetch "stages/Choujin_Tsuki.zip" "stages/Choujin_Tsuki.zip" "4060334d96e00147f28b80a9753b97bb87103eb85efcc263a5dbcda08a45a198" 79501
fetch "umf/Choujin_Android16_UMF.zip" "umf/Choujin_Android16_UMF.zip" "35fb19945f2bc6a9a18896833b401bae6ac7a9c70e5b63f5fdb684c21487f1b5" 1837105
fetch "umf/Choujin_Biohazard_UMF.zip" "umf/Choujin_Biohazard_UMF.zip" "cbd536677f6d64c50655fc4fab7f1ef39a66e4619994f7b70cf950332f4c5214" 1323014
fetch "umf/Choujin_Bristol_UMF.zip" "umf/Choujin_Bristol_UMF.zip" "00b847c0feb9d1c18f39caaae3a60f2363a990e8a7dfc54f76c351fcedd64ced" 2861266
fetch "umf/Choujin_Daimaoh_UMF.zip" "umf/Choujin_Daimaoh_UMF.zip" "0dc9260ef1f42ab3e71ccdab1c5cbbeae89a24fc2edd3ce37866bbd90152da03" 2180268
fetch "umf/Choujin_DrGero_UMF.zip" "umf/Choujin_DrGero_UMF.zip" "bda6773c67592f5d5b70ff42ec9e6c3b5b6ee43bba522c535f176866ca90ef5c" 1822499
fetch "umf/Choujin_MrSatan_UMF.zip" "umf/Choujin_MrSatan_UMF.zip" "665e874574dfe313f351baf7ad99e8dfbf37a0a4af123811c58bd30a2019f6ee" 1862153
echo "pronto: 18 zips verificados em $out"
