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
fetch "umf/BlackWidow_UMF.zip" "umf/BlackWidow_UMF.zip" "9a36bb31f377cefec512b3f433dfc97a81e4a0f096244c0688c4626479316e41" 3446884
fetch "umf/Goku_SSJ4_UMF.zip" "umf/Goku_SSJ4_UMF.zip" "b07d52b6386032c53058919890cfcd7648fb0ac45af2017e90abfeb869aa77a3" 12424405
fetch "umf/Goku_SSJ4_Vision_UMF.zip" "umf/Goku_SSJ4_Vision_UMF.zip" "06c630beebe07abdfd64a95808930659ae98b219160d95b1e5fab21670f7b9c5" 2091278
echo "pronto: 3 zips verificados em $out"
