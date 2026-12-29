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
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "7fe82d289b09103c01b16522553d888cc5dfbf6305d0f72988deaf0d6a7f4394" 11513156
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "68c5e203640f3cbb8d9617765b17883dd9ea70d103af7d50b096beeb685a154a" 6910512
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "62699d63cd820cde05bf3e595289a618ebe450bfef0c4ab23ed47e26bbfc807c" 8621979
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "29fbc09c296d536c167fbb47ee390aa430041658bdcdd588af2fae120ca36b11" 6282173
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "1ef3990a061cf54124bc273812eaf3e26444d407700dca770f390166f905ffe5" 5765923
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "3507c513e85aad4b00f0e2c8c1c763e7724ab59fa475aeb2e2cb1e07771cc807" 5512340
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "8d58b9564a32367f370055c51c73f5bb31e71a52661edb7b1094138e8138d2ff" 6280399
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "e7b5863c30a0eefa93105e24c3d364933f6d04013cb743b116c28e60bb802d04" 5480155
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "05aed903804c5bd508c412a371e2978a011752a1c5831ecce4964d63db9b6041" 6694266
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "ceeaec1e025d60d49f2705c78d305e2489b2fbb515fb966c7e59ec1bbf31bdc8" 5574434
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "37cbd22714807170a35603e8f57ba22d31b0bc278e990e545d2a6759f4a233b0" 5319874
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "9555e0641e14496df6578857a01e4e080385a62e9ce5890597472bd65eab7a9e" 5012461
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "f5cd44416b6cbf68b6ce0f7736e285202b07df68051d7cd42c1beae5ed410152" 7363205
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "19d80091b462c8c5e48ea0c2ed553f1be097a7860c05d6e5003312597f1981ba" 5757195
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "9903eb99dc262385659dbef5d7660009c151d52173247a9315b0699a8273e45c" 6622216
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "ef1f20fe6a55771d764afb15dfef0b1c94fbfc2d297191941bf1600dceabe278" 7545530
echo "pronto: 16 zips verificados em $out"
