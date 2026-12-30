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
fetch "stages/Gotham-City.zip" "stages/Gotham-City.zip" "15950c81936aea7323af0e36f14d7c9ab7717fc59b5fcd799f876004a89dd55e" 4323102
fetch "stages/Hall_of_Justice.zip" "stages/Hall_of_Justice.zip" "edca19c31331b61256cdc7a3e8af77a1a2d535045579057824d43e2396d19278" 5871322
fetch "stages/KryptonDestroyed.zip" "stages/KryptonDestroyed.zip" "9a9bf77ec59fac2f0ce08d8c559ece401fdce99cc28baee9b4425a3bd152ecf1" 7117893
fetch "stages/LTDsLexcorpDemolished.zip" "stages/LTDsLexcorpDemolished.zip" "34612def257fbc1f786e498c43760f0b4c0f8f90e1f7c1d4adfd0329facfd944" 2630717
fetch "stages/WayneManorRuins_1.1Zoom.zip" "stages/WayneManorRuins_1.1Zoom.zip" "cc848c6a2aeb4fa7376f3cbaec05f677bfadb5e1be9809bfd294cbaabbea2884" 3267830
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "3ed2bc7a5cf682a92c76ed2798117def13ee96e5bff7b2026308b873850cee60" 3174825
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "fda7b9a600b110139cebd2a6d9577cf940e7f1fd9185f3eda70368873b64ea6d" 11579583
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "fa24c186021671916d5c38b71c6aa559478ceba02249d801bdf49ab17d3d4887" 4197694
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "46812c3f96845becaa8e9e5b9881b9c668590cd894d164204ba667b98d9410f8" 9459148
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "80cd00ab67e47bdd65f71b651e19019dc6db42572775322055ae8cd4c2c22465" 2114359
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "248b5da06eaa91d26b835c4733211dc90a3c292a3aecca700b65680f367252c6" 5928646
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "6c126d01702810de6ba6b3a760ce49eb9e5f317b7c9ccc035fb245ca526b1362" 13283929
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "86b6ba618dcc5235cb4c39e4b70ce55f533b4f174c5240e7907fe0ba881629a4" 4318192
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "903cafbcb46980b2db122a7efc26c2ce4c2f93014b45c3607fdfbed56a30b68f" 12986662
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "80fd5aa7bba4eaf4fe1fc84bfe483d56ebb58c87f803da4514524f219e915ee9" 3399139
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "9420e00637ffcf5f1f9397f3c55e6b50760010c1af95b42ec295796af09b229f" 8295150
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "a4ab8ed9fc958b1b4707353afcdbc2c82beeeac4965742af93956be9274ceb2b" 1624120
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "96a0d9749fa19fd995a67c0691490fa2e7d2f8e440d0aece3a8950a77aa770d9" 23429338
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "cdf725fd33aa7d839c53227fe5e47aeed739b44ff515859bf784697221ce8e04" 2849256
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "0dc4db6c57210ae737cfd4400b3801ad19a93b376e1a126de2084d41a34e0a7b" 3369039
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "636a5ab0ce128adb15cefec705074b5479ff893d0ad9736ca9b6e29de905bae7" 5255147
echo "pronto: 21 zips verificados em $out"
