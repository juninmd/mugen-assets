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
fetch "umf/Aquaman_UMF.zip" "umf/Aquaman_UMF.zip" "407f22c1d85df1e277ee9ec2a955e960d086612310c9e73afbd8b189224fa772" 3174835
fetch "umf/bane_UMF.zip" "umf/bane_UMF.zip" "7bd407a752434f06328e97f479079b4e745c820cd6d9c7486edb33a4a19a8d42" 11579788
fetch "umf/Batman_Rebirth_UMF.zip" "umf/Batman_Rebirth_UMF.zip" "a4ae77bc62b60c4e2237e5d3fd1e8ffbb1200a26f83a0e21d22d0e9da0ad006b" 4197750
fetch "umf/blackadam_UMF.zip" "umf/blackadam_UMF.zip" "3511ee8c269f819dae66b04fd2fad654b65345de523c3fec6493f462dae88882" 9459370
fetch "umf/BlackPanther_UMF.zip" "umf/BlackPanther_UMF.zip" "6ca8c774cd7fdcc865c06adf0c06c78f9c7f6512471723ee4d911890feeec8b7" 3552205
fetch "umf/BlackWidow_UMF.zip" "umf/BlackWidow_UMF.zip" "512084a1c70ac188b28c15728d35e181818903daab438d2852f87ff310b41adb" 3446929
fetch "umf/Bruno_UMF.zip" "umf/Bruno_UMF.zip" "110b1b0173dcff8e048f1f492231b9187479e60d8efb9093bad9390bfa45331f" 12310475
fetch "umf/Buckus_Asura_UMF.zip" "umf/Buckus_Asura_UMF.zip" "180493c264fe2fe7ab7af6aa1f1bcbff4c250ae9e5051502e98852cb888e812b" 11513189
fetch "umf/Buckus_Axel_UMF.zip" "umf/Buckus_Axel_UMF.zip" "71e5587d9dd7d4e7c932da5aa638e666390dfc851ec7c8ae81cacd371e122f15" 6910590
fetch "umf/Buckus_CapAmerica_UMF.zip" "umf/Buckus_CapAmerica_UMF.zip" "e89bfe7c0785f006064129aed8f55f3527fcdbd84a1f15a2d25cc8a21c4e0544" 8622118
fetch "umf/Buckus_Cyclops_UMF.zip" "umf/Buckus_Cyclops_UMF.zip" "f210ffefb6c6e9de3af0f84235b4385584ee912df263dee169eaa05bc34f70e0" 6282317
fetch "umf/Buckus_Dudley_UMF.zip" "umf/Buckus_Dudley_UMF.zip" "15da27e7523398550edddbba9b28984997cd437e7ea78f6c6f6a9528cccf942c" 5766036
fetch "umf/Buckus_Eins_UMF.zip" "umf/Buckus_Eins_UMF.zip" "22977568050355ca220bd50da00b6f56deadc3e1c92b90bfbffcd419a3193580" 5512371
fetch "umf/Buckus_Gambit_UMF.zip" "umf/Buckus_Gambit_UMF.zip" "27eaf2f5db8aec4c00e365265ff3aac8ed5147502b5ac03e7182d0fd2363b7ab" 6280698
fetch "umf/Buckus_Ghostkick_UMF.zip" "umf/Buckus_Ghostkick_UMF.zip" "5374462d4fdbb709580ed2506bc1c6094a989c81dec04e68ccd1bceea3bcf8fd" 5480239
fetch "umf/Buckus_Haggar_UMF.zip" "umf/Buckus_Haggar_UMF.zip" "3255d6c26421ba0ee3a392c54f96d3e6f67b91e9af2fa0f5de83f700abacf28e" 6694435
fetch "umf/Buckus_Marrow_UMF.zip" "umf/Buckus_Marrow_UMF.zip" "3e94ac7ce90084c7bd0404e499f0d5762d1f83db839b0a3849b64fa68fcf0aec" 5574585
fetch "umf/Buckus_Ortega_UMF.zip" "umf/Buckus_Ortega_UMF.zip" "312075e404e4b7a8657300fe43c55847c23675d1893f99b5fbe7909b02a95786" 5320034
fetch "umf/Buckus_Scorp_UMF.zip" "umf/Buckus_Scorp_UMF.zip" "a62375319d2c3d84d11249a6eab02344b8cd7c3d0cd7e060c1a91b057a305f14" 5012559
fetch "umf/Buckus_Sean_UMF.zip" "umf/Buckus_Sean_UMF.zip" "02a1c0440bcac6001314adb40c51e4a9ec9483018b717c656872c885354fa3c8" 7363363
fetch "umf/Buckus_Tiger_UMF.zip" "umf/Buckus_Tiger_UMF.zip" "32b499b3feac7af3dcb6daba0b8dcf13ccc3d7542d955d13a5c4ee62f27ca145" 5757399
fetch "umf/Buckus_Yang_UMF.zip" "umf/Buckus_Yang_UMF.zip" "7393700b7df0842693398c6ec9b5fa6cb4ecfc44bbbc0160f01c7015a02c46d2" 6622382
fetch "umf/Buckus_Yun_UMF.zip" "umf/Buckus_Yun_UMF.zip" "bcaa43a49bd788552942339002cfe4d726fee3f0f08a8612ed4e61fe90a47619" 7545724
fetch "umf/Byakuren_UMF.zip" "umf/Byakuren_UMF.zip" "e459436e9b78168714268d50ea0cb09144841f40f0271c949af286ec96958141" 6173825
fetch "umf/Cabure_UMF.zip" "umf/Cabure_UMF.zip" "f5bfeb9966921e59d6fa396c3d0d1542694d7660ca73c9751d7ce511d458de60" 930640
fetch "umf/CaptainAmerica_UMF.zip" "umf/CaptainAmerica_UMF.zip" "f17b3a1e14528eb565c1951bd8994522a9efa261fb9474b2a5e95f871e808723" 5326345
fetch "umf/Carnage_UMF.zip" "umf/Carnage_UMF.zip" "535705d05e6e1bfafd46d02759010eb16274054923dfe60b7128f754a8050b49" 3927750
fetch "umf/Cell_Perfect_Form_UMF.zip" "umf/Cell_Perfect_Form_UMF.zip" "47eeecb02247e8a4bea15ca7a5636433ba80dcd46c4b1bc842b74ffd98ead41a" 12188138
fetch "umf/Choujin_Android16_UMF.zip" "umf/Choujin_Android16_UMF.zip" "499447c1229e316950706e2304d727d8bc26ffdd58c0889c09ee78c2eab65262" 1837244
fetch "umf/Choujin_Biohazard_UMF.zip" "umf/Choujin_Biohazard_UMF.zip" "7ad52107531765a709e762a428040963332ae28d2b682de6279b2de3a0864124" 1323172
fetch "umf/Choujin_Bristol_UMF.zip" "umf/Choujin_Bristol_UMF.zip" "f0f17ed1f5518a19e448a1a36e4c7ea7f9a382d670ebe7735631cfbc54bd78e5" 2861335
fetch "umf/Choujin_Daimaoh_UMF.zip" "umf/Choujin_Daimaoh_UMF.zip" "0c71be3c5960eacb46eebca02268be41fb1dc1158f7d61f6048a07f5b310c9fc" 2180457
fetch "umf/Choujin_DrGero_UMF.zip" "umf/Choujin_DrGero_UMF.zip" "b43ac879e1eee1b636c679d191d6b6328c530b754942eba11fba85cef6d10bd9" 1822612
fetch "umf/Choujin_MrSatan_UMF.zip" "umf/Choujin_MrSatan_UMF.zip" "ca4b851b52dfba8b021fb60acc125a81a4bd9f46ba4a3d823c6b537b9d526f7f" 1862318
fetch "umf/Cyclops_UMF.zip" "umf/Cyclops_UMF.zip" "a0e0c9456dc38ea4b25b155ff8a5e7b3d40f20ea856cbcb06f61714c90d3186d" 14835490
fetch "umf/Daichi_UMF.zip" "umf/Daichi_UMF.zip" "e5d372b08a0cc630c4ff3bea6446e99f176ba83638cab41a80936d4d05af86ca" 9808218
fetch "umf/Darkseid_UMF.zip" "umf/Darkseid_UMF.zip" "61b4ee3b4dcb1a49611a0e1b28abcf426bd030566ac5c41478de4c750a322632" 2114589
fetch "umf/Deadpool_UMF.zip" "umf/Deadpool_UMF.zip" "421b3da06473eafb606af129a2d0ff45da989031791b363582fd2c2dcbcfe5f9" 6728651
fetch "umf/Deidara_UMF.zip" "umf/Deidara_UMF.zip" "78d1b81b85103105f1dc365afb9893ed00f2f133323d6dfe411afade3074931b" 8152289
fetch "umf/Doctor_Doom_UMF.zip" "umf/Doctor_Doom_UMF.zip" "b66497ac449a3a5a2f999b81ac3116d71b881124a2d16d47fa8f093e12fb7dcc" 3516829
fetch "umf/DoctorStrange_UMF.zip" "umf/DoctorStrange_UMF.zip" "d0f3ebd6080022fe867740d2c37dc6295c2b0e4c144292611a50fb8275a3da72" 23054359
fetch "umf/doomsday_UMF.zip" "umf/doomsday_UMF.zip" "375c256f446d62559fdfa0203e6c0176fe7a2686ea0768c803ce922c319602be" 5929542
fetch "umf/Freezer_4_Form_UMF.zip" "umf/Freezer_4_Form_UMF.zip" "498d4abb00f261882d994f63b218126932291adc24676fe90c719a454bb3eaf4" 14147796
fetch "umf/Future_Trunks_UMF.zip" "umf/Future_Trunks_UMF.zip" "7706334870c773b1e250a6f287d141ebea1ad50b3c98312e47c026ede4f1c231" 4346225
fetch "umf/Garan_UMF.zip" "umf/Garan_UMF.zip" "d11077a15f300790a8c1eb9dd7f169d12325b9cc9e506e7e98cae35c5731be21" 10281872
fetch "umf/Ghost_Rider_UMF.zip" "umf/Ghost_Rider_UMF.zip" "5619a5b4a8298bcb0b8093a7755f21e60b6c4436d1a6454a96313c811956468d" 4608814
fetch "umf/Gohan_Teen_SS2_UMF.zip" "umf/Gohan_Teen_SS2_UMF.zip" "a45dba60c8bce855772231a91f9cd0dd5c0270f50ba43f72d891354e47594258" 10120322
fetch "umf/Gohan_Ultimate_UMF.zip" "umf/Gohan_Ultimate_UMF.zip" "205425a094c86a8d08e77b3772cb3466938e9b44fc009577aed5b9ee3ec3fdae" 11886932
fetch "umf/Goku_Base_UMF.zip" "umf/Goku_Base_UMF.zip" "82f7b2d12607055374f75c917885cca1ef386850f982afe0b32476f84959ee9d" 9856263
fetch "umf/Goku_Blue_UMF.zip" "umf/Goku_Blue_UMF.zip" "5c3277b4180523dbbdc6026128953ef64ab9ecbc942c0af51b04bd066fc20407" 9771976
fetch "umf/Goku_God_UMF.zip" "umf/Goku_God_UMF.zip" "5200d9775ae2b897a63d528181568cd795ad13a01920a46c759d005d55df71fb" 9174537
fetch "umf/Goku_SS2_UMF.zip" "umf/Goku_SS2_UMF.zip" "a610745adc77b2b879de5247612ef36beff44e93ebdd00be077d3615dc6fdce9" 10133641
fetch "umf/Goku_SS3_UMF.zip" "umf/Goku_SS3_UMF.zip" "e083c23057a99799f766826e949fce19cdb15f38bb89e2325f5fe46265a84ffb" 10519250
fetch "umf/Goku_SS_UMF.zip" "umf/Goku_SS_UMF.zip" "d685be0f0b3aecd55d997e8aafa83ac0ecddd82b83f03303277f49fa5d087dde" 10498439
fetch "umf/Goku_SSJ4_UMF.zip" "umf/Goku_SSJ4_UMF.zip" "0490dc92feecc8c67356d7df3633c1f53b12aabcbe42230f6b0a5567a5422ca4" 12424931
fetch "umf/Goku_SSJ4_Vision_UMF.zip" "umf/Goku_SSJ4_Vision_UMF.zip" "3ada0341fbd3ebd7a587e6c02cfafa2cbe039a1efa062a9fbf7c580854919d1c" 570585
fetch "umf/Goku_UI_UMF.zip" "umf/Goku_UI_UMF.zip" "52dc7a14a6cd60bbd8aabc9e858ff0959efcbab980b8bfce198ce56a08f21d11" 9166310
fetch "umf/GreenArrow_G_UMF.zip" "umf/GreenArrow_G_UMF.zip" "9e536e745e48ce4730efd6802384d3f4dd850512a91afddb3414e90453792dc5" 13284187
fetch "umf/Haruki_UMF.zip" "umf/Haruki_UMF.zip" "2330fa5a8878e9572f67afdfbb96cdaef90e98c606fc0dcbba347abec1d4e281" 7154769
fetch "umf/Hashirama_UMF.zip" "umf/Hashirama_UMF.zip" "351d2df447394b63c25c65f6c8bbee0a8753210d9e95894e4feeed3203af2252" 6555081
fetch "umf/Hawkeye_UMF.zip" "umf/Hawkeye_UMF.zip" "2feb34e3a56c355adfd11f57962d23d043914c7f104571272208904add4b4482" 5246689
fetch "umf/Hiruzen_UMF.zip" "umf/Hiruzen_UMF.zip" "0eeb057fc55b25edb6350a46161d2b71819e3952a429df5ee947a8f248bf1fe2" 8067496
fetch "umf/Ichigo3D_UMF.zip" "umf/Ichigo3D_UMF.zip" "6f66fc95b19961592ff99631f8f3f2ba3fcbdcefcec7df79f8b744977cde280f" 1006141
fetch "umf/IncredibleHulk_UMF.zip" "umf/IncredibleHulk_UMF.zip" "e4fd664c8bc6f3d6adec676a78c3ba5a7d42288e9e1babe0e9ae722ebd2ecc19" 5479908
fetch "umf/Ironman_UMF.zip" "umf/Ironman_UMF.zip" "2b52ba8ae37242ec0073e44741c126cb7cd1e542083b46cff89cfec24f8ef64c" 4875119
fetch "umf/Itachi_UMF.zip" "umf/Itachi_UMF.zip" "5ce355c5aff8186efd2da442b1c794a2d978b1cf2cf4a844c4710108fa1a7cf5" 13871887
fetch "umf/Jin_UMF.zip" "umf/Jin_UMF.zip" "2ba39a4c8c99b92106a0fb1441e936153570dcba034ed03cff25394f5035f390" 6608899
fetch "umf/Jiraiya_UMF.zip" "umf/Jiraiya_UMF.zip" "882108b897746216b32c511d742b3351dcfa5d6e4833aa75e43671aa0f191abb" 13205041
fetch "umf/JohnStewartwil_UMF.zip" "umf/JohnStewartwil_UMF.zip" "4ef43aa2754b795d7ec3052f78bd9f85914adca82226dc8480a8bdcd4e5403b5" 4318482
fetch "umf/Kaito_UMF.zip" "umf/Kaito_UMF.zip" "cbcd3400d04429496e189c01dc91bc1e8c9f3a80d3798a2013678bd1821d06ae" 9957910
fetch "umf/Kaname_UMF.zip" "umf/Kaname_UMF.zip" "4a4012246f2bfa670e604bedcf1fd263019f237356e8cf2c3c43ae3ed4f26449" 8812638
fetch "umf/Kid_Buu_UMF.zip" "umf/Kid_Buu_UMF.zip" "cdf19341b4afbff0e34a741ec870173784df03950d9f93223379639a663ace67" 11383467
fetch "umf/Krilin_UMF.zip" "umf/Krilin_UMF.zip" "eee130056fb78ad88433625e07d955c9c9679c77f7e3d61c3f9566997689421a" 10801452
fetch "umf/Lian_UMF.zip" "umf/Lian_UMF.zip" "6059ed88c4977c14479c708c1fbe8d1ec89565d758728ccb0b46dc0b0f9cd6dd" 6166026
fetch "umf/Madara_Revived_UMF.zip" "umf/Madara_Revived_UMF.zip" "922b0f34dc96291d423f242e0a5195b358999d3b7c27f65a9db2350f4d1b8a10" 15901701
fetch "umf/Magneto_UMF.zip" "umf/Magneto_UMF.zip" "94c65b615b5707b7cb10d94e97365f82759de7ff587c880c9430468c66def9cc" 7663368
fetch "umf/Marlow_UMF.zip" "umf/Marlow_UMF.zip" "a790c2f3588cb205d45b66fc0d7ff44c180fccd338aa829e2c4ca1fa2eca9aa9" 7412037
fetch "umf/Minato_UMF.zip" "umf/Minato_UMF.zip" "2f2ffb15c69d37dc8a87528d4a495bdbae508a17cb1f44e0f51a0020406736f5" 7852977
fetch "umf/MvC2_Cyborg_UMF.zip" "umf/MvC2_Cyborg_UMF.zip" "211fad5600811b7980ae97c37248142bd24b38d7862cd2087e40de7dc196abf5" 12986927
fetch "umf/MvC2_Iori_UMF.zip" "umf/MvC2_Iori_UMF.zip" "41eed260564edf86876420bcf914653f58467b060991d67900521469468ecf2e" 24915928
fetch "umf/MvC2_Sonson_UMF.zip" "umf/MvC2_Sonson_UMF.zip" "1d33ad2d24e1c1e61edb58f488da3ffe4fc5408673434c9999040155d57fe2db" 15350835
fetch "umf/MvC_DeathstrokeEO_UMF.zip" "umf/MvC_DeathstrokeEO_UMF.zip" "3ee4e23d3c59f8ee3f991a32f18d3c4bc2f13af999e2e791ad033879dad58b97" 3399378
fetch "umf/MvC_Harley_Quinn_UMF.zip" "umf/MvC_Harley_Quinn_UMF.zip" "78b0d377e3741e41f901983b6ce7d2cc807fe188371e4309a2daf7f8bb3eba7e" 8295374
fetch "umf/Naruto_Sennin_UMF.zip" "umf/Naruto_Sennin_UMF.zip" "dae864c1c71c3d59272338edda633d1a44aa4f5fce39f74b8d5156d7e0b9704e" 8284280
fetch "umf/Naruto_Start_UMF.zip" "umf/Naruto_Start_UMF.zip" "7b12e0edb2f5c1b19140cc40e89dc9a023e4d004fdd226730df7a173cb3c9bc8" 13377194
fetch "umf/Nightwing_MvC_UMF.zip" "umf/Nightwing_MvC_UMF.zip" "c2c5b62296b46c07d34de69e4ff914424120f67782029479c6da3d9a824f62f2" 1624443
fetch "umf/NPC_Brute_UMF.zip" "umf/NPC_Brute_UMF.zip" "0215eaf539ae21cf268793b1ce50f722c9538a5b44b0da6b0a53e9bd1fe54400" 2709301
fetch "umf/NPC_Colossus_UMF.zip" "umf/NPC_Colossus_UMF.zip" "ae236920878cb4dce7cf6eab749310c0a805e8376b4ddec2c83d5163abea188b" 3174013
fetch "umf/NPC_Phantom_UMF.zip" "umf/NPC_Phantom_UMF.zip" "345fa911ce8688364ff08bdc5e1fa9eb8d0d401a269cf54e9bbaaf775e5215f3" 2358286
fetch "umf/NPC_Razor_UMF.zip" "umf/NPC_Razor_UMF.zip" "de00b244b7f560740a2531f3fc107ddf0a538c00944f718b4d441eaeb3206cfb" 2380379
fetch "umf/NPC_Spitfire_UMF.zip" "umf/NPC_Spitfire_UMF.zip" "d3ae8a31e6b2642fad5983a3961202c5b61b5079daf383c35d8917139bb11fe5" 2624172
fetch "umf/Obito_UMF.zip" "umf/Obito_UMF.zip" "83e5325d1e42e13bbda02bde205b91829289d5973db400bae87f6fcdc484a77c" 7941541
fetch "umf/Oboro_UMF.zip" "umf/Oboro_UMF.zip" "e05046bfec08358ca2c6c7cb9a192a6d02a78b686b6abae42be05ac6c4cbf693" 7699831
fetch "umf/Orochimaru_UMF.zip" "umf/Orochimaru_UMF.zip" "a926986b5b0236e6476b5842926c2110098f9d6b6073b26dfe625732b3c0aec2" 6132019
fetch "umf/Pain_UMF.zip" "umf/Pain_UMF.zip" "a02f8af60cb03a830493158f2fda085c671570bdfe30e6cc8bef3196ce365781" 10069467
fetch "umf/Piccolo_UMF.zip" "umf/Piccolo_UMF.zip" "8342b84e6f4f1e742ba203d4587ab639ab2de14f23b44dcf36f6ba216bc3e799" 9377165
fetch "umf/Sasuke_Akatsuki_UMF.zip" "umf/Sasuke_Akatsuki_UMF.zip" "835c30120e40981757ae7a067cb577ba5bbfbcd35b0e659a64a6cd5eeef0ec89" 11398417
fetch "umf/Shazam_G_UMF.zip" "umf/Shazam_G_UMF.zip" "6f7a7736dcd615a10737c3b40a9be370fcc997fed1070a4c515fa5db22489e86" 23429712
fetch "umf/Shion_UMF.zip" "umf/Shion_UMF.zip" "53c29059e8cd42fd780d6058740ba3d2f9b780f6a179a60bd114dbc5e6430156" 11193890
fetch "umf/Silver_surfer_UMF.zip" "umf/Silver_surfer_UMF.zip" "c6b876556f1c689e9eb406eaf9af605d1f593adcc9e2fec43d3bac2b35a12e1f" 8738168
fetch "umf/Spiderman_UMF.zip" "umf/Spiderman_UMF.zip" "8b40e70c9982b03c44d1b9c4342955993e96b37c1f39756b8174ccdad19624fc" 7561309
fetch "umf/Storm_UMF.zip" "umf/Storm_UMF.zip" "e60ef8418eecff0fb10427352a2005f756151a7ab3d102ae7ad192724493f166" 9373923
fetch "umf/Supergirl_UMF.zip" "umf/Supergirl_UMF.zip" "c3160ddedc505f40201185c2b58e750dec58c2194464d5067ccf38da1298ccdf" 2849484
fetch "umf/Suzume_UMF.zip" "umf/Suzume_UMF.zip" "d008b812b1f20915d1ac306b4296ac26acc8b0dc692a35b481e8fe836aacde8e" 11193060
fetch "umf/Sylene_UMF.zip" "umf/Sylene_UMF.zip" "d1f52197465c77645b363fc1c3892967c47dc7f7c211ed716befdf649e82c5b9" 11849588
fetch "umf/Thanos_UMF.zip" "umf/Thanos_UMF.zip" "42e4b54e2aae260002f6bb8cf4f50045772e809d2e7f8877162d0c91b479feb1" 17753470
fetch "umf/The_Joker_UMF.zip" "umf/The_Joker_UMF.zip" "dc97425ff3bc876179ea114bfd55f58c50240a3e539f33219ef6fb7578c5265b" 3369318
fetch "umf/TheFlashnew52_UMF.zip" "umf/TheFlashnew52_UMF.zip" "cae0fd612bb51032f9919c22f9c737b6115d43633afca282b2c0dd1bde580897" 5255272
fetch "umf/Tobirama_UMF.zip" "umf/Tobirama_UMF.zip" "149c52e388d62697bc1a729f7b5bbe65ac78ad115b6b3dc6e7f7e70d33e9dbb6" 10630876
fetch "umf/Trunks_Future_SS_UMF.zip" "umf/Trunks_Future_SS_UMF.zip" "3416201b5c7a062d15d6a1e3968314c4c9c9e3f0afc564bda99837739e00bd2e" 12457179
fetch "umf/Tsunade_UMF.zip" "umf/Tsunade_UMF.zip" "f5f975cb7316642d9fe70cd80b1601ae132082db950a4332fbff5c16e99de725" 7374632
fetch "umf/Valdric_UMF.zip" "umf/Valdric_UMF.zip" "1e6d8cdf33717f735b7e1229837934626fe38fb3633cab77fc80c8dd5c5319fa" 9934525
fetch "umf/Vegeta_HD3_UMF.zip" "umf/Vegeta_HD3_UMF.zip" "2590c2f9bf5b82c957bb1ab2855e789fdbccce5a1b93782b500718c5d9c42db3" 1327269
fetch "umf/Vegeta_HD_UMF.zip" "umf/Vegeta_HD_UMF.zip" "923ce3eb6fe21af2242b93a015cff1158b103ab2092b0bce70df8e35eb2387a8" 815940
fetch "umf/Vegeta_Majin_UMF.zip" "umf/Vegeta_Majin_UMF.zip" "5a5d354d9984609cae122d326d5fd82dd98abba711fc92b4c9e430941f5eb9c8" 11262820
fetch "umf/Vegeta_SSJ4_UMF.zip" "umf/Vegeta_SSJ4_UMF.zip" "aa07adf13d39aca9e355217123823c2acf8b3393c81c8d7a8ef45a7226a13bd7" 1347326
fetch "umf/Venom_UMF.zip" "umf/Venom_UMF.zip" "dc22f2101fb281e9a6a0f9ac8bea700829e80852f7aee9c17dd077b0c312cd42" 29390569
fetch "umf/Vespera_UMF.zip" "umf/Vespera_UMF.zip" "eca375757bc63ffcb742c48945f34f4d48558d047c7f24c56596daa642951bec" 642915
fetch "umf/Volta_UMF.zip" "umf/Volta_UMF.zip" "fedf0bc711797b1e81a3436bbdfe391c215f00ce27b6c5242b09b68cf12d2740" 6778034
fetch "umf/Wolverine_UMF.zip" "umf/Wolverine_UMF.zip" "2c99feb09e9c3054d0eda3f7f04e38d2a5b2e823034d23b5e003c7c574e42bf5" 4746898
echo "pronto: 158 zips verificados em $out"
