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
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "3aa23b9685472fe0567abb5626ef7e3ee62649f1e843f39f95d056710a8f511b" 12188018
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "fca3fb57359fb91cbb665ac4014b5f56c3e9771a9ceba5d36f27bb52a41cd0e2" 8152096
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "ace8da61e1bbf1910918c8ae9143dcf01f29ef91c005b98e6abce246ec016b9f" 14147603
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "75d55130b720e7db628ebb196186c62b92cc33d4f45611307013b4f0d5096b67" 4345990
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "40df30da1979a5a742511bf487170d0535f3e1413f14d140c8fe6ba55316934c" 10120201
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "d465c70db4eba49e4dd12ba1a1415154a7eefc590c4357ddc045aa433ed76d4a" 11886773
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "2d96be4c779600ac73b81e4ea8515eba7acfe68ae1d12b9bf296d577ec221063" 7958556
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "6d9a85a9eeb4ee8f64eef3c17d1c66082f943b5b9b4d6bd882b350d683c62127" 8625074
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "f9dd5cda9ce6d7115abb571348accf9291762f9f9dcb50cbf32d69ba8fc4fad3" 7994353
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "c6a493336c2953a167d06c5f513e07c6f1be5b07e5c8a67d87683ec715453092" 8306672
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "baa3c8891c1d8bcaf0120f564c3794b8abe3c11219ee20495ada56bd1b211c42" 8434469
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "0a0703d8b344c54ed2694f3c114e928fde8c634d83f70b89c101ab68c82af182" 8593602
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "0a24b02c0dee7b83467df5ccf8c2e8228fc8448d12110ad70cdec10fb4f8e802" 7986114
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "ed597990fc09bd5597cca30eeb65891a5ddf6a92345a81228d781e66f2cb52cf" 6554866
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "794abdcd7ad85c4035991b2991133aeadebed2ef02da7c400bb153938a142ac4" 8067300
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "4326fecb3619c8627fa327d69125b8fecf13832e0769a62e44a1351eb73a54a0" 13871683
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "6940307a29a248cab65b2ed6543cd8b2cdb7a227dc0cf7847c79c3fda2174326" 13204809
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "8fad4f8a775215590b877caff90aa37b7b3762cdd0cc0ef35a934eb918000082" 11383274
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "5a3cfbb55c22fc9daa88f5ec8a1bf3472907e7fa48ea5954d06346834b13142d" 10801226
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "90eb8b004dcf806b340f3cbb0def6ec9e3f9c35298fed6d260edaee7611d77b8" 15901539
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "5f739c1da08d31791f9784246ea2b7dabae201722e0b3d9ec3789234ab8b78e5" 7852750
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "f8764a4561b3989672b28abd3d2b4111b4bb19dca4dec6fda11114aef9ff8861" 8284025
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "1c94c60cd6bdd5be863909763d04726fcdb6878942028e660e5fb7d4556c3990" 13376993
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "ed24a6553b5b5b8ae8f612b56d2da7794ba73115782abed6d38888f2278e989d" 7941347
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "de457ae2b3812c1641e8c4f51609d052d84c0d00705ccec4c415804763b7fb69" 6131916
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "53bff63deaee333f17564f2d8cc8fbe56ffacc72d54e6036aeff95a501acec58" 10069248
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "833133fdae03128262040759dbe30cfd4174e880e6d39d6922a895620c66ba4a" 9376941
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "890a071948ebaf66d9a1a72009f06fb64859e881ad197f8f644373afa2e4bac8" 11398212
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "4d1b228f67af46b35085f3e4e89c43cb9cc200ea09ba1a63d8e231bfd52cb4ab" 10630627
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "63f9ea646f904a13ad83e1767b6b7263848d7cbd751995a205ea2272b21a17dc" 12456884
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "cf08c726d526fdc69b5a39a89f6944e8e996201eeeb74cd8283b0fb4e42fece0" 7374325
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "ebc72a842826d031b36433a0502d75351bd0e69120ea24a363cc52828fdd1e98" 11262530
echo "pronto: 40 zips verificados em $out"
