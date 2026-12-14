# Enki kararları

## 14 Aralık 2026
- Biçim: 4 bacaklı ahtapot-örümcek, 20–22 cm gövde.
- Servo: DS3218, 12 adet (bacak başına 3). Alt bacak 13 cm kalıyor (18 cm servoları sınırda çalıştırıyor).
- Kabuk: alt yarı 3D baskı, üst yarı füme akrilik küre. Ekran füme kubbenin arkasında, gözler süzülüyormuş gibi görünecek (deneme).
- Ayak ucu: değiştirilebilir uç, esnek bilekli yuva. Önce kauçuk top ve 30 mm pasif vantuz; pompalı vantuz 2. aşamada.
- Tutuş hedefi: 45° için ayak başına 10 N (simülasyon, 1,6 kg, 1.8 Nm).
- Tırmanma: 0–30° tutunmadan çıkıyor. 60° yüzeyde 40 N ile tırmanıyor ama tepedeki kenar çözülmedi. Duvar ve tavan 2. aşama.

## 14 Aralık: parçalar
- Servo: 14 x MG996R (12 eklem + 2 yedek). Her bacakta 3 eklem: kalça, omuz, diz.
- Servoları koruma: yavaş ve yumuşak hareket, karşı taraf yatağı, 6.0 V besleme, otururken güç kesme.
- Kontrol: ESP32-C3 + PCA9685 (16 kanal). Masa testi: 12 V 10 A adaptör + 10 A düşürücü, servolar bağlanmadan önce 6.0 V'a ayarlanacak.
- Güçlü servolar (TD-8120MG) tırmanma aşamasında, sadece omuz ve dizlere.

## Batarya (2026-12-14)
- Seçim: 3S 11.1V 2200 mAh LiPo + A3 Compact 2-3S şarj aleti + yanmaz LiPo çantası.
- Neden 3S: 12 V adaptöre yakın, aynı 10 A düşürücü (6.0 V) kullanılır.
- Zamanlama: kablosuz yürüme aşamasında alınacak; o zamana kadar 12 V adaptör.
- Not: 10 A düşürücü tepe akımlarda yetmezse ön/arka bacaklar için ikinci düşürücü.
