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
fetch "stages/Abandoned_Bus_Station.zip" "stages/Abandoned_Bus_Station.zip" "2c10b2c704d4cca3933ec072673899826a80223480dd6a02ea864fcbe79f11b1" 596885
fetch "stages/Amys_Room.zip" "stages/Amys_Room.zip" "bbbe76805cfea0b96767f3a99b0a070f639ab3fa5ed565adacfa08d062ac72c3" 4948513
fetch "stages/Android_Market.zip" "stages/Android_Market.zip" "a935b8283e21796db70e3050d991716181e91609dcf7771dec1440139b58ecfc" 531721
fetch "stages/Barney_Music_Town.zip" "stages/Barney_Music_Town.zip" "d73a9ce2c2ae48feb70e15ea69f05ea357edc9094f5073d40136b3edc4600cea" 1668142
fetch "stages/Christ_the_Redeemer.zip" "stages/Christ_the_Redeemer.zip" "41baecd4e5f751bbc2d469b92284a6aa3cf2ce9f9732a01366216e399cdab1c9" 299551
fetch "stages/Liu_Kang_Tomb_MKD.zip" "stages/Liu_Kang_Tomb_MKD.zip" "a320235f95f01727baeae7653cb20e86e55c35e2c72af9ad6fcf2becd4682c09" 1434318
echo "pronto: 6 zips verificados em $out"
