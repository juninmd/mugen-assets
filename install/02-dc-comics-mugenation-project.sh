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
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "4a436566858ea6e7a0a439ea776ef3b345c7f16dbf977a5c0ef96749a120f7bf" 3174846
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "1a9e695a1ab5f51f5581c00312684207f1b1fc70f97a582fe7a0c6da94d2b784" 11579796
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "a4ae77bc62b60c4e2237e5d3fd1e8ffbb1200a26f83a0e21d22d0e9da0ad006b" 4197750
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "3511ee8c269f819dae66b04fd2fad654b65345de523c3fec6493f462dae88882" 9459370
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "c07c3935447b6653e863d4a7ba8cd0a8abcc3905adbc4a5a9866e1348c39feb1" 2114597
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "d36238d556d012ac79d68feecf9e9e86db3b0d993d10b6d2615a967f120066f3" 5929550
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "9e536e745e48ce4730efd6802384d3f4dd850512a91afddb3414e90453792dc5" 13284187
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "4ef43aa2754b795d7ec3052f78bd9f85914adca82226dc8480a8bdcd4e5403b5" 4318482
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "211fad5600811b7980ae97c37248142bd24b38d7862cd2087e40de7dc196abf5" 12986927
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "3ee4e23d3c59f8ee3f991a32f18d3c4bc2f13af999e2e791ad033879dad58b97" 3399378
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "ec2c59dfee7c4fbf9ed8a638ba41a5fc1561974e2e29207e66abb71c634e66e3" 8295384
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "c2c5b62296b46c07d34de69e4ff914424120f67782029479c6da3d9a824f62f2" 1624443
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "6f7a7736dcd615a10737c3b40a9be370fcc997fed1070a4c515fa5db22489e86" 23429712
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "c3160ddedc505f40201185c2b58e750dec58c2194464d5067ccf38da1298ccdf" 2849484
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "dc97425ff3bc876179ea114bfd55f58c50240a3e539f33219ef6fb7578c5265b" 3369318
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "cae0fd612bb51032f9919c22f9c737b6115d43633afca282b2c0dd1bde580897" 5255272
echo "pronto: 21 zips verificados em $out"
