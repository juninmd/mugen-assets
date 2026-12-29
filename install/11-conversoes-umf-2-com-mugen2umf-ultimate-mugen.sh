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
fetch "umf/BlackWidow_UMF.zip" "umf/BlackWidow_UMF.zip" "512084a1c70ac188b28c15728d35e181818903daab438d2852f87ff310b41adb" 3446929
fetch "umf/Goku_SSJ4_UMF.zip" "umf/Goku_SSJ4_UMF.zip" "5903e4af33ff64275ac514eb07f8c61692346a5b9def6e635f29da805295af97" 12424594
fetch "umf/Goku_SSJ4_Vision_UMF.zip" "umf/Goku_SSJ4_Vision_UMF.zip" "eac8751a1e89761b8ac7d233622eb11218febd57fdd76f3063b1cc9b1e3fb3d1" 2091559
echo "pronto: 3 zips verificados em $out"
