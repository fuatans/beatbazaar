from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

MIN_BPM = 40
MAX_BPM = 300
MAX_MESAJ_UZUNLUGU = 500
GECERLI_DURUMLAR = ("yeni", "goruntulendi")


def tr_kucuk(metin: str) -> str:
    """Türkçe I ve İ karakterlerini düzgün şekilde küçük harfe çevirir."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def gecerli_onizleme_url(url: str) -> bool:
    temiz = url.strip()
    if not temiz:
        return False
    kucuk = temiz.lower()
    return kucuk.startswith(("http://", "https://")) or temiz.startswith("/static/")


@dataclass
class Uretici:
    uretici_id: str
    gorunen_ad: str

    def dogrula(self) -> None:
        if not self.uretici_id.strip():
            raise ValueError("Üretici kimliği boş olamaz.")
        if not self.gorunen_ad.strip():
            raise ValueError("Üretici adı boş olamaz.")
        self.uretici_id = self.uretici_id.strip()
        self.gorunen_ad = self.gorunen_ad.strip()


@dataclass
class Ziyaretci:
    ziyaretci_id: str
    oturum_etiketi: str

    def dogrula(self) -> None:
        if not self.ziyaretci_id.strip():
            raise ValueError("Ziyaretçi kimliği boş olamaz.")
        if not self.oturum_etiketi.strip():
            raise ValueError("Oturum etiketi boş olamaz.")
        self.ziyaretci_id = self.ziyaretci_id.strip()
        self.oturum_etiketi = self.oturum_etiketi.strip()


@dataclass
class Ilan:
    ilan_id: str
    uretici_id: str
    baslik: str
    tur: str
    bpm: int
    gosterim_fiyati: Decimal
    onizleme_url: str | None = None

    def dogrula(self) -> None:
        if not self.ilan_id.strip():
            raise ValueError("İlan kimliği boş olamaz.")
        if not self.uretici_id.strip():
            raise ValueError("Üretici kimliği boş olamaz.")
        if not self.baslik.strip():
            raise ValueError("İlan başlığı boş olamaz.")
        if not self.tur.strip():
            raise ValueError("Müzik türü boş olamaz.")

        if isinstance(self.bpm, bool) or not isinstance(self.bpm, int):
            raise TypeError("BPM tam sayı olmalıdır.")
        if not (MIN_BPM <= self.bpm <= MAX_BPM):
            raise ValueError(f"BPM {MIN_BPM} ile {MAX_BPM} arasında olmalıdır.")

        try:
            fiyat = Decimal(str(self.gosterim_fiyati))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("Gösterim fiyatı geçerli bir sayı olmalıdır.") from exc
        if fiyat.is_nan() or fiyat.is_infinite() or fiyat < 0:
            raise ValueError("Gösterim fiyatı 0 veya daha büyük olmalıdır.")

        temiz_url = None
        if self.onizleme_url is not None and self.onizleme_url.strip():
            aday = self.onizleme_url.strip()
            if not gecerli_onizleme_url(aday):
                raise ValueError(
                    "Önizleme bağlantısı http://, https:// veya /static/ ile başlamalıdır."
                )
            temiz_url = aday

        self.ilan_id = self.ilan_id.strip()
        self.uretici_id = self.uretici_id.strip()
        self.baslik = self.baslik.strip()
        self.tur = self.tur.strip()
        self.gosterim_fiyati = fiyat.quantize(Decimal("0.01"))
        self.onizleme_url = temiz_url

    def onizleme_var_mi(self) -> bool:
        return self.onizleme_url is not None


@dataclass
class IlgiTalebi:
    talep_id: str
    ilan_id: str
    ziyaretci_id: str
    mesaj: str
    durum: str = "yeni"

    def dogrula(self) -> None:
        if not self.talep_id.strip():
            raise ValueError("Talep kimliği boş olamaz.")
        if not self.ilan_id.strip():
            raise ValueError("İlan kimliği boş olamaz.")
        if not self.ziyaretci_id.strip():
            raise ValueError("Ziyaretçi kimliği boş olamaz.")

        temiz_mesaj = self.mesaj.strip()
        if not (1 <= len(temiz_mesaj) <= MAX_MESAJ_UZUNLUGU):
            raise ValueError(
                f"İlgi talebi mesajı 1 ile {MAX_MESAJ_UZUNLUGU} karakter arasında olmalıdır."
            )
        if self.durum not in GECERLI_DURUMLAR:
            raise ValueError("Geçersiz talep durumu.")

        self.talep_id = self.talep_id.strip()
        self.ilan_id = self.ilan_id.strip()
        self.ziyaretci_id = self.ziyaretci_id.strip()
        self.mesaj = temiz_mesaj

    def goruntulendi_yap(self) -> None:
        self.durum = "goruntulendi"
