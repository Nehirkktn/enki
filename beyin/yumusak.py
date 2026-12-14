class YumusakEklem:
    def __init__(self, baslangic, max_hiz):
        self.aci = baslangic    # derece
        self.max_hiz = max_hiz  # derece / saniye

    def guncelle(self, hedef, dt):
        # 1) hedefle şu anki açı arasındaki farkı bul
        # 2) bu adımda en fazla max_hiz * dt kadar gidilebilir
        # 3) farkı bu sınırla kırp (hem + hem - yön için)
        # 4) self.aci'ye ekle ve döndür
        fark = hedef - self.aci
        sinir = self.max_hiz * dt
        adim = max(-sinir, min(sinir, fark))
        self.aci = self.aci + adim
        return self.aci


if __name__ == "__main__":
    e = YumusakEklem(90, 60)
    for _ in range(8):
        print(e.guncelle(120, 0.1))
