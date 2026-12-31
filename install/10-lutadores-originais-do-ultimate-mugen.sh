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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "0717a16645b4559c269d8637bd32a7b5ae69187cc18238a7004b81594ed6298a" 8509927
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "a98971326b26cd9b456cb02b563e8935737651df973aae5ee81da84286333ac1" 646501
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "638d47adc994b0a4b0ae0ccbb1f773b1f111c1451ac582edd393d5dc77ef598a" 12820409
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "1d809c6e62de62dab2ab4d8a77910f156be2bd2bf625a954c34c9b36b551b56e" 6173958
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "6e46afb7f65bdf58199cfeb20e71602a8c006c5cd5df85d684154548d985adc5" 930715
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "29b75b783317fa5f02de35b1270ae751e4b0989de41df795a6897c9686e81dfb" 10419270
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "a32d667dcea092754c555408ad8969c07d53a96fff14c04c6faeaa584aabe1e0" 10939831
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "071453e52366794ea7661d1dbdd008682ab8db942d80be5c220f9f3598f7036b" 7651781
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "fab5a339391da958bfbf440830ecfc33b425455aee6af52bc880bb9e809e6dd2" 1013425
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "cf69fb1534af5df60732380337f66aef23400d782cc500700a80b982e2aa41df" 7032500
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "ecf5eb32e9dbf74121e7515d3a3f6d253d4fa0d8a773ab0c3040547052c92428" 10589300
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "0c938347cab8430284ea5ee5aa179b521933f6df336415537b3f85103cb04858" 9277965
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "97c77cea460fcfbb0c32fc0d98546ece7c849cd7c9f25ba56148b5515d32b46b" 6626522
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "0a47648c5a5c824bc2d3485db8efbba81eec0f146e844196fead8ae035f1bb01" 8070718
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "6a46f424d058af0c12171dd93edfb50e794968f04f7ea777de52a90a9aceeee4" 9254085
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "51d83b916feb3c9b74b27cd8d0ae89d50988f3252c3ffef11f67427630805ea6" 11965425
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "b6b6d3123ceacf121b29201920db3e6aa1faaeae054ef64cd972f9be290df053" 11831506
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "11b47f9269b8889aa5b0421200d50d5f5646bff6ad8070055aef1ab7851ff2aa" 12559793
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "d0911be751ea18778f24f1892d5f5a94345de33ac1fded07c4371888bc202cda" 10760703
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "88961257f2f94a8c3766874eaf01ab4d77b1f3123ef193a47cdf809951846d51" 643006
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "a14b3d6d4a8fd187be5d5ef25991ef35eac38dc8da52abee2e0e31cdd5a66fd0" 7393058
echo "pronto: 26 zips verificados em $out"
