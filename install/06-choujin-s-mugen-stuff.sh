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
fetch "umf/Choujin_Android16_UMF.zip" "umf/Choujin_Android16_UMF.zip" "87e6ca29d5e79dccfbb4e3f3dba777e805dfeb239f5a2cfdbfbd45ad956333ca" 1837252
fetch "umf/Choujin_Biohazard_UMF.zip" "umf/Choujin_Biohazard_UMF.zip" "7ad52107531765a709e762a428040963332ae28d2b682de6279b2de3a0864124" 1323172
fetch "umf/Choujin_Bristol_UMF.zip" "umf/Choujin_Bristol_UMF.zip" "f0f17ed1f5518a19e448a1a36e4c7ea7f9a382d670ebe7735631cfbc54bd78e5" 2861335
fetch "umf/Choujin_Daimaoh_UMF.zip" "umf/Choujin_Daimaoh_UMF.zip" "95bf569a60b1db41624a7985595959914ba1c0a1c4979dd927f624b045b77f98" 2180460
fetch "umf/Choujin_DrGero_UMF.zip" "umf/Choujin_DrGero_UMF.zip" "b43ac879e1eee1b636c679d191d6b6328c530b754942eba11fba85cef6d10bd9" 1822612
fetch "umf/Choujin_MrSatan_UMF.zip" "umf/Choujin_MrSatan_UMF.zip" "ca4b851b52dfba8b021fb60acc125a81a4bd9f46ba4a3d823c6b537b9d526f7f" 1862318
echo "pronto: 18 zips verificados em $out"
