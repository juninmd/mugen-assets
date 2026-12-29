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
fetch "stages/AvengersDay_1.1Zoom.zip" "stages/AvengersDay_1.1Zoom.zip" "a70669ce22203a3669a626c94cad52181f87194fcb260e603ec9b36ddac356e4" 1350584
fetch "stages/DarkCerebro-X3TOG(GBA)_1.1Zoom.zip" "stages/DarkCerebro-X3TOG%28GBA%29_1.1Zoom.zip" "473ceb77323f617b09b089335d6fa88fd3e06faa93a901445a381362dc2b3588" 4122470
fetch "stages/HydraAircraftBase_1.1Zoom.zip" "stages/HydraAircraftBase_1.1Zoom.zip" "64b7b1368db52704ef2b9b9d9df21090ecd0d6cb1ff13c247620afd09073025f" 5870758
fetch "stages/OscorpLab_1.1Zoom.zip" "stages/OscorpLab_1.1Zoom.zip" "25df7e90fa73348b3ad4c5025c711c46d236ae130d4b5ed241611949ecb03cf1" 9200029
fetch "stages/xmagneto.zip" "stages/xmagneto.zip" "78143b75b66f85bae91ec27b59ebadd7fb9ff5cf3face58abc95b842a07f426d" 159343
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "6ca8c774cd7fdcc865c06adf0c06c78f9c7f6512471723ee4d911890feeec8b7" 3552205
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "f17b3a1e14528eb565c1951bd8994522a9efa261fb9474b2a5e95f871e808723" 5326345
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "535705d05e6e1bfafd46d02759010eb16274054923dfe60b7128f754a8050b49" 3927750
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "a0e0c9456dc38ea4b25b155ff8a5e7b3d40f20ea856cbcb06f61714c90d3186d" 14835490
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "fcef27fd9d8dcb80fbf5f94b0b6af0b277a3831bee9d31e7f3d4972364dfa23a" 6728660
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "b66497ac449a3a5a2f999b81ac3116d71b881124a2d16d47fa8f093e12fb7dcc" 3516829
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "d0f3ebd6080022fe867740d2c37dc6295c2b0e4c144292611a50fb8275a3da72" 23054359
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "5619a5b4a8298bcb0b8093a7755f21e60b6c4436d1a6454a96313c811956468d" 4608814
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "2feb34e3a56c355adfd11f57962d23d043914c7f104571272208904add4b4482" 5246689
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "114690f55d285bf63e6c2fe132725d7ad8724ae3f4950e38eb6db36511e226e0" 5479917
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "2b52ba8ae37242ec0073e44741c126cb7cd1e542083b46cff89cfec24f8ef64c" 4875119
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "94c65b615b5707b7cb10d94e97365f82759de7ff587c880c9430468c66def9cc" 7663368
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "43f4abbc40713de91cc0a45218a07532cf6f3813abe7fec78395e28d0957f903" 8738177
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "8b40e70c9982b03c44d1b9c4342955993e96b37c1f39756b8174ccdad19624fc" 7561309
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "e60ef8418eecff0fb10427352a2005f756151a7ab3d102ae7ad192724493f166" 9373923
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "ce5e6706dfba8615a60b2d492a40e35b1c900cce46855ff494c0becb0047fdbb" 17753476
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "97f33f4508e78da99668eddd77cd96820206a7e20d5655690933fe27d55dc3d2" 29390578
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "93712be638cda5068ec41d579483d3cc28dd06772abae71d1b2191b32f3781e5" 4746906
echo "pronto: 23 zips verificados em $out"
