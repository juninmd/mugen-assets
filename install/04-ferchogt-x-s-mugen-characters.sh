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
fetch "umf/MvC2_Iori_UMF.zip" "umf/MvC2_Iori_UMF.zip" "41eed260564edf86876420bcf914653f58467b060991d67900521469468ecf2e" 24915928
fetch "umf/MvC2_Sonson_UMF.zip" "umf/MvC2_Sonson_UMF.zip" "e65bb885b167159b9142cd69c23834179a73b93ef86db7e6ffbc092be1e5a652" 15350844
echo "pronto: 2 zips verificados em $out"
