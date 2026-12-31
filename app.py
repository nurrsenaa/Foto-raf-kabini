"""Foto Atölyesi: dijital fotoğraf kabini ve görsel format dönüştürücü.

Çalıştırmak için:  python app.py
"""
import io
import json
import os
import socket
import threading
import webbrowser
from pathlib import Path

from flask import Flask, Response, abort, jsonify, request, send_file, send_from_directory
from werkzeug.exceptions import HTTPException

from motor import donusturucu, kabin, yuz
from motor.goruntu import BICIMLER, EFEKTLER, GorselHatasi, ac, kaydet, kucult

KLASOR = Path(__file__).parent
PORT = int(os.environ.get("PORT", 5000))
TELEFON_PORTU = PORT + 443

app = Flask(__name__, static_folder=str(KLASOR / "statik"), static_url_path="/statik")
app.json.sort_keys = False  # listeler motordaki sırayla gelsin
app.config["MAX_CONTENT_LENGTH"] = 120 * 1024 * 1024  # tek istekte en fazla 120 MB
app.config["MAX_FORM_MEMORY_SIZE"] = 2 * 1024 * 1024


# ---------------------------------------------------------------- hatalar
@app.errorhandler(GorselHatasi)
def _gorsel_hatasi(h):
    return jsonify(hata=str(h)), 400


@app.errorhandler(413)
def _cok_buyuk(_):
    return jsonify(hata="Dosyalar toplam 120 MB'ı geçiyor. Daha az dosya seç."), 413


@app.errorhandler(Exception)
def _genel(h):
    if isinstance(h, HTTPException):
        return h
    if isinstance(h, (KeyError, TypeError, ValueError)):
        return jsonify(hata="Gönderilen ayarlar okunamadı."), 400
    app.logger.exception("Beklenmeyen hata")
    return jsonify(hata="İşlem tamamlanamadı. Ayrıntı terminalde yazıyor."), 500


# ---------------------------------------------------------------- sayfa ve varlıklar
@app.get("/")
def ana_sayfa():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/varlik/<path:ad>")
def varlik(ad):
    return send_from_directory(yuz.VARLIK, ad, max_age=86400)


@app.get("/api/secenekler")
def secenekler():
    """Arayüz bütün listeleri buradan alır; motora eklenen her şey ekranda belirir."""
    return jsonify(
        aksesuarlar=yuz.AKSESUARLAR,
        hayvanlar=yuz.HAYVANLAR,
        emojiler=kabin.EMOJILER,
        cerceveler={k: v[0] for k, v in kabin.CERCEVELER.items()},
        efektler={k: {"ad": v[0], "css": v[1]} for k, v in EFEKTLER.items()},
        bicimler={k: {"saydam": v[2], "kalite": v[3]} for k, v in BICIMLER.items()},
        kareSayilari=kabin.KARE_SAYILARI,
    )


@app.get("/api/cerceve/<ad>.png")
def cerceve_ornegi(ad):
    if ad not in kabin.CERCEVELER:
        abort(404)
    g = kabin._zemin(ad, (300, 225))
    return _yanit(kaydet(g, "png"), "png", f"{ad}.png", onbellek=3600)


# ---------------------------------------------------------------- kabin
def _boy(deger):
    return min(2.0, max(0.4, float(deger)))


@app.post("/api/yuz")
def yuz_bul():
    """Canlı önizleme: küçük kareyi alır, aksesuar konumlarını oransal döndürür."""
    g = ac(request.get_data())
    secili = [s for s in request.args.get("aksesuar", "").split(",") if s]
    yuzler = yuz.yuzleri_bul(g)
    yerler = yuz.yerlestir(yuzler, secili, _boy(request.args.get("boy", 1)))
    for p in yerler:
        p["x"] /= g.width
        p["y"] /= g.height
        p["en"] /= g.width
    return jsonify(yuzSayisi=len(yuzler), yerler=yerler)


@app.post("/api/serit")
def serit():
    ayar = json.loads(request.form["ayar"])
    kareler = [ac(f.read()) for f in request.files.getlist("kare")]
    g = kabin.serit_olustur(
        kareler,
        sutun=ayar.get("sutun", 1),
        cerceve=ayar.get("cerceve", "beyaz"),
        efekt=ayar.get("efekt", "normal"),
        yazi=str(ayar.get("yazi", "")),
        aksesuarlar=ayar.get("aksesuarlar", []),
        aksesuar_boyu=_boy(ayar.get("aksesuarBoyu", 1)),
        emojiler=ayar.get("emojiler", [])[:80],
    )
    bicim = ayar.get("bicim", "png")
    if ayar.get("onizleme"):
        g, bicim = kucult(g, 1500), "jpg"
    return _yanit(kaydet(g, bicim, 92), bicim, f"fotograf-kabini.{bicim}")


# ---------------------------------------------------------------- dönüştürücü
@app.post("/api/donustur")
def donustur():
    """Tek dosya gelirse kendisini, çok dosya gelirse ZIP (veya tek PDF) döndürür."""
    dosyalar = [(f.filename or "gorsel", f.read()) for f in request.files.getlist("dosya")]
    if not dosyalar:
        raise GorselHatasi("Önce en az bir görsel ekle.")
    bicim = request.form.get("bicim", "png")
    ayar = dict(
        kalite=int(request.form.get("kalite", 90)),
        en_uzun=int(request.form.get("en_uzun", 0)),
        efekt=request.form.get("efekt", "normal"),
    )
    if bicim == "pdf" and request.form.get("tek_pdf"):
        return _yanit(donusturucu.tek_pdf([v for _, v in dosyalar], **ayar), "pdf", "gorseller.pdf")
    sonuc = [(donusturucu.ad_ver(ad, bicim), donusturucu.donustur(v, bicim, **ayar)) for ad, v in dosyalar]
    if len(sonuc) == 1:
        return _yanit(sonuc[0][1], bicim, sonuc[0][0])
    return send_file(io.BytesIO(donusturucu.zip_yap(sonuc)), "application/zip", True, "gorseller.zip")


@app.post("/api/paketle")
def paketle():
    """Hazır dosyaları tek ZIP yapar."""
    dosyalar = [(f.filename, f.read()) for f in request.files.getlist("dosya")]
    return send_file(io.BytesIO(donusturucu.zip_yap(dosyalar)), "application/zip", True, "gorseller.zip")


def _yanit(veri, bicim, ad, onbellek=0):
    return send_file(io.BytesIO(veri), BICIMLER[bicim][1], download_name=ad, max_age=onbellek)


# ---------------------------------------------------------------- telefondan açma
def yerel_ip():
    """Bilgisayarın Wi-Fi ağındaki adresi (hiçbir veri gönderilmez)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


@app.get("/api/telefon")
def telefon():
    adres = f"https://{yerel_ip()}:{TELEFON_PORTU}"
    return jsonify(adres=adres, acik=app.config.get("TELEFON_ACIK", False))


@app.get("/api/telefon.svg")
def telefon_kodu():
    import segno

    s = io.BytesIO()
    segno.make(f"https://{yerel_ip()}:{TELEFON_PORTU}", error="m").save(s, kind="svg", scale=8, border=2)
    return Response(s.getvalue(), mimetype="image/svg+xml")


def sertifika(ip):
    """Telefon tarayıcıları kamerayı yalnızca HTTPS'te açar; bunun için
    bu bilgisayara özel bir sertifika üretir (.sertifika klasöründe durur)."""
    import datetime as dt
    import ipaddress

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

    yer = KLASOR / ".sertifika"
    crt, key = yer / f"{ip}.crt", yer / f"{ip}.key"
    simdi = dt.datetime.now(dt.timezone.utc)
    if crt.exists() and key.exists():
        if x509.load_pem_x509_certificate(crt.read_bytes()).not_valid_after_utc > simdi:
            return str(crt), str(key)
    yer.mkdir(exist_ok=True)
    anahtar = ec.generate_private_key(ec.SECP256R1())
    ad = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Foto Atolyesi")])
    belge = (
        x509.CertificateBuilder().subject_name(ad).issuer_name(ad).public_key(anahtar.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(simdi - dt.timedelta(days=1)).not_valid_after(simdi + dt.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(ip))]), False)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
        .sign(anahtar, hashes.SHA256())
    )
    crt.write_bytes(belge.public_bytes(serialization.Encoding.PEM))
    key.write_bytes(anahtar.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return str(crt), str(key)


def telefon_sunucusu():
    from werkzeug.serving import make_server

    try:
        sunucu = make_server("0.0.0.0", TELEFON_PORTU, app, threaded=True, ssl_context=sertifika(yerel_ip()))
    except Exception as h:
        print(f"  Telefon bağlantısı açılamadı: {h}")
        return
    app.config["TELEFON_ACIK"] = True
    threading.Thread(target=sunucu.serve_forever, daemon=True).start()


def zaten_acik():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


if __name__ == "__main__":
    if zaten_acik():  # ikinci kez başlatılırsa hata vermek yerine açık olanı göster
        print(f"\n  {PORT} numaralı kapı kullanımda. Uygulama zaten açık olabilir, tarayıcıda gösteriliyor.")
        webbrowser.open(f"http://localhost:{PORT}")
        raise SystemExit
    telefon_sunucusu()
    yerel = f"http://localhost:{PORT}"
    print(f"\n  Bilgisayardan : {yerel}")
    if app.config.get("TELEFON_ACIK"):
        print(f"  Telefondan    : https://{yerel_ip()}:{TELEFON_PORTU}  (aynı Wi-Fi)")
    print("  Kapatmak için : Ctrl + C\n")
    if not os.environ.get("TARAYICI_ACMA"):
        threading.Timer(1.2, webbrowser.open, [yerel]).start()
    app.run("127.0.0.1", PORT, threaded=True)
