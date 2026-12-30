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
fetch "umf/Vegeta_HD3_UMF.zip" "umf/Vegeta_HD3_UMF.zip" "f5c800e13ef4dbeffb5243b6bce287a78d17a32da6a9ee9f1a559a2118224854" 1342157
fetch "umf/Vegeta_HD_UMF.zip" "umf/Vegeta_HD_UMF.zip" "fed6757c1e397497fc958ea0b5c2122b0f65b254302928478772dc08934d6f2a" 859197
fetch "umf/Vegeta_SSJ4_UMF.zip" "umf/Vegeta_SSJ4_UMF.zip" "5c74319829fdf0a6002a77d26d3e1d951a8ba595f686331bb4a8b3c84c2ca81b" 1347297
echo "pronto: 3 zips verificados em $out"
