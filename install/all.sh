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
fetch "stages/Abandoned_Bus_Station.zip" "stages/Abandoned_Bus_Station.zip" "2c10b2c704d4cca3933ec072673899826a80223480dd6a02ea864fcbe79f11b1" 596885
fetch "stages/Academia_Ninja.zip" "stages/Academia_Ninja.zip" "e7eeef96df546f7e5b0a8a2f30df20ca7d43e006fa239d5c147415905f0b161e" 1822965
fetch "stages/Amys_Room.zip" "stages/Amys_Room.zip" "bbbe76805cfea0b96767f3a99b0a070f639ab3fa5ed565adacfa08d062ac72c3" 4948513
fetch "stages/Android_Market.zip" "stages/Android_Market.zip" "a935b8283e21796db70e3050d991716181e91609dcf7771dec1440139b58ecfc" 531721
fetch "stages/AvengersDay_1.1Zoom.zip" "stages/AvengersDay_1.1Zoom.zip" "a70669ce22203a3669a626c94cad52181f87194fcb260e603ec9b36ddac356e4" 1350584
fetch "stages/Barney_Music_Town.zip" "stages/Barney_Music_Town.zip" "d73a9ce2c2ae48feb70e15ea69f05ea357edc9094f5073d40136b3edc4600cea" 1668142
fetch "stages/Campo3.zip" "stages/Campo3.zip" "25905e707bd2c7ce30ddc4d316eb84f01c516566a65860ca4f6131bd200d832a" 7055657
fetch "stages/Choujin_Armageddon.zip" "stages/Choujin_Armageddon.zip" "5150d4229baea12cbbaa643f7e8cce9ed953f0a6c445de1d2066b4d104641c43" 44415
fetch "stages/Choujin_Bamboo.zip" "stages/Choujin_Bamboo.zip" "1f4e131d0d592bc30752b4f77e15dccdd36e03c87cec2f911bc0e85409818f7d" 132159
fetch "stages/Choujin_Dino_Desert.zip" "stages/Choujin_Dino_Desert.zip" "93008c5a965889294b8c0b00ce1749bc9fb789563e6d1e951a629fa7d429ea3e" 93214
fetch "stages/Choujin_Frieza_Spaceship.zip" "stages/Choujin_Frieza_Spaceship.zip" "490a462292099cc3725664870797fd3e1369067727b421f9b00f1e611edcacd4" 71520
fetch "stages/Choujin_Hope.zip" "stages/Choujin_Hope.zip" "2fc7789a4acb235c7fc4c18649d6f62b112191758c1259834cb9256637387deb" 88491
fetch "stages/Choujin_Inside_Spaceship.zip" "stages/Choujin_Inside_Spaceship.zip" "ad9d82785db14ab4a3a55fcc38e447331ec4e0c5b76593d0a400e69c89b477a4" 101474
fetch "stages/Choujin_Jurassic_Jungle.zip" "stages/Choujin_Jurassic_Jungle.zip" "6f7d86080b804f761ed1425f46c4efc0f1f96817525c04fa86ffbcce6f6420d2" 117978
fetch "stages/Choujin_Northern_Capital.zip" "stages/Choujin_Northern_Capital.zip" "7946989f32195108d9bea490d4e19196894bbeee87cadf36f43b95640a22b0ef" 71291
fetch "stages/Choujin_Room_of_Spirit_and_Time.zip" "stages/Choujin_Room_of_Spirit_and_Time.zip" "363856a08aaeb6b851ea168519bd0e648c85b608c04757ff33a3c349f27751fc" 21625
fetch "stages/Choujin_Shinden.zip" "stages/Choujin_Shinden.zip" "870061954dc42b3654d340465adafed9cbc3500c11a50e81e79bef8a30a6be20" 47846
fetch "stages/Choujin_Suikoenbu_Shijin.zip" "stages/Choujin_Suikoenbu_Shijin.zip" "3f50d87c1a0a75b41e6020148b8b36ceadbbaa3112cc7a9340682e4481df4e1c" 158712
fetch "stages/Choujin_Tsuki.zip" "stages/Choujin_Tsuki.zip" "4060334d96e00147f28b80a9753b97bb87103eb85efcc263a5dbcda08a45a198" 79501
fetch "stages/Christ_the_Redeemer.zip" "stages/Christ_the_Redeemer.zip" "41baecd4e5f751bbc2d469b92284a6aa3cf2ce9f9732a01366216e399cdab1c9" 299551
fetch "stages/DarkCerebro-X3TOG(GBA)_1.1Zoom.zip" "stages/DarkCerebro-X3TOG%28GBA%29_1.1Zoom.zip" "473ceb77323f617b09b089335d6fa88fd3e06faa93a901445a381362dc2b3588" 4122470
fetch "stages/dbcity.zip" "stages/dbcity.zip" "a3250545ddcdeb73bc7c8c857b455e49866236796d4b31541cb2a6bab27a4cb4" 2380188
fetch "stages/dbnamek.zip" "stages/dbnamek.zip" "83f03fda5495b5eeb92664356d46207edafb009b558cd00f0df0f6760895d39d" 3538892
fetch "stages/dbz_kame_house.zip" "stages/dbz_kame_house.zip" "bedf71b7336ed30392a0add071f345f5b777486c04ebf558e8ea78908b86c2e8" 5578447
fetch "stages/Examendechunnin.zip" "stages/Examendechunnin.zip" "1270b63bfbd23f507a0e56178d40bbfb4bdd800d9822311fa87baba1d1ea8635" 2746911
fetch "stages/Gotham-City.zip" "stages/Gotham-City.zip" "15950c81936aea7323af0e36f14d7c9ab7717fc59b5fcd799f876004a89dd55e" 4323102
fetch "stages/Grand_Fisher_Stage.zip" "stages/Grand_Fisher_Stage.zip" "6ac9e0c7c53858bec516f2d33a82c4d444bb434c604060c4e0a775ee4429f28e" 3790254
fetch "stages/Hall_of_Justice.zip" "stages/Hall_of_Justice.zip" "edca19c31331b61256cdc7a3e8af77a1a2d535045579057824d43e2396d19278" 5871322
fetch "stages/HydraAircraftBase_1.1Zoom.zip" "stages/HydraAircraftBase_1.1Zoom.zip" "64b7b1368db52704ef2b9b9d9df21090ecd0d6cb1ff13c247620afd09073025f" 5870758
fetch "stages/KryptonDestroyed.zip" "stages/KryptonDestroyed.zip" "9a9bf77ec59fac2f0ce08d8c559ece401fdce99cc28baee9b4425a3bd152ecf1" 7117893
fetch "stages/Liu_Kang_Tomb_MKD.zip" "stages/Liu_Kang_Tomb_MKD.zip" "a320235f95f01727baeae7653cb20e86e55c35e2c72af9ad6fcf2becd4682c09" 1434318
fetch "stages/LTDsLexcorpDemolished.zip" "stages/LTDsLexcorpDemolished.zip" "34612def257fbc1f786e498c43760f0b4c0f8f90e1f7c1d4adfd0329facfd944" 2630717
fetch "stages/OscorpLab_1.1Zoom.zip" "stages/OscorpLab_1.1Zoom.zip" "25df7e90fa73348b3ad4c5025c711c46d236ae130d4b5ed241611949ecb03cf1" 9200029
fetch "stages/tenkaichiHR.zip" "stages/tenkaichiHR.zip" "a3f4edc90b347308066e76217c6aff857be92f82c44fe8424901bf7e13996222" 1062695
fetch "stages/WayneManorRuins_1.1Zoom.zip" "stages/WayneManorRuins_1.1Zoom.zip" "cc848c6a2aeb4fa7376f3cbaec05f677bfadb5e1be9809bfd294cbaabbea2884" 3267830
fetch "stages/xmagneto.zip" "stages/xmagneto.zip" "78143b75b66f85bae91ec27b59ebadd7fb9ff5cf3face58abc95b842a07f426d" 159343
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "0717a16645b4559c269d8637bd32a7b5ae69187cc18238a7004b81594ed6298a" 8509927
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "a98971326b26cd9b456cb02b563e8935737651df973aae5ee81da84286333ac1" 646501
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "3ed2bc7a5cf682a92c76ed2798117def13ee96e5bff7b2026308b873850cee60" 3174825
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "fda7b9a600b110139cebd2a6d9577cf940e7f1fd9185f3eda70368873b64ea6d" 11579583
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "81c3ec4716e1107f82a37742abaa5d710dd824c604cf82cd4f18d7d2aafef980" 4197696
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "46812c3f96845becaa8e9e5b9881b9c668590cd894d164204ba667b98d9410f8" 9459148
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "2ae21178f30b9ed035b13fde50d925bdd1eaf441295d402710dac36021306454" 3552047
fetch "umf/BlackWidow_UMF.zip" "umf/BlackWidow_UMF.zip" "d61ed07b252831b5d0a1e923341fada1308adcfeae63c12ff47125b029d56a99" 3446881
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "638d47adc994b0a4b0ae0ccbb1f773b1f111c1451ac582edd393d5dc77ef598a" 12820409
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "b0418b7257f491c2f3db173dfdb2243d226450f2313ee1fe2603aec666b5afdf" 11513163
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "f844186846f1ac4449930d20b4308ac15e5e6eba7e0efeb672bf10c1eba8b6f1" 6910520
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "b25248b46ccb14636577fd18bdd05fc48d233fd536ba0af635b43f8e3f3e61f2" 8621984
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "4897809b366f6397a73e7045dc166182a93bff7ebdaa5c25998ae7a8dd94356d" 6282180
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "821dbb0fb9489ce23b89dee9a0e48159bcf6d7f588c8aa8baf7c1f15aa23bad8" 5765928
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "f809f138b7a11229f7c3f13fb75a2cbc654ae14e97277537e7a3e1225d829332" 5512348
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "a2bce24b80a0b1917a117e39611c6d7447cf4bcb350f791e33c6b4cc0aeeb327" 6280407
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "bdba872860ac9a7f4e417b1f8a4bfca78bc935750a5c7d91c9218ddfcdc2e912" 5480164
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "8157a2409964683f25ae6fafb042494a80506ab7e2537de7abedd06f5bc6e8b7" 6694285
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "3bb218c4309627b4fa98c74c6e431f57deb7350cabdd282c4a8ac9c12e798085" 5574441
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "0fb2ee4ce5455d9c1a916d0b7ad9b36d4174458d75c58d0a95f7b387baea4f60" 5319881
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "d76023083709ba5004ec270c836523fe9965be2715debfa547d6780d0bc61744" 5012468
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "846fb17fab88e42037e9451918571ede137dd8ea0ad32fe2a4d7afe52269fd2b" 7363210
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "50cedbfdfc546fb2186066712bb4f07a97b55a2c949389ae4afe3b3ecc27f7ee" 5757213
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "4c26d0aaba77dbf9290f3402b3fdbaa62ba0c30a27af72fb850950676d0eff86" 6622220
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "cdc65b45d30203e0eac7e93731bbe4b9087822dc0cb745b3e31872f695f9312d" 7545538
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "1d809c6e62de62dab2ab4d8a77910f156be2bd2bf625a954c34c9b36b551b56e" 6173958
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "6e46afb7f65bdf58199cfeb20e71602a8c006c5cd5df85d684154548d985adc5" 930715
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "dc4071756a1a018116f2a2bbcf1a1f1c1b9f78c5d70aecc6613799b4551b3a68" 5326113
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "de6dd06dd0933afb38b1e645260a21f8da2dce6f2e904137aa22904155204d8a" 3927510
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "e0adc7fde20c28d3601e98676c77aabc6a49e915b44797d82f225dcbf1c19e48" 12188023
fetch "umf/Choujin_Android16_UMF.zip" "umf/Choujin_Android16_UMF.zip" "dcb3c96846f5a49d155394a1a840bd679774dfb64c72aa92a234acfcbb2d3942" 1837118
fetch "umf/Choujin_Biohazard_UMF.zip" "umf/Choujin_Biohazard_UMF.zip" "9a60a953c7b581c44af50038bcc91953837a1cc23065768c29812259e64ed89a" 1322006
fetch "umf/Choujin_Bristol_UMF.zip" "umf/Choujin_Bristol_UMF.zip" "0afc79e6743f18e8b7928c4fd9c62f60eff02ad69cc2c1f995e0205354f7120e" 2861272
fetch "umf/Choujin_Daimaoh_UMF.zip" "umf/Choujin_Daimaoh_UMF.zip" "a259f2484b7d804521487c83a37780a99f0210cd721ed2cc521bfb88fb7002a2" 2180279
fetch "umf/Choujin_DrGero_UMF.zip" "umf/Choujin_DrGero_UMF.zip" "70c02a9787f8a55f4c926cba3de785882cb05d217f3fddba4f9f3a80baeaa693" 1822502
fetch "umf/Choujin_MrSatan_UMF.zip" "umf/Choujin_MrSatan_UMF.zip" "eca8e277358a04800e67dcc794b6702683cb2b08d26b8898d6353a07ac3e3969" 1862156
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "4fdc5494d317abf5f3880b9803039d7928ba6f529d0716a49b8c13126debac3e" 14835360
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "29b75b783317fa5f02de35b1270ae751e4b0989de41df795a6897c9686e81dfb" 10419270
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "44eb36eabe88fee7cf82663faf354a735f966a9af3d47211f24bef4d0fefd400" 2114359
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "fd4ca1537f1e30a68b0b229770ea7795147c8222b2798ecee358aee05c610b76" 6728532
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "7126447a5694b1b96f7a5c831af89b2c0785a6b2d43679cf31d37e2c3ad27a49" 8152102
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "a0ebe0ae9c9e978f24f1286c21978078975b4999a63aa5bb63d3e9012a065c0b" 3516595
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "54cf2db356ed9f44b91a32ac843ac8b80a153ca4d5ed25ede61924d532970652" 23054156
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "248b5da06eaa91d26b835c4733211dc90a3c292a3aecca700b65680f367252c6" 5928646
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "20dc181fa5a923a723210b0d73f6a920940d457c0baa27a8c0770b9423d521f4" 14147611
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "d02bbe3ab16b4d5ec21268a4b143d620f2e47ec8a0d8e49b04ee60da7b98c1ed" 4345998
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "a32d667dcea092754c555408ad8969c07d53a96fff14c04c6faeaa584aabe1e0" 10939831
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "d304b33c3279a9ce527ff79bfb23b6f4f1df5ae241c861da9b9d44c26257074c" 4608627
fetch "umf/Gohan_Beast_UMF.zip" "umf/Gohan_Beast_UMF.zip" "f979f549851f0a075b40922737d60b895eea9ef2dc21d8bc4b46184d1b2baf1c" 11943698
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "1cfba4d285ff758aae97abcc7070e2c4f04854ea6839b965da9d78cd5b48004c" 10120209
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "dfc613741eed127eb07e7aef75cdf2363ed3de80f096084d5bf8ca8d4995ed70" 11886780
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "2d96be4c779600ac73b81e4ea8515eba7acfe68ae1d12b9bf296d577ec221063" 7958556
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "6d9a85a9eeb4ee8f64eef3c17d1c66082f943b5b9b4d6bd882b350d683c62127" 8625074
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "f9dd5cda9ce6d7115abb571348accf9291762f9f9dcb50cbf32d69ba8fc4fad3" 7994353
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "c6a493336c2953a167d06c5f513e07c6f1be5b07e5c8a67d87683ec715453092" 8306672
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "baa3c8891c1d8bcaf0120f564c3794b8abe3c11219ee20495ada56bd1b211c42" 8434469
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "0a0703d8b344c54ed2694f3c114e928fde8c634d83f70b89c101ab68c82af182" 8593602
fetch "umf/Goku_SSJ4_UMF.zip" "umf/Goku_SSJ4_UMF.zip" "b07d52b6386032c53058919890cfcd7648fb0ac45af2017e90abfeb869aa77a3" 12424405
fetch "umf/Goku_SSJ4_Vision_UMF.zip" "umf/Goku_SSJ4_Vision_UMF.zip" "b303b33e0ab43ecdc8057c1a89ccf57d58c3cb4934f9105510de0ef670bd9b1d" 2123457
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "0a24b02c0dee7b83467df5ccf8c2e8228fc8448d12110ad70cdec10fb4f8e802" 7986114
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "6c126d01702810de6ba6b3a760ce49eb9e5f317b7c9ccc035fb245ca526b1362" 13283929
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "071453e52366794ea7661d1dbdd008682ab8db942d80be5c220f9f3598f7036b" 7651781
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "53695790d104c23c87f1d2d8def66cb87a0603ba249816d4589c166162352221" 6554873
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "c326a35cf7e036ec7bfced6b0de99d85394965abf25d6e21d991ade8ec61c893" 5246445
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "1afa4b91ba7de25125ea373d71b5056962e0cc130fdf1efad04766e590294336" 8067306
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "fab5a339391da958bfbf440830ecfc33b425455aee6af52bc880bb9e809e6dd2" 1013425
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "57a9882549e37d2095597721d79d96b62f1cf13322b6f59441d50041963ec47c" 5479564
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "a8513ebe9bbaadbe50aaacf29b2cda6a936ecb730fffc03211b83dd07c880baa" 4875097
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "0743f3f3f6cdb9b854f486e7328efec98fa782c196aca677db7f45f52e29899a" 13871689
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "cf69fb1534af5df60732380337f66aef23400d782cc500700a80b982e2aa41df" 7032500
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "2b297aa7dd833f21a960b96e604143aa16515d401d0490c84bd8051da4e295ef" 13204818
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "86b6ba618dcc5235cb4c39e4b70ce55f533b4f174c5240e7907fe0ba881629a4" 4318192
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "ecf5eb32e9dbf74121e7515d3a3f6d253d4fa0d8a773ab0c3040547052c92428" 10589300
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "0c938347cab8430284ea5ee5aa179b521933f6df336415537b3f85103cb04858" 9277965
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "03780e7911574634e594b5f493927a01ad4b257e140fe56fc4833c0de3f3f2e5" 11383284
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "a7a49cc7404195bc4e6ae033b11c98ea7738176aaecdc5936a6603495a430a58" 10801230
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "97c77cea460fcfbb0c32fc0d98546ece7c849cd7c9f25ba56148b5515d32b46b" 6626522
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "4e3ab86043a8c7b2a9db6a7936f0f2daaac5af84837ca2a7bd162ba64c51d514" 15901746
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "28fec1e4087192e43d8600c0bba99b9b55f8833f5104b37f65ba2cf7c293f4fa" 7662989
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "0a47648c5a5c824bc2d3485db8efbba81eec0f146e844196fead8ae035f1bb01" 8070718
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "10c7737a21fde2902e4b633fa0271ab4d7b1601c7d613cd6e23e66e650b54ec3" 7852753
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "903cafbcb46980b2db122a7efc26c2ce4c2f93014b45c3607fdfbed56a30b68f" 12986662
fetch "umf/MvC2_Iori_UMF.zip" "umf/MvC2_Iori_UMF.zip" "5bae9b19c0532405bdb23536ebed493fb828623a548e378539591480281510a7" 24915742
fetch "umf/MvC2_Sonson_UMF.zip" "umf/MvC2_Sonson_UMF.zip" "d7db8efab9b8dd88923d1b1b527cd1d2fb1223ac5c89362b3778579b9a6dfd31" 15350515
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "80fd5aa7bba4eaf4fe1fc84bfe483d56ebb58c87f803da4514524f219e915ee9" 3399139
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "9420e00637ffcf5f1f9397f3c55e6b50760010c1af95b42ec295796af09b229f" 8295150
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "c504bfd99a5b25f4c9952e5b3f1c4a2998fde733620f7980678b14086ae00b8f" 8284200
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "17e09f4c814422aead52b2b82f6f0982be30d4b3efc2acdd7848de744a181737" 13376999
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "a4ab8ed9fc958b1b4707353afcdbc2c82beeeac4965742af93956be9274ceb2b" 1624120
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "1489f5e5c6034d672220a0bba4bd528a44373490535d889f0374bf3f1a65eea9" 7941355
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "6a46f424d058af0c12171dd93edfb50e794968f04f7ea777de52a90a9aceeee4" 9254085
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "860c4dd1420882c9597cc5680180d96fdc5d8acf662f209a55c05804d531d548" 6131920
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "b2c535fe379060478d5e91a916800b2e746650cb0c7d6b191f3caad49f37301b" 10069255
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "a6344b7c5872f7675c97ec437dd971aac54d177e0c3e0f300720e347680ecc22" 9376950
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "f81949589899eb2bf0cdca12acac0f117b61e310b64aced4b49a7c47558eb244" 11398219
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "96a0d9749fa19fd995a67c0691490fa2e7d2f8e440d0aece3a8950a77aa770d9" 23429338
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "51d83b916feb3c9b74b27cd8d0ae89d50988f3252c3ffef11f67427630805ea6" 11965425
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "0bee41f222e4f2962602a42aa8faea8a711a8101907299a16f2757b835b3ccec" 8737923
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "3e0afab0ef0dd12b49fd67c305644343d8c2a7dc6ff6bef196500908255eba28" 7561265
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "8066700c48ed1acf6f9ed8093356c9cb7c1116c24a63943127545c49e3a74926" 9373625
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "cdf725fd33aa7d839c53227fe5e47aeed739b44ff515859bf784697221ce8e04" 2849256
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "b6b6d3123ceacf121b29201920db3e6aa1faaeae054ef64cd972f9be290df053" 11831506
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "11b47f9269b8889aa5b0421200d50d5f5646bff6ad8070055aef1ab7851ff2aa" 12559793
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "2ee52a96ede294c2dc72e7cd798c633b1dfcb7b3b745ac465bdb99fe26aec6ae" 17753305
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "0dc4db6c57210ae737cfd4400b3801ad19a93b376e1a126de2084d41a34e0a7b" 3369039
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "d23addaf47dd1f2d9c7736bf3ca11104dfab1c2da66e192f4ca87c4cd50e83d8" 5255149
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "f3a41a0a02a50d164f5a2912f3bf86597cbcd22b21ca491eca1c116cd4e922be" 10630634
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "d0ea03392e0002846381e31ab626c7d230923276ead6f4e5554ac121f9dbdf06" 12456888
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "0bc4d4eb384b23e9af48340dd59afb53ccae1a274a4c0df4c5d859894da31b6c" 7374332
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "d0911be751ea18778f24f1892d5f5a94345de33ac1fded07c4371888bc202cda" 10760703
fetch "umf/Vegeta_HD3_UMF.zip" "umf/Vegeta_HD3_UMF.zip" "f5c800e13ef4dbeffb5243b6bce287a78d17a32da6a9ee9f1a559a2118224854" 1342157
fetch "umf/Vegeta_HD_UMF.zip" "umf/Vegeta_HD_UMF.zip" "fed6757c1e397497fc958ea0b5c2122b0f65b254302928478772dc08934d6f2a" 859197
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "24cbb28a429e7eef0ca0a52aae52796e7c81bc114fad221ec1817f2ba831823b" 11262534
fetch "umf/Vegeta_SSJ4_UMF.zip" "umf/Vegeta_SSJ4_UMF.zip" "29be50b024841553ad6048ce0f2e153e1eb3b764b1e845ffef258b7d2e6b554e" 1347298
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "ab8f7a7140263575f73fd7e9f8c439245e7bf596e7b80767800d0dd419dbb0c3" 29390237
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "88961257f2f94a8c3766874eaf01ab4d77b1f3123ef193a47cdf809951846d51" 643006
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "a14b3d6d4a8fd187be5d5ef25991ef35eac38dc8da52abee2e0e31cdd5a66fd0" 7393058
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "4e586f004eef8f30006c5f4ea4f214cef4f637e7203f6b5b8b2003060e910f7f" 4746554
echo "pronto: 159 zips verificados em $out"
