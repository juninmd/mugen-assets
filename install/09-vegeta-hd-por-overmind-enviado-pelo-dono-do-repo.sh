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
fetch "umf/Vegeta_HD3_UMF.zip" "umf/Vegeta_HD3_UMF.zip" "2590c2f9bf5b82c957bb1ab2855e789fdbccce5a1b93782b500718c5d9c42db3" 1327269
fetch "umf/Vegeta_HD_UMF.zip" "umf/Vegeta_HD_UMF.zip" "923ce3eb6fe21af2242b93a015cff1158b103ab2092b0bce70df8e35eb2387a8" 815940
fetch "umf/Vegeta_SSJ4_UMF.zip" "umf/Vegeta_SSJ4_UMF.zip" "aa07adf13d39aca9e355217123823c2acf8b3393c81c8d7a8ef45a7226a13bd7" 1347326
echo "pronto: 3 zips verificados em $out"
