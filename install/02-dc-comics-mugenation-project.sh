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
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "3243fcb34df2fea7a047d6729b5b6d099f4424fd14a82ce28e906a71e676bff3" 3174818
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "18f9edf6a446fd1786aca2df5d047d66f9eee9e2f05dbcdb2083830ec0a3051d" 11579577
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "9b2ea0e6454a81d349ff914a4b73975cdc5911d75cc0a13ef76a124a6c054d9c" 4197523
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "077020d0de6b592b2b04ec0b7cb6531da363b351da66e61b34ea727a8ee63a9d" 9459140
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "f33135d66598da97090f2feadafaafacc2a479eb25ab659d063417331f96ee2c" 2114219
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "c20d387739cf24ff0759030c4ea2f3c99f3d510d165ddefb6e3e7a6bb8f56800" 5928631
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "97657a37ec43695643bc7ccc6a87dd1145a6847ecc7627de6eaa973dda0e311d" 13283922
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "8c2b465744d13bce29b979e94d435a45abd0ab83dbac51e71f3237b26ac34e1e" 4318188
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "052bfa821eb50a6ae4fe3f3bd7c2e74b84ea2f2b5ce93ec2665effcf685086ab" 12986654
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "21772b0d5177e596f1da2e04687cd2a917f834f66ab3d9f4a0b0e2b3a8c73293" 3399131
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "0d8cd6ad6bf1453b291dd4f67b603751a0d089cf383757e9e86711148165e137" 8295145
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "97a388c822ae477a131ac7d5fbe3f0341276019adf303010f9300514c80c17fe" 1624113
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "66744215a437368ac62f15ed48e0db573522738e2c255744ce1e9fe1ad8aa63e" 23429329
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "49658d610801c127d4891c652a42ce071a30fa3066f28cb179ea5a41597c464a" 2849246
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "f0a50fb130cc10d2222c060926d388a7b473b53872f0f77b7376b4ba1a3a0981" 3369032
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "3f5b80f358fc7004246e5fff862528c25b45329f97b09c2c03617d2c25db2091" 5254988
echo "pronto: 21 zips verificados em $out"
