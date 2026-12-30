import time
from decimal import Decimal

import pytest

from app.main import create_app
from app.store import BeatBazaarStore


@pytest.fixture
def store():
    s = BeatBazaarStore()
    s.ornek_veri_yukle()
    return s


@pytest.fixture
def client():
    app = create_app(demo_veri=True)
    app.config["TESTING"] = True
    return app.test_client()


# TS-01: İlan doğrulama (Kara kutu - sınır değer analizi)
@pytest.mark.parametrize("bpm", [40, 120, 300])
def test_ts01_gecerli_bpm_sinirlari(store, bpm):
    ilan = store.ilan_ekle("urt-1", "Test Beat", "Trap", bpm, Decimal(0))
    assert ilan.bpm == bpm
    assert ilan.gosterim_fiyati == Decimal("0.00")


@pytest.mark.parametrize("bpm", [39, 301, 0, -10])
def test_ts01_gecersiz_bpm_reddi(store, bpm):
    with pytest.raises(ValueError, match="BPM"):
        store.ilan_ekle("urt-1", "Hatalı BPM", "Trap", bpm, Decimal(100))


def test_ts01_negatif_fiyat_ve_bool_bpm_reddi(store):
    with pytest.raises(ValueError, match="0 veya daha büyük"):
        store.ilan_ekle("urt-1", "Negatif Fiyat", "Lo-Fi", 90, Decimal("-0.01"))
    with pytest.raises(TypeError, match="tam sayı"):
        store.ilan_ekle("urt-1", "Bool BPM", "Lo-Fi", True, Decimal(100))


# TS-02: Arama, filtreleme ve Türkçe karakter eşleşmesi
@pytest.mark.parametrize("sorgu", ["istanbul", "İSTANBUL", "İstanbul"])
def test_ts02_turkce_arama_ve_siralama(store, sorgu):
    sonuclar = store.ilanlari_ara(sorgu=sorgu)
    assert len(sonuclar) == 1
    assert sonuclar[0].baslik == "İstanbul Gece Lo-Fi"


def test_ts02_bpm_aralik_ve_siralama(store):
    sonuclar = store.ilanlari_ara(min_bpm=90, max_bpm=100, siralama="fiyat_artan")
    assert [i.bpm for i in sonuclar] == [90, 96]
    with pytest.raises(ValueError, match="büyük olamaz"):
        store.ilanlari_ara(min_bpm=150, max_bpm=90)


# TS-03: Koşullu ses önizleme (Beyaz kutu dal testi)
def test_ts03_kosullu_ses_onizleme(client):
    sesli_sayfa = client.get("/?ilan=iln-1")
    sessiz_sayfa = client.get("/?ilan=iln-2")

    assert sesli_sayfa.status_code == 200
    assert b"<audio controls" in sesli_sayfa.data
    assert sessiz_sayfa.status_code == 200
    assert b"<audio controls" not in sessiz_sayfa.data
    assert client.get("/static/lofi_demo.wav").status_code == 200
    assert client.get("/static/yok.wav").status_code == 404


# TS-04: İlgi talebi mesaj uzunluğu doğrulaması (Eşdeğer bölümlendirme ve sınır değer)
@pytest.mark.parametrize("mesaj", ["a", "  Merhabalar, fiyat görüşebilir miyiz?  ", "x" * 500])
def test_ts04_gecerli_talep_mesajlari(store, mesaj):
    talep = store.talep_gonder("iln-1", "ziy-1", mesaj)
    assert talep.durum == "yeni"
    assert talep.mesaj == mesaj.strip()


@pytest.mark.parametrize("mesaj", ["", "   \t\n  ", "x" * 501])
def test_ts04_gecersiz_talep_mesajlari(store, mesaj):
    with pytest.raises(ValueError, match="1 ile 500"):
        store.talep_gonder("iln-1", "ziy-1", mesaj)


# TS-05: Üretici talep izolasyonu ve durum geçişi (Entegrasyon testi)
def test_ts05_uretici_talepleri_ve_durum_gecisi(store):
    talep = store.talep_gonder("iln-1", "ziy-1", "Bu beat için bilgi alabilir miyim?")
    assert len(store.uretici_talepleri("urt-1")) == 1
    assert len(store.uretici_talepleri("urt-2")) == 0

    with pytest.raises(PermissionError):
        store.talep_goruntule(talep.talep_id, "urt-2")

    guncel = store.talep_goruntule(talep.talep_id, "urt-1")
    assert guncel.durum == "goruntulendi"


# TS-06: Güvenlik (XSS kaçışı ve güvensiz önizleme bağlantısı engelleme)
def test_ts06_guvenlik_xss_ve_url_dogrulama(client):
    kotu_url = client.post(
        "/api/ilanlar",
        json={
            "uretici_id": "urt-1",
            "baslik": "Test",
            "tur": "Trap",
            "bpm": 120,
            "gosterim_fiyati": "300",
            "onizleme_url": "javascript:alert(1)",
        },
    )
    assert kotu_url.status_code == 400

    client.post(
        "/ilan/iln-1/talep",
        data={"ziyaretci_id": "ziy-1", "mesaj": "<script>alert('xss')</script>"},
        follow_redirects=True,
    )
    sayfa = client.get("/?uretici=urt-1").data.decode("utf-8")
    assert "<script>alert('xss')</script>" not in sayfa
    assert "&lt;script&gt;alert(&#39;xss&#39;)&lt;/script&gt;" in sayfa


# TS-07: Uçtan uca sistem akışı ve yerel yanıt süresi
def test_ts07_uctan_uca_akis_ve_yanit_suresi(client):
    ekle = client.post(
        "/ilan-ekle",
        data={
            "uretici_id": "urt-2",
            "baslik": "Moda Akşam Synth",
            "tur": "Synthwave",
            "bpm": "110",
            "gosterim_fiyati": "600",
            "onizleme_url": "/static/lofi_demo.wav",
        },
        follow_redirects=True,
    )
    assert ekle.status_code == 200
    assert "Moda Akşam Synth" in ekle.data.decode("utf-8")

    talep = client.post(
        "/api/talepler",
        json={"ilan_id": "iln-5", "ziyaretci_id": "ziy-2", "mesaj": "Lisans bilgisi alabilir miyim?"},
    )
    assert talep.status_code == 201

    liste = client.get("/api/talepler/urt-2")
    assert liste.status_code == 200
    assert len(liste.get_json()) == 1

    talep_id = liste.get_json()[0]["talep_id"]
    onay = client.post(
        f"/talep/{talep_id}/goruntule",
        data={"uretici_id": "urt-2"},
        follow_redirects=True,
    )
    assert onay.status_code == 200
    assert "goruntulendi" in onay.data.decode("utf-8")

    baslangic = time.perf_counter()
    for _ in range(50):
        assert client.get("/api/ilanlar").status_code == 200
    ort_ms = ((time.perf_counter() - baslangic) / 50) * 1000
    assert ort_ms < 200


def test_ts07_gecersiz_form_ve_api_istekleri(client):
    assert client.get("/api/ilanlar?min_bpm=abc").status_code == 400
    assert client.get("/api/talepler/olmayan").status_code == 404
    hatali_form = client.post(
        "/ilan-ekle",
        data={"uretici_id": "urt-1", "baslik": "", "tur": "Trap", "bpm": "120", "gosterim_fiyati": "100"},
        follow_redirects=True,
    )
    assert hatali_form.status_code == 200
    assert "boş olamaz" in hatali_form.data.decode("utf-8")
