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
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "2ae21178f30b9ed035b13fde50d925bdd1eaf441295d402710dac36021306454" 3552047
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "dc4071756a1a018116f2a2bbcf1a1f1c1b9f78c5d70aecc6613799b4551b3a68" 5326113
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "de6dd06dd0933afb38b1e645260a21f8da2dce6f2e904137aa22904155204d8a" 3927510
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "4fdc5494d317abf5f3880b9803039d7928ba6f529d0716a49b8c13126debac3e" 14835360
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "fd4ca1537f1e30a68b0b229770ea7795147c8222b2798ecee358aee05c610b76" 6728532
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "a0ebe0ae9c9e978f24f1286c21978078975b4999a63aa5bb63d3e9012a065c0b" 3516595
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "54cf2db356ed9f44b91a32ac843ac8b80a153ca4d5ed25ede61924d532970652" 23054156
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "d304b33c3279a9ce527ff79bfb23b6f4f1df5ae241c861da9b9d44c26257074c" 4608627
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "c326a35cf7e036ec7bfced6b0de99d85394965abf25d6e21d991ade8ec61c893" 5246445
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "57a9882549e37d2095597721d79d96b62f1cf13322b6f59441d50041963ec47c" 5479564
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "a8513ebe9bbaadbe50aaacf29b2cda6a936ecb730fffc03211b83dd07c880baa" 4875097
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "28fec1e4087192e43d8600c0bba99b9b55f8833f5104b37f65ba2cf7c293f4fa" 7662989
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "0bee41f222e4f2962602a42aa8faea8a711a8101907299a16f2757b835b3ccec" 8737923
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "3e0afab0ef0dd12b49fd67c305644343d8c2a7dc6ff6bef196500908255eba28" 7561265
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "8066700c48ed1acf6f9ed8093356c9cb7c1116c24a63943127545c49e3a74926" 9373625
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "2ee52a96ede294c2dc72e7cd798c633b1dfcb7b3b745ac465bdb99fe26aec6ae" 17753305
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "ab8f7a7140263575f73fd7e9f8c439245e7bf596e7b80767800d0dd419dbb0c3" 29390237
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "4e586f004eef8f30006c5f4ea4f214cef4f637e7203f6b5b8b2003060e910f7f" 4746554
echo "pronto: 23 zips verificados em $out"
