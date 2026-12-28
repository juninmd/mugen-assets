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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "d7c3ad8af852a41613a7e8a329bef6770ca86d830fd051cff02589bbf49db366" 8297589
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "9a21ef1e9162d9a6e285abdc1b888bc3584e60e997498432f0d8d0058c61d25c" 646423
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "110b1b0173dcff8e048f1f492231b9187479e60d8efb9093bad9390bfa45331f" 12310475
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "e459436e9b78168714268d50ea0cb09144841f40f0271c949af286ec96958141" 6173825
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "f5bfeb9966921e59d6fa396c3d0d1542694d7660ca73c9751d7ce511d458de60" 930640
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "e5d372b08a0cc630c4ff3bea6446e99f176ba83638cab41a80936d4d05af86ca" 9808218
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "d11077a15f300790a8c1eb9dd7f169d12325b9cc9e506e7e98cae35c5731be21" 10281872
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "2330fa5a8878e9572f67afdfbb96cdaef90e98c606fc0dcbba347abec1d4e281" 7154769
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "6f66fc95b19961592ff99631f8f3f2ba3fcbdcefcec7df79f8b744977cde280f" 1006141
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "2ba39a4c8c99b92106a0fb1441e936153570dcba034ed03cff25394f5035f390" 6608899
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "cbcd3400d04429496e189c01dc91bc1e8c9f3a80d3798a2013678bd1821d06ae" 9957910
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "4a4012246f2bfa670e604bedcf1fd263019f237356e8cf2c3c43ae3ed4f26449" 8812638
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "6059ed88c4977c14479c708c1fbe8d1ec89565d758728ccb0b46dc0b0f9cd6dd" 6166026
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "a790c2f3588cb205d45b66fc0d7ff44c180fccd338aa829e2c4ca1fa2eca9aa9" 7412037
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "e05046bfec08358ca2c6c7cb9a192a6d02a78b686b6abae42be05ac6c4cbf693" 7699831
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "53c29059e8cd42fd780d6058740ba3d2f9b780f6a179a60bd114dbc5e6430156" 11193890
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "d008b812b1f20915d1ac306b4296ac26acc8b0dc692a35b481e8fe836aacde8e" 11193060
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "d1f52197465c77645b363fc1c3892967c47dc7f7c211ed716befdf649e82c5b9" 11849588
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "1e6d8cdf33717f735b7e1229837934626fe38fb3633cab77fc80c8dd5c5319fa" 9934525
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "eca375757bc63ffcb742c48945f34f4d48558d047c7f24c56596daa642951bec" 642915
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "fedf0bc711797b1e81a3436bbdfe391c215f00ce27b6c5242b09b68cf12d2740" 6778034
echo "pronto: 26 zips verificados em $out"
