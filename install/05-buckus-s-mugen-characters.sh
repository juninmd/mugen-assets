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
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "b0418b7257f491c2f3db173dfdb2243d226450f2313ee1fe2603aec666b5afdf" 11513163
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "f844186846f1ac4449930d20b4308ac15e5e6eba7e0efeb672bf10c1eba8b6f1" 6910520
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "b25248b46ccb14636577fd18bdd05fc48d233fd536ba0af635b43f8e3f3e61f2" 8621984
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "4897809b366f6397a73e7045dc166182a93bff7ebdaa5c25998ae7a8dd94356d" 6282180
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "821dbb0fb9489ce23b89dee9a0e48159bcf6d7f588c8aa8baf7c1f15aa23bad8" 5765928
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "f809f138b7a11229f7c3f13fb75a2cbc654ae14e97277537e7a3e1225d829332" 5512348
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "a2bce24b80a0b1917a117e39611c6d7447cf4bcb350f791e33c6b4cc0aeeb327" 6280407
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "bdba872860ac9a7f4e417b1f8a4bfca78bc935750a5c7d91c9218ddfcdc2e912" 5480164
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "8157a2409964683f25ae6fafb042494a80506ab7e2537de7abedd06f5bc6e8b7" 6694285
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "3bb218c4309627b4fa98c74c6e431f57deb7350cabdd282c4a8ac9c12e798085" 5574441
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "0fb2ee4ce5455d9c1a916d0b7ad9b36d4174458d75c58d0a95f7b387baea4f60" 5319881
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "d76023083709ba5004ec270c836523fe9965be2715debfa547d6780d0bc61744" 5012468
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "846fb17fab88e42037e9451918571ede137dd8ea0ad32fe2a4d7afe52269fd2b" 7363210
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "50cedbfdfc546fb2186066712bb4f07a97b55a2c949389ae4afe3b3ecc27f7ee" 5757213
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "4c26d0aaba77dbf9290f3402b3fdbaa62ba0c30a27af72fb850950676d0eff86" 6622220
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "cdc65b45d30203e0eac7e93731bbe4b9087822dc0cb745b3e31872f695f9312d" 7545538
echo "pronto: 16 zips verificados em $out"
