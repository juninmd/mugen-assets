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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "82202e3d12fdb41852250c21af91152202f81f7c1d215f6265d19499292f9a02" 8298566
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "a98971326b26cd9b456cb02b563e8935737651df973aae5ee81da84286333ac1" 646501
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "51e8ab3bf9e6402a50f97680783db7b10b2148f22f714c83c2265a9db22fe77f" 12311662
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "1d809c6e62de62dab2ab4d8a77910f156be2bd2bf625a954c34c9b36b551b56e" 6173958
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "6e46afb7f65bdf58199cfeb20e71602a8c006c5cd5df85d684154548d985adc5" 930715
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "f47252d64c664d2434444499a475db5c28b6cae8857ae951efaa156741fdec97" 9809164
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "dd32776fc5e67580633ee929ff04064d99f277cbdc2c320e82e2eb3d9bb60aef" 10282743
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "9b2bbe803d9232197e02a2f9fa4f793f0095047799a7daf3893c1ad2f369b9e9" 7155958
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "fab5a339391da958bfbf440830ecfc33b425455aee6af52bc880bb9e809e6dd2" 1013425
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "51080f9b6e43a6d2b677af5e3b3da03ae67f5e1e1e86cc416c07986d85617ff5" 6609756
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "297b1f7f9a70c592d3d2f5c99ab84ea9cd5090753a094bd8290aece3a4a4cf44" 10092481
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "7633e1e7f2bdfc297747a47db434a331efbf28914579e9dfe9736d98dca616b6" 8813325
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "8e368c673350098ef246b2a91fac0909eed70e9274962bcef2a0bc8941b48605" 6270129
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "fc2d62a2461a3b09cb45ae0e92396c4af55eb8866967ca7307cb8c5cd19b1d9f" 7600805
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "b789eec1984318bedc9b7b428e6e0daf466704d89f097df9a150e541c51e3364" 11219681
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "d7b3b35ff8e66564b412c62976f85cdfb1f2800713977b3727a48616d516ae7a" 11459632
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "455e033cdc97c345148a4cce47ae99fa3d436f609583efe85eaeade4efcbcd04" 11354506
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "29ed4d1e94f92162a6a6656b1c3c523f78e4ee83817ae584ce66d5d9d5fd36a2" 12006796
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "ffe4ff79f56d6eeb1e0f1050383994ff2800a15fbf6ae577d1b48c7411aede53" 10211220
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "88961257f2f94a8c3766874eaf01ab4d77b1f3123ef193a47cdf809951846d51" 643006
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "5acedaaee89a32ba8b1b03a047f361f19e8ca9112ae6dcf38cce730d698c1326" 6900334
echo "pronto: 26 zips verificados em $out"
