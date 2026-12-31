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
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "e0adc7fde20c28d3601e98676c77aabc6a49e915b44797d82f225dcbf1c19e48" 12188023
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "7126447a5694b1b96f7a5c831af89b2c0785a6b2d43679cf31d37e2c3ad27a49" 8152102
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "20dc181fa5a923a723210b0d73f6a920940d457c0baa27a8c0770b9423d521f4" 14147611
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "d02bbe3ab16b4d5ec21268a4b143d620f2e47ec8a0d8e49b04ee60da7b98c1ed" 4345998
fetch "umf/Gohan_Beast_UMF.zip" "umf/Gohan_Beast_UMF.zip" "f979f549851f0a075b40922737d60b895eea9ef2dc21d8bc4b46184d1b2baf1c" 11943698
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "1cfba4d285ff758aae97abcc7070e2c4f04854ea6839b965da9d78cd5b48004c" 10120209
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "dfc613741eed127eb07e7aef75cdf2363ed3de80f096084d5bf8ca8d4995ed70" 11886780
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "2d96be4c779600ac73b81e4ea8515eba7acfe68ae1d12b9bf296d577ec221063" 7958556
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "6d9a85a9eeb4ee8f64eef3c17d1c66082f943b5b9b4d6bd882b350d683c62127" 8625074
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "f9dd5cda9ce6d7115abb571348accf9291762f9f9dcb50cbf32d69ba8fc4fad3" 7994353
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "c6a493336c2953a167d06c5f513e07c6f1be5b07e5c8a67d87683ec715453092" 8306672
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "baa3c8891c1d8bcaf0120f564c3794b8abe3c11219ee20495ada56bd1b211c42" 8434469
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "0a0703d8b344c54ed2694f3c114e928fde8c634d83f70b89c101ab68c82af182" 8593602
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "0a24b02c0dee7b83467df5ccf8c2e8228fc8448d12110ad70cdec10fb4f8e802" 7986114
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "53695790d104c23c87f1d2d8def66cb87a0603ba249816d4589c166162352221" 6554873
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "1afa4b91ba7de25125ea373d71b5056962e0cc130fdf1efad04766e590294336" 8067306
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "0743f3f3f6cdb9b854f486e7328efec98fa782c196aca677db7f45f52e29899a" 13871689
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "2b297aa7dd833f21a960b96e604143aa16515d401d0490c84bd8051da4e295ef" 13204818
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "03780e7911574634e594b5f493927a01ad4b257e140fe56fc4833c0de3f3f2e5" 11383284
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "a7a49cc7404195bc4e6ae033b11c98ea7738176aaecdc5936a6603495a430a58" 10801230
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "4e3ab86043a8c7b2a9db6a7936f0f2daaac5af84837ca2a7bd162ba64c51d514" 15901746
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "10c7737a21fde2902e4b633fa0271ab4d7b1601c7d613cd6e23e66e650b54ec3" 7852753
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "c504bfd99a5b25f4c9952e5b3f1c4a2998fde733620f7980678b14086ae00b8f" 8284200
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "17e09f4c814422aead52b2b82f6f0982be30d4b3efc2acdd7848de744a181737" 13376999
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "1489f5e5c6034d672220a0bba4bd528a44373490535d889f0374bf3f1a65eea9" 7941355
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "860c4dd1420882c9597cc5680180d96fdc5d8acf662f209a55c05804d531d548" 6131920
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "b2c535fe379060478d5e91a916800b2e746650cb0c7d6b191f3caad49f37301b" 10069255
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "a6344b7c5872f7675c97ec437dd971aac54d177e0c3e0f300720e347680ecc22" 9376950
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "f81949589899eb2bf0cdca12acac0f117b61e310b64aced4b49a7c47558eb244" 11398219
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "f3a41a0a02a50d164f5a2912f3bf86597cbcd22b21ca491eca1c116cd4e922be" 10630634
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "d0ea03392e0002846381e31ab626c7d230923276ead6f4e5554ac121f9dbdf06" 12456888
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "0bc4d4eb384b23e9af48340dd59afb53ccae1a274a4c0df4c5d859894da31b6c" 7374332
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "24cbb28a429e7eef0ca0a52aae52796e7c81bc114fad221ec1817f2ba831823b" 11262534
echo "pronto: 41 zips verificados em $out"
