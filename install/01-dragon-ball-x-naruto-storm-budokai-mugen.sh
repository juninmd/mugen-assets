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
fetch "stages/Academia_Ninja.zip" "stages/Academia_Ninja.zip" "e7eeef96df546f7e5b0a8a2f30df20ca7d43e006fa239d5c147415905f0b161e" 1822965
fetch "stages/Campo3.zip" "stages/Campo3.zip" "25905e707bd2c7ce30ddc4d316eb84f01c516566a65860ca4f6131bd200d832a" 7055657
fetch "stages/dbcity.zip" "stages/dbcity.zip" "a3250545ddcdeb73bc7c8c857b455e49866236796d4b31541cb2a6bab27a4cb4" 2380188
fetch "stages/dbnamek.zip" "stages/dbnamek.zip" "83f03fda5495b5eeb92664356d46207edafb009b558cd00f0df0f6760895d39d" 3538892
fetch "stages/dbz_kame_house.zip" "stages/dbz_kame_house.zip" "bedf71b7336ed30392a0add071f345f5b777486c04ebf558e8ea78908b86c2e8" 5578447
fetch "stages/Examendechunnin.zip" "stages/Examendechunnin.zip" "1270b63bfbd23f507a0e56178d40bbfb4bdd800d9822311fa87baba1d1ea8635" 2746911
fetch "stages/Grand_Fisher_Stage.zip" "stages/Grand_Fisher_Stage.zip" "6ac9e0c7c53858bec516f2d33a82c4d444bb434c604060c4e0a775ee4429f28e" 3790254
fetch "stages/tenkaichiHR.zip" "stages/tenkaichiHR.zip" "a3f4edc90b347308066e76217c6aff857be92f82c44fe8424901bf7e13996222" 1062695
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "47eeecb02247e8a4bea15ca7a5636433ba80dcd46c4b1bc842b74ffd98ead41a" 12188138
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "78d1b81b85103105f1dc365afb9893ed00f2f133323d6dfe411afade3074931b" 8152289
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "498d4abb00f261882d994f63b218126932291adc24676fe90c719a454bb3eaf4" 14147796
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "7706334870c773b1e250a6f287d141ebea1ad50b3c98312e47c026ede4f1c231" 4346225
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "a45dba60c8bce855772231a91f9cd0dd5c0270f50ba43f72d891354e47594258" 10120322
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "205425a094c86a8d08e77b3772cb3466938e9b44fc009577aed5b9ee3ec3fdae" 11886932
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "82f7b2d12607055374f75c917885cca1ef386850f982afe0b32476f84959ee9d" 9856263
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "5c3277b4180523dbbdc6026128953ef64ab9ecbc942c0af51b04bd066fc20407" 9771976
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "5200d9775ae2b897a63d528181568cd795ad13a01920a46c759d005d55df71fb" 9174537
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "a610745adc77b2b879de5247612ef36beff44e93ebdd00be077d3615dc6fdce9" 10133641
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "e083c23057a99799f766826e949fce19cdb15f38bb89e2325f5fe46265a84ffb" 10519250
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "d685be0f0b3aecd55d997e8aafa83ac0ecddd82b83f03303277f49fa5d087dde" 10498439
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "52dc7a14a6cd60bbd8aabc9e858ff0959efcbab980b8bfce198ce56a08f21d11" 9166310
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "351d2df447394b63c25c65f6c8bbee0a8753210d9e95894e4feeed3203af2252" 6555081
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "0eeb057fc55b25edb6350a46161d2b71819e3952a429df5ee947a8f248bf1fe2" 8067496
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "5ce355c5aff8186efd2da442b1c794a2d978b1cf2cf4a844c4710108fa1a7cf5" 13871887
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "882108b897746216b32c511d742b3351dcfa5d6e4833aa75e43671aa0f191abb" 13205041
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "cdf19341b4afbff0e34a741ec870173784df03950d9f93223379639a663ace67" 11383467
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "eee130056fb78ad88433625e07d955c9c9679c77f7e3d61c3f9566997689421a" 10801452
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "922b0f34dc96291d423f242e0a5195b358999d3b7c27f65a9db2350f4d1b8a10" 15901701
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "2f2ffb15c69d37dc8a87528d4a495bdbae508a17cb1f44e0f51a0020406736f5" 7852977
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "dae864c1c71c3d59272338edda633d1a44aa4f5fce39f74b8d5156d7e0b9704e" 8284280
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "7b12e0edb2f5c1b19140cc40e89dc9a023e4d004fdd226730df7a173cb3c9bc8" 13377194
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "83e5325d1e42e13bbda02bde205b91829289d5973db400bae87f6fcdc484a77c" 7941541
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "a926986b5b0236e6476b5842926c2110098f9d6b6073b26dfe625732b3c0aec2" 6132019
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "a02f8af60cb03a830493158f2fda085c671570bdfe30e6cc8bef3196ce365781" 10069467
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "8342b84e6f4f1e742ba203d4587ab639ab2de14f23b44dcf36f6ba216bc3e799" 9377165
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "835c30120e40981757ae7a067cb577ba5bbfbcd35b0e659a64a6cd5eeef0ec89" 11398417
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "149c52e388d62697bc1a729f7b5bbe65ac78ad115b6b3dc6e7f7e70d33e9dbb6" 10630876
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "3416201b5c7a062d15d6a1e3968314c4c9c9e3f0afc564bda99837739e00bd2e" 12457179
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "f5f975cb7316642d9fe70cd80b1601ae132082db950a4332fbff5c16e99de725" 7374632
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "49d0749f472eb4e344b0619ff722ba0a284f07d14c8ff4970ea123d00e51ef7d" 11262693
echo "pronto: 40 zips verificados em $out"
