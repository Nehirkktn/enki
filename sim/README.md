# Enki — fiziksel gövde simülasyonu (MuJoCo)

Enki'nin ahtapot-örümcek gövdesi, gerçek parçalar alınmadan önce burada tasarlanıp test ediliyor.

| Dosya | Ne |
|---|---|
| `enki_ahtapot.py` + `ahtapot.xml` + `yurume.py` | 4 bacaklı Enki: sürünme yürüyüşü, statik denge, uyku/uyanma, el sallama, boştayken dokunaç kıvırma |
| `dokunac_deney.py` + `dokunac.xml` + `dokunac_kontrol.py` | Tek dokunaç: iki kablo ile kıvrılma, jamming ile sertleşme, ayarlanabilir tutuş kuvveti |
| `kure.xml`, `kanca.xml`, `tekerlek.xml`, `enki_sur.py` | Elenen erken denemeler (küre, kanca bacak, dengeleyen tekerlekli bacak) |

```bash
source ~/sim-venv/bin/activate      # pip install mujoco
mjpython enki_ahtapot.py            # ok tuşları: sür · Enter: uyu/uyan · Page Up: el salla
mjpython dokunac_deney.py           # ↑↓: kıvrıl · Enter: sert/yumuşak · Page Up: yük · Page Down: güç
```

Öğrenilenler: iki kabloyla co-contraction çok omurlu bir kolu sertleştirmez (S şeklinde sarkar), sertlik için jamming gerekir; kilitleme şekli zorlamamalı yoksa nesneyi sıkar; bacak kalkmadan önce gövde karşı tarafa kaymalı.
