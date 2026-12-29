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
fetch "umf/Akio_UMF.zip" "umf/Akio_UMF.zip" "d7c3ad8af852a41613a7e8a329bef6770ca86d830fd051cff02589bbf49db366" 8297589
fetch "umf/Alvor_UMF.zip" "umf/Alvor_UMF.zip" "9a21ef1e9162d9a6e285abdc1b888bc3584e60e997498432f0d8d0058c61d25c" 646423
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "f5c959143355c4f18b5a7da3fecc06c68fe81b9fa7de536a2ea583f2ab4cabc1" 3174808
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "a17aad059e3581d3e78d93089371f731f4ddde1a0f1ab04271b4f2e8c8cbc4dd" 11579571
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "9b2ea0e6454a81d349ff914a4b73975cdc5911d75cc0a13ef76a124a6c054d9c" 4197523
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "077020d0de6b592b2b04ec0b7cb6531da363b351da66e61b34ea727a8ee63a9d" 9459140
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "1a9a700bb6928f6d6d543997c6033c4323cdd9c97ee9d7ce452a67fff13d2bc1" 3552041
fetch "umf/BlackWidow_UMF.zip" "umf/BlackWidow_UMF.zip" "9a36bb31f377cefec512b3f433dfc97a81e4a0f096244c0688c4626479316e41" 3446884
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "110b1b0173dcff8e048f1f492231b9187479e60d8efb9093bad9390bfa45331f" 12310475
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "7fe82d289b09103c01b16522553d888cc5dfbf6305d0f72988deaf0d6a7f4394" 11513156
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "68c5e203640f3cbb8d9617765b17883dd9ea70d103af7d50b096beeb685a154a" 6910512
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "62699d63cd820cde05bf3e595289a618ebe450bfef0c4ab23ed47e26bbfc807c" 8621979
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "29fbc09c296d536c167fbb47ee390aa430041658bdcdd588af2fae120ca36b11" 6282173
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "1ef3990a061cf54124bc273812eaf3e26444d407700dca770f390166f905ffe5" 5765923
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "3507c513e85aad4b00f0e2c8c1c763e7724ab59fa475aeb2e2cb1e07771cc807" 5512340
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "8d58b9564a32367f370055c51c73f5bb31e71a52661edb7b1094138e8138d2ff" 6280399
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "e7b5863c30a0eefa93105e24c3d364933f6d04013cb743b116c28e60bb802d04" 5480155
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "05aed903804c5bd508c412a371e2978a011752a1c5831ecce4964d63db9b6041" 6694266
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "ceeaec1e025d60d49f2705c78d305e2489b2fbb515fb966c7e59ec1bbf31bdc8" 5574434
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "37cbd22714807170a35603e8f57ba22d31b0bc278e990e545d2a6759f4a233b0" 5319874
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "9555e0641e14496df6578857a01e4e080385a62e9ce5890597472bd65eab7a9e" 5012461
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "f5cd44416b6cbf68b6ce0f7736e285202b07df68051d7cd42c1beae5ed410152" 7363205
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "19d80091b462c8c5e48ea0c2ed553f1be097a7860c05d6e5003312597f1981ba" 5757195
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "9903eb99dc262385659dbef5d7660009c151d52173247a9315b0699a8273e45c" 6622216
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "ef1f20fe6a55771d764afb15dfef0b1c94fbfc2d297191941bf1600dceabe278" 7545530
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "e459436e9b78168714268d50ea0cb09144841f40f0271c949af286ec96958141" 6173825
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "f5bfeb9966921e59d6fa396c3d0d1542694d7660ca73c9751d7ce511d458de60" 930640
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "7c40f7a51e053c4101e6a4a332a5821a8960a8abe6300e3dcdee06ce5557b689" 5326104
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "d45f04ebc6931757f6cc7b97b7d15206451b773a14fa8debf51682003c1f86c5" 3927502
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "29694c48d654e9e5e46e9c428f13a3b319bd92879943c03f63cde282d92c7fea" 12188021
fetch "umf/Choujin_Android16_UMF.zip" "umf/Choujin_Android16_UMF.zip" "35fb19945f2bc6a9a18896833b401bae6ac7a9c70e5b63f5fdb684c21487f1b5" 1837105
fetch "umf/Choujin_Biohazard_UMF.zip" "umf/Choujin_Biohazard_UMF.zip" "cbd536677f6d64c50655fc4fab7f1ef39a66e4619994f7b70cf950332f4c5214" 1323014
fetch "umf/Choujin_Bristol_UMF.zip" "umf/Choujin_Bristol_UMF.zip" "00b847c0feb9d1c18f39caaae3a60f2363a990e8a7dfc54f76c351fcedd64ced" 2861266
fetch "umf/Choujin_Daimaoh_UMF.zip" "umf/Choujin_Daimaoh_UMF.zip" "0dc9260ef1f42ab3e71ccdab1c5cbbeae89a24fc2edd3ce37866bbd90152da03" 2180268
fetch "umf/Choujin_DrGero_UMF.zip" "umf/Choujin_DrGero_UMF.zip" "bda6773c67592f5d5b70ff42ec9e6c3b5b6ee43bba522c535f176866ca90ef5c" 1822499
fetch "umf/Choujin_MrSatan_UMF.zip" "umf/Choujin_MrSatan_UMF.zip" "665e874574dfe313f351baf7ad99e8dfbf37a0a4af123811c58bd30a2019f6ee" 1862153
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "cd6372174019f50e65faa8fc1ef45a126acc591a8ef1c37fd7ea793b5c9ef4be" 14835353
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "e5d372b08a0cc630c4ff3bea6446e99f176ba83638cab41a80936d4d05af86ca" 9808218
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "34dceb8c8544a096791720cd74341adfe6c9e0b4a7e40561eaeb0cceb50dd799" 2114211
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "1eb6d2ab3583848b33699d322b5a4195f007c3ac5fee95cc576d3c67c9a09909" 6728519
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "fca3fb57359fb91cbb665ac4014b5f56c3e9771a9ceba5d36f27bb52a41cd0e2" 8152096
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "da431a3c2a5ca8a9fabae778e0d33d96d727fcde7c8dcfa0051b6f8baa9c72eb" 3516585
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "4936a27d5adb94580f603bfc6071f99f514e61664cd265a1992b1fcc9f477b2b" 23054153
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "ea53a2ad55404afbdeeecd45ddd8be9c7e356d1505a9c1a3babc8bc561b19d58" 5928623
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "ff1396c3ce7af913d9ded08b43e1561e62b0073a210cec3202352137065f3840" 14147591
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "75d55130b720e7db628ebb196186c62b92cc33d4f45611307013b4f0d5096b67" 4345990
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "d11077a15f300790a8c1eb9dd7f169d12325b9cc9e506e7e98cae35c5731be21" 10281872
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "3f4ae4f1fb12d00172a660c2bb5779a7efc453f53211238cb8b113899cc4a767" 4608621
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "9e53d766e8bcdd6d4c94c8dcfa4463478397f1276db8fd4fe80855cb3a99c750" 10120202
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "7bb8ae58801c65a88322f50e7f0dfd9982667827b7b9d9daca4640439d8f6f1c" 11886771
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "2d96be4c779600ac73b81e4ea8515eba7acfe68ae1d12b9bf296d577ec221063" 7958556
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "6d9a85a9eeb4ee8f64eef3c17d1c66082f943b5b9b4d6bd882b350d683c62127" 8625074
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "f9dd5cda9ce6d7115abb571348accf9291762f9f9dcb50cbf32d69ba8fc4fad3" 7994353
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "c6a493336c2953a167d06c5f513e07c6f1be5b07e5c8a67d87683ec715453092" 8306672
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "baa3c8891c1d8bcaf0120f564c3794b8abe3c11219ee20495ada56bd1b211c42" 8434469
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "0a0703d8b344c54ed2694f3c114e928fde8c634d83f70b89c101ab68c82af182" 8593602
fetch "umf/Goku_SSJ4_UMF.zip" "umf/Goku_SSJ4_UMF.zip" "b07d52b6386032c53058919890cfcd7648fb0ac45af2017e90abfeb869aa77a3" 12424405
fetch "umf/Goku_SSJ4_Vision_UMF.zip" "umf/Goku_SSJ4_Vision_UMF.zip" "610e3e92a4e3c3b7e41a512fd64f2a6a919150debcd0f24980d2fb3187dbca88" 2090984
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "0a24b02c0dee7b83467df5ccf8c2e8228fc8448d12110ad70cdec10fb4f8e802" 7986114
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "97657a37ec43695643bc7ccc6a87dd1145a6847ecc7627de6eaa973dda0e311d" 13283922
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "2330fa5a8878e9572f67afdfbb96cdaef90e98c606fc0dcbba347abec1d4e281" 7154769
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "1179cee1c1d9e4fff5e77e0fd6de58d9d62f3abb3b1afa795eaacc92040b976c" 6554864
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "89a3401e429d73ff441b3595aedd361a7c70821b086107e9bfc7996dbfee75e3" 5246438
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "fe7c18ae6fe8a18770d7874e8a737b67a7ac7191ddf0966e2b87f38ec7148809" 8067290
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "6f66fc95b19961592ff99631f8f3f2ba3fcbdcefcec7df79f8b744977cde280f" 1006141
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "2855160725b1d3457d7078e3233d026f8f73e0fd06ae9c97a666c2e4fbe26392" 5479549
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "56a4c61c071c6f72087b4140ba10f4781354328dd131fd65901590749afc0349" 4874920
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "4326fecb3619c8627fa327d69125b8fecf13832e0769a62e44a1351eb73a54a0" 13871683
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "2ba39a4c8c99b92106a0fb1441e936153570dcba034ed03cff25394f5035f390" 6608899
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "6940307a29a248cab65b2ed6543cd8b2cdb7a227dc0cf7847c79c3fda2174326" 13204809
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "8c2b465744d13bce29b979e94d435a45abd0ab83dbac51e71f3237b26ac34e1e" 4318188
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "cbcd3400d04429496e189c01dc91bc1e8c9f3a80d3798a2013678bd1821d06ae" 9957910
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "4a4012246f2bfa670e604bedcf1fd263019f237356e8cf2c3c43ae3ed4f26449" 8812638
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "63481c4c589312e42bac137f5567a4d6ed93ed29aad008a616cedf64028d1993" 11383263
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "f82314a6dff2bcfbba8f4f63381b93798e180c6e1a047729ed5bfbe61e08eceb" 10801216
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "6059ed88c4977c14479c708c1fbe8d1ec89565d758728ccb0b46dc0b0f9cd6dd" 6166026
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "9d68e7d453d2415984c9fd489e3328673ba34abeea4b748c187e4f08700eefe1" 15901539
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "9104f4cfe931588c65dd4086d8b035fe2a94c935e55c9ecf0feadd87c09efabd" 7662983
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "a790c2f3588cb205d45b66fc0d7ff44c180fccd338aa829e2c4ca1fa2eca9aa9" 7412037
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "5f739c1da08d31791f9784246ea2b7dabae201722e0b3d9ec3789234ab8b78e5" 7852750
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "052bfa821eb50a6ae4fe3f3bd7c2e74b84ea2f2b5ce93ec2665effcf685086ab" 12986654
fetch "umf/MvC2_Iori_UMF.zip" "umf/MvC2_Iori_UMF.zip" "5fab76cb42d8b68e39015b6d330069dfd607c424141267b198fcb2fd6bbdcf5b" 24915737
fetch "umf/MvC2_Sonson_UMF.zip" "umf/MvC2_Sonson_UMF.zip" "f2985a8c26d0c68f055ba39812839f3337135d66cc37066c72499df976ba7e40" 15350498
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "21772b0d5177e596f1da2e04687cd2a917f834f66ab3d9f4a0b0e2b3a8c73293" 3399131
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "07291b3164977825a208a1a1259640d4c7cde9fe9c72e7d5f9f940ae5b08f8cc" 8295134
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "705fbd08ea3b38cd4d9ffcbc2ea0f71f1bfab4ce4726584d1ba97fbb204263b4" 8284030
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "1c94c60cd6bdd5be863909763d04726fcdb6878942028e660e5fb7d4556c3990" 13376993
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "97a388c822ae477a131ac7d5fbe3f0341276019adf303010f9300514c80c17fe" 1624113
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "b40e8735ff14fabe192904902d58f573c0abb016db3e750cea9eda644d543836" 7941346
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "e05046bfec08358ca2c6c7cb9a192a6d02a78b686b6abae42be05ac6c4cbf693" 7699831
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "de457ae2b3812c1641e8c4f51609d052d84c0d00705ccec4c415804763b7fb69" 6131916
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "53bff63deaee333f17564f2d8cc8fbe56ffacc72d54e6036aeff95a501acec58" 10069248
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "5073481a83b3729830ed0f0a701a663f5847208c37dcce2905370f9f389d817a" 9376936
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "890a071948ebaf66d9a1a72009f06fb64859e881ad197f8f644373afa2e4bac8" 11398212
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "66744215a437368ac62f15ed48e0db573522738e2c255744ce1e9fe1ad8aa63e" 23429329
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "53c29059e8cd42fd780d6058740ba3d2f9b780f6a179a60bd114dbc5e6430156" 11193890
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "906d1c3048892786c16d1dec63a978bc3cfa3a93627dee510b99575aabbfc31b" 8737899
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "12e1e2325b17e71cd58c819d0fbb4d4867624751de0d8de4fa51caa0c4cb562b" 7561093
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "45f9faf2c8ec410cce6f0a20c358d444cd8072d1ad5a632a83283b32bca869c6" 9373622
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "49658d610801c127d4891c652a42ce071a30fa3066f28cb179ea5a41597c464a" 2849246
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "d008b812b1f20915d1ac306b4296ac26acc8b0dc692a35b481e8fe836aacde8e" 11193060
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "d1f52197465c77645b363fc1c3892967c47dc7f7c211ed716befdf649e82c5b9" 11849588
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "7799f1255b7bc21c499a2fb25dfa0b4d652c4641fed122ef86b892843bf977b2" 17753124
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "f0a50fb130cc10d2222c060926d388a7b473b53872f0f77b7376b4ba1a3a0981" 3369032
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "3f5b80f358fc7004246e5fff862528c25b45329f97b09c2c03617d2c25db2091" 5254988
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "4d1b228f67af46b35085f3e4e89c43cb9cc200ea09ba1a63d8e231bfd52cb4ab" 10630627
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "e28d6c2742b49f6485f57fbf91ac2c4fe58190b10342b46395404a0a852ae73f" 12456884
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "cf08c726d526fdc69b5a39a89f6944e8e996201eeeb74cd8283b0fb4e42fece0" 7374325
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "1e6d8cdf33717f735b7e1229837934626fe38fb3633cab77fc80c8dd5c5319fa" 9934525
fetch "umf/Vegeta_HD3_UMF.zip" "umf/Vegeta_HD3_UMF.zip" "9d3834e79ea7715738d904d4dd084587084ecbd87fbcb20bb771520fa9babfc8" 1327288
fetch "umf/Vegeta_HD_UMF.zip" "umf/Vegeta_HD_UMF.zip" "3ffe3ca66995ee239e5548cc1b5cf2149ef1e3783cbc3fd5d996e489420862fd" 815811
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "ebc72a842826d031b36433a0502d75351bd0e69120ea24a363cc52828fdd1e98" 11262530
fetch "umf/Vegeta_SSJ4_UMF.zip" "umf/Vegeta_SSJ4_UMF.zip" "cf3956c8d94491e25817a0df8a04fa4d34826d25eca822cd936345bf23a70fef" 1347142
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "e58abd68405a751eb7bcc2d71f9627acc7c811c6cd93ab704ce8eced190f4bf3" 29390222
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "eca375757bc63ffcb742c48945f34f4d48558d047c7f24c56596daa642951bec" 642915
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "fedf0bc711797b1e81a3436bbdfe391c215f00ce27b6c5242b09b68cf12d2740" 6778034
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "df66e169e73937f25da65cf69c963e42849122f2c28ca54a6136fa4f60d34580" 4746537
echo "pronto: 158 zips verificados em $out"
