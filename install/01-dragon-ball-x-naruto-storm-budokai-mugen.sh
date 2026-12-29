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
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "29694c48d654e9e5e46e9c428f13a3b319bd92879943c03f63cde282d92c7fea" 12188021
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "fca3fb57359fb91cbb665ac4014b5f56c3e9771a9ceba5d36f27bb52a41cd0e2" 8152096
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "ff1396c3ce7af913d9ded08b43e1561e62b0073a210cec3202352137065f3840" 14147591
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "75d55130b720e7db628ebb196186c62b92cc33d4f45611307013b4f0d5096b67" 4345990
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "9e53d766e8bcdd6d4c94c8dcfa4463478397f1276db8fd4fe80855cb3a99c750" 10120202
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "7bb8ae58801c65a88322f50e7f0dfd9982667827b7b9d9daca4640439d8f6f1c" 11886771
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "2d96be4c779600ac73b81e4ea8515eba7acfe68ae1d12b9bf296d577ec221063" 7958556
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "6d9a85a9eeb4ee8f64eef3c17d1c66082f943b5b9b4d6bd882b350d683c62127" 8625074
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "f9dd5cda9ce6d7115abb571348accf9291762f9f9dcb50cbf32d69ba8fc4fad3" 7994353
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "c6a493336c2953a167d06c5f513e07c6f1be5b07e5c8a67d87683ec715453092" 8306672
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "baa3c8891c1d8bcaf0120f564c3794b8abe3c11219ee20495ada56bd1b211c42" 8434469
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "0a0703d8b344c54ed2694f3c114e928fde8c634d83f70b89c101ab68c82af182" 8593602
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "0a24b02c0dee7b83467df5ccf8c2e8228fc8448d12110ad70cdec10fb4f8e802" 7986114
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "1179cee1c1d9e4fff5e77e0fd6de58d9d62f3abb3b1afa795eaacc92040b976c" 6554864
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "fe7c18ae6fe8a18770d7874e8a737b67a7ac7191ddf0966e2b87f38ec7148809" 8067290
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "4326fecb3619c8627fa327d69125b8fecf13832e0769a62e44a1351eb73a54a0" 13871683
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "6940307a29a248cab65b2ed6543cd8b2cdb7a227dc0cf7847c79c3fda2174326" 13204809
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "63481c4c589312e42bac137f5567a4d6ed93ed29aad008a616cedf64028d1993" 11383263
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "f82314a6dff2bcfbba8f4f63381b93798e180c6e1a047729ed5bfbe61e08eceb" 10801216
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "9d68e7d453d2415984c9fd489e3328673ba34abeea4b748c187e4f08700eefe1" 15901539
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "5f739c1da08d31791f9784246ea2b7dabae201722e0b3d9ec3789234ab8b78e5" 7852750
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "705fbd08ea3b38cd4d9ffcbc2ea0f71f1bfab4ce4726584d1ba97fbb204263b4" 8284030
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "1c94c60cd6bdd5be863909763d04726fcdb6878942028e660e5fb7d4556c3990" 13376993
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "b40e8735ff14fabe192904902d58f573c0abb016db3e750cea9eda644d543836" 7941346
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "de457ae2b3812c1641e8c4f51609d052d84c0d00705ccec4c415804763b7fb69" 6131916
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "53bff63deaee333f17564f2d8cc8fbe56ffacc72d54e6036aeff95a501acec58" 10069248
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "5073481a83b3729830ed0f0a701a663f5847208c37dcce2905370f9f389d817a" 9376936
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "890a071948ebaf66d9a1a72009f06fb64859e881ad197f8f644373afa2e4bac8" 11398212
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "4d1b228f67af46b35085f3e4e89c43cb9cc200ea09ba1a63d8e231bfd52cb4ab" 10630627
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "e28d6c2742b49f6485f57fbf91ac2c4fe58190b10342b46395404a0a852ae73f" 12456884
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "cf08c726d526fdc69b5a39a89f6944e8e996201eeeb74cd8283b0fb4e42fece0" 7374325
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "ebc72a842826d031b36433a0502d75351bd0e69120ea24a363cc52828fdd1e98" 11262530
echo "pronto: 40 zips verificados em $out"
