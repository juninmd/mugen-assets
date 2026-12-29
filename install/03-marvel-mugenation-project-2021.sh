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
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "1a9a700bb6928f6d6d543997c6033c4323cdd9c97ee9d7ce452a67fff13d2bc1" 3552041
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "7c40f7a51e053c4101e6a4a332a5821a8960a8abe6300e3dcdee06ce5557b689" 5326104
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "d45f04ebc6931757f6cc7b97b7d15206451b773a14fa8debf51682003c1f86c5" 3927502
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "cd6372174019f50e65faa8fc1ef45a126acc591a8ef1c37fd7ea793b5c9ef4be" 14835353
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "2a123216e70a5087b84a51bf2874ca7407dabfd2fc3b4baffaf7a268d0c25f85" 6728528
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "da431a3c2a5ca8a9fabae778e0d33d96d727fcde7c8dcfa0051b6f8baa9c72eb" 3516585
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "4936a27d5adb94580f603bfc6071f99f514e61664cd265a1992b1fcc9f477b2b" 23054153
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "3f4ae4f1fb12d00172a660c2bb5779a7efc453f53211238cb8b113899cc4a767" 4608621
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "89a3401e429d73ff441b3595aedd361a7c70821b086107e9bfc7996dbfee75e3" 5246438
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "3411e6a613d537bb48166e05addc19c6baeb20fb5736ee6439942ed778e0acbf" 5479556
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "56a4c61c071c6f72087b4140ba10f4781354328dd131fd65901590749afc0349" 4874920
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "9104f4cfe931588c65dd4086d8b035fe2a94c935e55c9ecf0feadd87c09efabd" 7662983
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "7a5a131dbebe3a96c8c5f7af739458c9e42ab47d66d550e923ca97953d5ff562" 8737908
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "12e1e2325b17e71cd58c819d0fbb4d4867624751de0d8de4fa51caa0c4cb562b" 7561093
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "45f9faf2c8ec410cce6f0a20c358d444cd8072d1ad5a632a83283b32bca869c6" 9373622
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "f5b82f8f46659c882a4d8493f2703678ff641b982f56f90c34a38c90c9021b1d" 17753129
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "91d7eafa01b51b10441af73e1bcbb7fffad12c843198fbb20a1537527b63e5e3" 29390230
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "beda2636c942864772ef7e1d76d8a8d5f1d9dba22163811af7be840f6b52460b" 4746545
echo "pronto: 23 zips verificados em $out"
