from __future__ import annotations

import io
import math
import struct
import wave

from flask import Flask, Response, jsonify, redirect, render_template, request, url_for

from app.store import BeatBazaarStore


def _demo_wav_uret(bpm: int, notalar: tuple[float, ...], sure: float = 3.0) -> bytes:
    """Harici ses dosyası olmadan demo beat önizlemesi üretir."""
    ornek_hizi = 11025
    toplam_ornek = int(ornek_hizi * sure)
    vurus = 60.0 / bpm
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(ornek_hizi)
        kareler = bytearray()
        for i in range(toplam_ornek):
            t = i / ornek_hizi
            adim = int(t / vurus)
            ic = t % vurus
            f = notalar[adim % len(notalar)]
            kick = math.exp(-ic * 15.0) * math.sin(2 * math.pi * 65.0 * ic) if adim % 2 == 0 else 0.0
            pad = 0.28 * math.sin(2 * math.pi * f * t)
            deger = max(-0.9, min(0.9, 0.5 * kick + pad))
            kareler.extend(struct.pack("<h", int(deger * 15000)))
        wav.writeframes(bytes(kareler))
    return buf.getvalue()


DEMO_SESLER = {
    "lofi_demo.wav": _demo_wav_uret(90, (220.0, 261.6, 196.0, 246.9)),
    "boombap_demo.wav": _demo_wav_uret(96, (196.0, 220.0, 174.6, 196.0)),
    "drill_demo.wav": _demo_wav_uret(144, (138.6, 155.6, 123.5, 138.6)),
}


def _opsiyonel_int(deger: str | None) -> int | None:
    if deger is None or not deger.strip():
        return None
    try:
        return int(deger.strip())
    except ValueError as exc:
        raise ValueError("BPM filtresi tam sayı olmalıdır.") from exc


def create_app(demo_veri: bool = True) -> Flask:
    app = Flask(__name__, template_folder="templates")
    store = BeatBazaarStore()
    if demo_veri:
        store.ornek_veri_yukle()
    app.config["STORE"] = store

    @app.get("/static/<dosya_adi>")
    def demo_ses(dosya_adi: str) -> Response:
        veri = DEMO_SESLER.get(dosya_adi)
        if veri is None:
            return Response("Ses dosyası bulunamadı.", status=404, mimetype="text/plain")
        return Response(veri, mimetype="audio/wav")

    @app.get("/")
    def anasayfa() -> str:
        sorgu = request.args.get("q", "")
        tur = request.args.get("tur", "")
        siralama = request.args.get("siralama", "yeni")
        hata = request.args.get("hata", "")
        bilgi = request.args.get("bilgi", "")
        secili_ilan_id = request.args.get("ilan", "")
        secili_uretici_id = request.args.get("uretici", "urt-1")

        try:
            min_bpm = _opsiyonel_int(request.args.get("min_bpm"))
            max_bpm = _opsiyonel_int(request.args.get("max_bpm"))
            ilanlar = store.ilanlari_ara(sorgu, tur, min_bpm, max_bpm, siralama)
        except ValueError as exc:
            hata = str(exc)
            min_bpm = None
            max_bpm = None
            ilanlar = store.ilanlari_ara()

        secili_ilan = store.ilanlar.get(secili_ilan_id) if secili_ilan_id else (ilanlar[0] if ilanlar else None)
        if secili_uretici_id not in store.ureticiler and store.ureticiler:
            secili_uretici_id = next(iter(store.ureticiler))
        talepler = store.uretici_talepleri(secili_uretici_id) if secili_uretici_id in store.ureticiler else []

        return render_template(
            "index.html",
            ilanlar=ilanlar,
            secili_ilan=secili_ilan,
            ureticiler=store.ureticiler,
            secili_uretici_id=secili_uretici_id,
            talepler=talepler,
            turler=store.turler(),
            sorgu=sorgu,
            tur=tur,
            min_bpm="" if min_bpm is None else min_bpm,
            max_bpm="" if max_bpm is None else max_bpm,
            siralama=siralama,
            hata=hata,
            bilgi=bilgi,
        )

    @app.post("/ilan-ekle")
    def ilan_ekle_form() -> Response:
        try:
            bpm = int(request.form.get("bpm", "").strip())
            ilan = store.ilan_ekle(
                uretici_id=request.form.get("uretici_id", "urt-1"),
                baslik=request.form.get("baslik", ""),
                tur=request.form.get("tur", ""),
                bpm=bpm,
                gosterim_fiyati=request.form.get("gosterim_fiyati", ""),
                onizleme_url=request.form.get("onizleme_url") or None,
            )
            return redirect(url_for("anasayfa", ilan=ilan.ilan_id, bilgi="İlan eklendi."))
        except (ValueError, TypeError, KeyError) as exc:
            return redirect(url_for("anasayfa", hata=str(exc)))

    @app.post("/ilan/<ilan_id>/talep")
    def talep_gonder_form(ilan_id: str) -> Response:
        try:
            store.talep_gonder(
                ilan_id=ilan_id,
                ziyaretci_id=request.form.get("ziyaretci_id", "ziy-1"),
                mesaj=request.form.get("mesaj", ""),
            )
            return redirect(url_for("anasayfa", ilan=ilan_id, bilgi="İlgi talebiniz üreticiye iletildi."))
        except (ValueError, KeyError) as exc:
            return redirect(url_for("anasayfa", ilan=ilan_id, hata=str(exc)))

    @app.post("/talep/<talep_id>/goruntule")
    def talep_goruntule_form(talep_id: str) -> Response:
        uretici_id = request.form.get("uretici_id", "urt-1")
        try:
            store.talep_goruntule(talep_id, uretici_id)
            return redirect(url_for("anasayfa", uretici=uretici_id, bilgi="Talep görüntülendi olarak işaretlendi."))
        except (KeyError, PermissionError) as exc:
            return redirect(url_for("anasayfa", uretici=uretici_id, hata=str(exc)))

    @app.get("/api/ilanlar")
    def api_ilanlar() -> tuple[Response, int]:
        try:
            min_bpm = _opsiyonel_int(request.args.get("min_bpm"))
            max_bpm = _opsiyonel_int(request.args.get("max_bpm"))
            ilanlar = store.ilanlari_ara(
                sorgu=request.args.get("q", ""),
                tur=request.args.get("tur", ""),
                min_bpm=min_bpm,
                max_bpm=max_bpm,
                siralama=request.args.get("siralama", "yeni"),
            )
        except ValueError as exc:
            return jsonify({"hata": str(exc)}), 400
        return jsonify(
            [
                {
                    "ilan_id": i.ilan_id,
                    "uretici_id": i.uretici_id,
                    "baslik": i.baslik,
                    "tur": i.tur,
                    "bpm": i.bpm,
                    "gosterim_fiyati": str(i.gosterim_fiyati),
                    "onizleme_url": i.onizleme_url,
                }
                for i in ilanlar
            ]
        ), 200

    @app.post("/api/ilanlar")
    def api_ilan_ekle() -> tuple[Response, int]:
        veri = request.get_json(silent=True) or {}
        try:
            ilan = store.ilan_ekle(
                uretici_id=veri.get("uretici_id", ""),
                baslik=veri.get("baslik", ""),
                tur=veri.get("tur", ""),
                bpm=veri.get("bpm"),
                gosterim_fiyati=veri.get("gosterim_fiyati", ""),
                onizleme_url=veri.get("onizleme_url"),
            )
        except (ValueError, TypeError, KeyError) as exc:
            return jsonify({"hata": str(exc)}), 400
        return jsonify({"ilan_id": ilan.ilan_id, "baslik": ilan.baslik}), 201

    @app.post("/api/talepler")
    def api_talep_ekle() -> tuple[Response, int]:
        veri = request.get_json(silent=True) or {}
        try:
            talep = store.talep_gonder(
                ilan_id=veri.get("ilan_id", ""),
                ziyaretci_id=veri.get("ziyaretci_id", "ziy-1"),
                mesaj=veri.get("mesaj", ""),
            )
        except (ValueError, KeyError) as exc:
            return jsonify({"hata": str(exc)}), 400
        return jsonify({"talep_id": talep.talep_id, "durum": talep.durum}), 201

    @app.get("/api/talepler/<uretici_id>")
    def api_uretici_talepleri(uretici_id: str) -> tuple[Response, int]:
        try:
            talepler = store.uretici_talepleri(uretici_id)
        except KeyError as exc:
            return jsonify({"hata": str(exc)}), 404
        return jsonify(
            [
                {
                    "talep_id": t.talep_id,
                    "ilan_id": t.ilan_id,
                    "ziyaretci_id": t.ziyaretci_id,
                    "mesaj": t.mesaj,
                    "durum": t.durum,
                }
                for t in talepler
            ]
        ), 200

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
