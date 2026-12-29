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
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "180493c264fe2fe7ab7af6aa1f1bcbff4c250ae9e5051502e98852cb888e812b" 11513189
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "71e5587d9dd7d4e7c932da5aa638e666390dfc851ec7c8ae81cacd371e122f15" 6910590
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "e89bfe7c0785f006064129aed8f55f3527fcdbd84a1f15a2d25cc8a21c4e0544" 8622118
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "f210ffefb6c6e9de3af0f84235b4385584ee912df263dee169eaa05bc34f70e0" 6282317
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "15da27e7523398550edddbba9b28984997cd437e7ea78f6c6f6a9528cccf942c" 5766036
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "22977568050355ca220bd50da00b6f56deadc3e1c92b90bfbffcd419a3193580" 5512371
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "27eaf2f5db8aec4c00e365265ff3aac8ed5147502b5ac03e7182d0fd2363b7ab" 6280698
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "5374462d4fdbb709580ed2506bc1c6094a989c81dec04e68ccd1bceea3bcf8fd" 5480239
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "122187a23f4a5ea70f08c79b38f092705686b4dc6049ca50283e293303d5060d" 6694444
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "3e94ac7ce90084c7bd0404e499f0d5762d1f83db839b0a3849b64fa68fcf0aec" 5574585
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "292dc1f5107b6c6a211b3e22a751f229040271f76ab42074c9b935d3caf1c5d8" 5320041
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "a62375319d2c3d84d11249a6eab02344b8cd7c3d0cd7e060c1a91b057a305f14" 5012559
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "02a1c0440bcac6001314adb40c51e4a9ec9483018b717c656872c885354fa3c8" 7363363
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "d3f380bdd60ee5d78af1d8021c08c4a00d351f1721070047ac3c98e978e781a5" 5757408
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "7393700b7df0842693398c6ec9b5fa6cb4ecfc44bbbc0160f01c7015a02c46d2" 6622382
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "bcaa43a49bd788552942339002cfe4d726fee3f0f08a8612ed4e61fe90a47619" 7545724
echo "pronto: 16 zips verificados em $out"
