from __future__ import annotations

from decimal import Decimal

from app.models import Ilan, IlgiTalebi, Uretici, Ziyaretci, tr_kucuk


class BeatBazaarStore:
    """Oturum belleğinde ilanları, üreticileri ve ilgi taleplerini tutar."""

    def __init__(self) -> None:
        self.ureticiler: dict[str, Uretici] = {}
        self.ziyaretciler: dict[str, Ziyaretci] = {}
        self.ilanlar: dict[str, Ilan] = {}
        self.talepler: dict[str, IlgiTalebi] = {}
        self._ilan_sayac = 0
        self._talep_sayac = 0

    def ornek_veri_yukle(self) -> None:
        self.uretici_ekle("urt-1", "Kuzey Beats")
        self.uretici_ekle("urt-2", "Marmara LoFi")
        self.ziyaretci_ekle("ziy-1", "Misafir Oturum")

        self.ilan_ekle(
            uretici_id="urt-1",
            baslik="İstanbul Gece Lo-Fi",
            tur="Lo-Fi",
            bpm=90,
            gosterim_fiyati=Decimal(450),
            onizleme_url="/static/lofi_demo.wav",
        )
        self.ilan_ekle(
            uretici_id="urt-1",
            baslik="Kadıköy Trap Taslak",
            tur="Trap",
            bpm=140,
            gosterim_fiyati=Decimal(750),
            onizleme_url=None,
        )
        self.ilan_ekle(
            uretici_id="urt-2",
            baslik="Boğaz Boom-Bap",
            tur="Hip-Hop",
            bpm=96,
            gosterim_fiyati=Decimal(520),
            onizleme_url="/static/boombap_demo.wav",
        )
        self.ilan_ekle(
            uretici_id="urt-2",
            baslik="Anadolu Drill Loop",
            tur="Drill",
            bpm=144,
            gosterim_fiyati=Decimal(680),
            onizleme_url="/static/drill_demo.wav",
        )

    def uretici_ekle(self, uretici_id: str, gorunen_ad: str) -> Uretici:
        uretici = Uretici(uretici_id=uretici_id, gorunen_ad=gorunen_ad)
        uretici.dogrula()
        self.ureticiler[uretici.uretici_id] = uretici
        return uretici

    def ziyaretci_ekle(self, ziyaretci_id: str, oturum_etiketi: str) -> Ziyaretci:
        ziyaretci = Ziyaretci(ziyaretci_id=ziyaretci_id, oturum_etiketi=oturum_etiketi)
        ziyaretci.dogrula()
        self.ziyaretciler[ziyaretci.ziyaretci_id] = ziyaretci
        return ziyaretci

    def ilan_ekle(
        self,
        uretici_id: str,
        baslik: str,
        tur: str,
        bpm: int,
        gosterim_fiyati: Decimal | float | str,
        onizleme_url: str | None = None,
    ) -> Ilan:
        if uretici_id not in self.ureticiler:
            raise KeyError("Üretici bulunamadı.")
        self._ilan_sayac += 1
        ilan = Ilan(
            ilan_id=f"iln-{self._ilan_sayac}",
            uretici_id=uretici_id,
            baslik=baslik,
            tur=tur,
            bpm=bpm,
            gosterim_fiyati=Decimal(str(gosterim_fiyati)),
            onizleme_url=onizleme_url,
        )
        ilan.dogrula()
        self.ilanlar[ilan.ilan_id] = ilan
        return ilan

    def ilan_getir(self, ilan_id: str) -> Ilan:
        if ilan_id not in self.ilanlar:
            raise KeyError("İlan bulunamadı.")
        return self.ilanlar[ilan_id]

    def ilanlari_ara(
        self,
        sorgu: str = "",
        tur: str = "",
        min_bpm: int | None = None,
        max_bpm: int | None = None,
        siralama: str = "yeni",
    ) -> list[Ilan]:
        if min_bpm is not None and max_bpm is not None and min_bpm > max_bpm:
            raise ValueError("En düşük BPM, en yüksek BPM değerinden büyük olamaz.")

        temiz_sorgu = tr_kucuk(sorgu.strip())
        temiz_tur = tr_kucuk(tur.strip())
        sonuclar: list[Ilan] = []

        for ilan in self.ilanlar.values():
            uretici = self.ureticiler[ilan.uretici_id]
            if temiz_sorgu:
                aranan = f"{tr_kucuk(ilan.baslik)} {tr_kucuk(ilan.tur)} {tr_kucuk(uretici.gorunen_ad)}"
                if temiz_sorgu not in aranan:
                    continue
            if temiz_tur and tr_kucuk(ilan.tur) != temiz_tur:
                continue
            if min_bpm is not None and ilan.bpm < min_bpm:
                continue
            if max_bpm is not None and ilan.bpm > max_bpm:
                continue
            sonuclar.append(ilan)

        if siralama == "fiyat_artan":
            sonuclar.sort(key=lambda x: x.gosterim_fiyati)
        elif siralama == "fiyat_azalan":
            sonuclar.sort(key=lambda x: x.gosterim_fiyati, reverse=True)
        elif siralama == "bpm_artan":
            sonuclar.sort(key=lambda x: x.bpm)
        else:
            sonuclar.reverse()
        return sonuclar

    def talep_gonder(self, ilan_id: str, ziyaretci_id: str, mesaj: str) -> IlgiTalebi:
        if ilan_id not in self.ilanlar:
            raise KeyError("İlan bulunamadı.")
        if ziyaretci_id not in self.ziyaretciler:
            self.ziyaretci_ekle(ziyaretci_id, ziyaretci_id)

        self._talep_sayac += 1
        talep = IlgiTalebi(
            talep_id=f"tlp-{self._talep_sayac}",
            ilan_id=ilan_id,
            ziyaretci_id=ziyaretci_id,
            mesaj=mesaj,
        )
        talep.dogrula()
        self.talepler[talep.talep_id] = talep
        return talep

    def uretici_talepleri(self, uretici_id: str) -> list[IlgiTalebi]:
        if uretici_id not in self.ureticiler:
            raise KeyError("Üretici bulunamadı.")
        sonuc = [
            talep
            for talep in self.talepler.values()
            if self.ilanlar[talep.ilan_id].uretici_id == uretici_id
        ]
        sonuc.reverse()
        return sonuc

    def talep_goruntule(self, talep_id: str, uretici_id: str) -> IlgiTalebi:
        if talep_id not in self.talepler:
            raise KeyError("Talep bulunamadı.")
        talep = self.talepler[talep_id]
        ilan = self.ilanlar[talep.ilan_id]
        if ilan.uretici_id != uretici_id:
            raise PermissionError("Bu talep başka bir üreticiye ait.")
        talep.goruntulendi_yap()
        return talep

    def turler(self) -> list[str]:
        return sorted({ilan.tur for ilan in self.ilanlar.values()})
