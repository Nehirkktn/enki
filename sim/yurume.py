import math, random, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from beyin.yumusak import YumusakEklem

R_HIP, Z_HIP, C, L1, L2 = 0.10, -0.02, 0.03, 0.09, 0.13
BACAKLAR = [("on_sol", 225), ("on_sag", 315), ("arka_sol", 135), ("arka_sag", 45)]
SIRA = {"on_sag": 0.0, "arka_sol": 0.25, "on_sol": 0.5, "arka_sag": 0.75}   # surunme yuruyusu
R_AYAK, YUKSEKLIK = 0.22, 0.13   # ayak yaricapi, govde merkezinin ayaga gore yuksekligi


def ik(px, py, pz, aci):
    """Govde cercevesindeki ayak hedefi -> (kalca, omuz, diz) acilari."""
    a = math.radians(aci)
    hx, hy = R_HIP * math.cos(a), R_HIP * math.sin(a)
    dx, dy = px - hx, py - hy
    # bacak cercevesine dondur
    lx = dx * math.cos(-a) - dy * math.sin(-a)
    ly = dx * math.sin(-a) + dy * math.cos(-a)
    q1 = math.atan2(ly, lx)
    r = math.hypot(lx, ly) - C
    h = Z_HIP - pz                      # kalcanin ne kadar altinda
    D, MAX = math.hypot(r, h), 0.95 * (L1 + L2)   # bacak tam gerilmesin
    if D > MAX:
        r, h = r * MAX / D, h * MAX / D
    D2 = r * r + h * h
    c3 = np.clip((D2 - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1)
    q3 = math.acos(c3)
    q2 = math.atan2(h, r) - math.atan2(L2 * math.sin(q3), L1 + L2 * math.cos(q3))
    return q1, q2, q3


UYKU = []  # bacaklar govdenin altina sarilmis poz
for ad, aci in BACAKLAR:
    UYKU += [0.0, 1.9, 2.6]
UYKU = np.array(UYKU)


class Yurume:
    def __init__(s, adim=0.06, periyot=2.0, kaldir=0.05, salinim=0.035):
        s.adim, s.T, s.kaldir, s.salinim = adim, periyot, kaldir, salinim
        s.hiz = 0.0      # -1..1 ileri/geri
        s.donus = 0.0    # -1..1 sol/sag
        s.faz = 0.0
        s.uyanik = 1.0   # 0 = uyuyor, 1 = ayakta
        s.uyu = False
        s.selam = 0.0    # >0 iken on sag bacak el sallar
        s.hareket = None # (bacak, kalan_sure, tur)  tur: 'salla' veya 'kivril'
        s.zaman = 0.0
        s.bosta = 0.0    # ne kadar suredir hareketsiz
        s.sonraki = 4.0
        s.egim = 0.0     # govdenin one egimi (radyan, IMU'dan). Burun yukari kalkiksa NEGATIF
        s.kayma = 0.0    # agirligi yokus yukari kaydirma miktari (metre)
        s.max_hiz = 6.0  # eklem hiz siniri (rad/s), MG996R ~7
        s.eklemler = None

    def ayak_hedefleri(s):
        hedef = {}
        sallanma = np.zeros(2)
        hareketli = abs(s.hiz) > 0.01 or abs(s.donus) > 0.01
        for ad, aci in BACAKLAR:
            a = math.radians(aci)
            nx, ny = R_AYAK * math.cos(a), R_AYAK * math.sin(a)
            if not hareketli:
                hedef[ad] = [nx, ny, -YUKSEKLIK]; continue
            f = (s.faz - SIRA[ad]) % 1.0
            if f < 0.25:                     # salinim (havada)
                u = f / 0.25
                k = -0.5 + u                 # -0.5 -> +0.5
                z = -YUKSEKLIK + s.kaldir * math.sin(math.pi * u)
            else:                             # basma (yerde)
                u = (f - 0.25) / 0.75
                k = 0.5 - u
                z = -YUKSEKLIK
            # govdeyi, kalkacak bacagin karsisina onceden kaydir (statik denge)
            g = ((s.faz - SIRA[ad] - 0.125 + 0.5) % 1.0) - 0.5
            if abs(g) < 0.3:
                yon = np.array([math.cos(a), math.sin(a)])
                sallanma += yon * s.salinim * math.cos(math.pi * g / 0.6) ** 2
            ileri = -s.adim * s.hiz * k      # -y = ileri
            dth = 0.35 * s.donus * k
            x = nx * math.cos(dth) - ny * math.sin(dth)
            y = nx * math.sin(dth) + ny * math.cos(dth) + ileri
            hedef[ad] = [x, y, z]
        if s.hareket:                            # bacak kalkacak: govdeyi karsi tarafa cek
            aci = dict(BACAKLAR)[s.hareket[0]]
            a = math.radians(aci)
            sallanma += np.array([math.cos(a), math.sin(a)]) * s.salinim * 1.3
        if not hareketli:                        # nefes: govde hafifce iner kalkar
            for ad in hedef:
                hedef[ad][2] -= 0.006 * math.sin(2 * math.pi * s.zaman / 3.5)
        for ad in hedef:
            hedef[ad][0] += sallanma[0]; hedef[ad][1] += sallanma[1] + s.kayma
            hedef[ad][2] += hedef[ad][1] * math.tan(s.egim)
        return hedef

    def agirlik_kaydir(s, dt):
        """GOREV (Nehir yazacak): yokus yukari cikarken agirligi one kaydir.

        Elindekiler:
          s.egim     -> govdenin egimi, radyan (IMU olcer). Burun YUKARI kalkiksa NEGATIF.
          YUKSEKLIK  -> govde merkezinin ayaklara gore yuksekligi (0.13 m)
          s.kayma    -> senin ayarlayacagin deger (metre). Ayaklar bu kadar geri kayar,
                        yani govde (agirlik) o kadar one gecer.
          dt         -> bir adimin suresi (0.002 s)

        Yapman gerekenler:
          1. Agirlik ne kadar one kaymali? Yan taraftan bak: govde h yuksekliginde,
             zemin theta kadar egik. Agirlik merkezini ayaklarin tam ustune getirmek
             icin gereken yatay kayma = h * tan(theta). (theta'nin isaretine dikkat!)
          2. Bu degeri -0.06 ile +0.06 metre arasinda sinirla (np.clip).
          3. s.kayma'yi bu hedefe birden degil YAVASCA yaklastir (0.5 saniyede).
             Ipucu: her adimda farkin kucuk bir kismini ekle -> (hedef - s.kayma) * dt / 0.5
             Yavas olmazsa rampanin tepesinde Enki one devrilir.

        Test:  python rampa_testi.py   ->  15, 20 ve 25 derecede "CIKTI" gormelisin.
        """
        hedef = -YUKSEKLIK * math.tan(s.egim)
        hedef = np.clip(hedef, -0.06, 0.06)
        s.kayma += (hedef - s.kayma) * dt / 0.5

    def adim_at(s, d, dt):
        s.agirlik_kaydir(dt)
        hareketli = abs(s.hiz) > 0.01 or abs(s.donus) > 0.01
        if hareketli and s.uyanik > 0.99:
            s.faz = (s.faz + dt / s.T) % 1.0
        hedef = s.ayak_hedefleri()
        q = []
        for ad, aci in BACAKLAR:
            q += list(ik(*hedef[ad], aci))
        q = np.array(q)
        s.zaman += dt
        hareketli = abs(s.hiz) > 0.01 or abs(s.donus) > 0.01
        if s.selam > 0 and not s.hareket:
            s.hareket = ("on_sag", s.selam, "salla"); s.selam = 0.0
        # bostayken ara sira bir dokunac kivrilir
        s.bosta = 0.0 if (hareketli or s.uyu) else s.bosta + dt
        if not s.hareket and s.bosta > s.sonraki:
            s.hareket = (random.choice([b for b, _ in BACAKLAR]), 2.8, "kivril")
            s.bosta, s.sonraki = 0.0, random.uniform(4, 8)
        if s.hareket:
            ad, kalan, tur = s.hareket
            kalan -= dt
            i = [b for b, _ in BACAKLAR].index(ad) * 3
            if hareketli or s.uyu or kalan <= 0:
                s.hareket = None
            else:
                s.hareket = (ad, kalan, tur)
                if 0.4 < kalan:                  # once govde kayar, sonra bacak kalkar
                    t = s.zaman
                    if tur == "salla":
                        q[i] = -0.4 * (1 if "sag" in ad else -1) + 0.35 * math.sin(12 * t)
                        q[i + 1], q[i + 2] = -0.6, 0.6
                    else:                        # dokunac gibi kivril, ac, kivril
                        q[i] = 0.25 * math.sin(2.5 * t)
                        q[i + 1] = -0.35
                        q[i + 2] = 1.6 + 0.9 * math.sin(4 * t)
        s.uyanik = np.clip(s.uyanik + (-dt if s.uyu else dt) / 1.5, 0, 1)
        w = 0.5 - 0.5 * math.cos(math.pi * s.uyanik)   # yumusak gecis
        hedef_q = w * q + (1 - w) * UYKU
        if s.eklemler is None:
            s.eklemler = [YumusakEklem(a, s.max_hiz) for a in hedef_q]
        d.ctrl[:] = [e.guncelle(a, dt) for e, a in zip(s.eklemler, hedef_q)]
