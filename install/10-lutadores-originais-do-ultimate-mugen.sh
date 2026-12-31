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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "2ae9cc979dcee1dd2f599c1109d02306977cdcc70975e328049087da201e269a" 8673661
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "a98971326b26cd9b456cb02b563e8935737651df973aae5ee81da84286333ac1" 646501
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "df421e1d41f170faebf22fe9d35314849cf9e15ca9f1fce86eb59526b3fa8f7a" 12990611
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "1d809c6e62de62dab2ab4d8a77910f156be2bd2bf625a954c34c9b36b551b56e" 6173958
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "6e46afb7f65bdf58199cfeb20e71602a8c006c5cd5df85d684154548d985adc5" 930715
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "8ba54023d7025aa32e7d6b7b4e871f9522e40a43adf6af6e52a0db444727eb9b" 10741282
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "6db43334198b72c4e014a39c47b54acdf195fb33278c9e985313dc900ff89476" 11304978
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "8420b16217f983b1925c9f5a60b15e644eb0e1825aa25833416bbd18f9f24157" 7829863
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "fab5a339391da958bfbf440830ecfc33b425455aee6af52bc880bb9e809e6dd2" 1013425
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "fdce2484284da97b66efaf72b28ac543447311eed94e500330c6ebbff349f13e" 7229282
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "82468c51df4315e58e6fc06c4770d270cbaebd4cd0da5e5c8ccbae651d34576c" 10784863
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "53c3336531279041f8011fdc852c54bfbaa1caaaee7176aa52f7e85b74c971bc" 9408411
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "18e94ef1daf60f4747051410f4aa17233678b85c4b635903a38d45d74d52913e" 6795215
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "b09f4206be6d8f3f4edfddab68917095a61e138bd29a03e7e08681b10f86d997" 8334877
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "b789eec1984318bedc9b7b428e6e0daf466704d89f097df9a150e541c51e3364" 11219681
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "bcbd6182ada87065e335195d193f77d44c2c7d590a2760300405d29830fc2afd" 12237974
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "a034bd63b4fd830259a6133b4caf45311aceeda41b0e387cff25e682e28daf7c" 12054086
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "6622dbb03ec5cbe34f5d0e5801eb09e3a87a3c4f62684e525af615012d315da8" 12787364
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "60b8823bea1f9dc339661be81d17f8706b98f2139cf156b40c3edba4c79652db" 11127206
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "88961257f2f94a8c3766874eaf01ab4d77b1f3123ef193a47cdf809951846d51" 643006
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "fa704852cfb61f22a3c2e1ea741c711ae868db208522b8d4483c6e625c3adedc" 7506660
echo "pronto: 26 zips verificados em $out"
