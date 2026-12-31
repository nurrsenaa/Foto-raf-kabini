# Foto Atölyesi

Dijital fotoğraf kabini ve görsel format dönüştürücü. Python (Flask, Pillow, OpenCV).

## Bilgisayarda açma (Windows)

1. Zip dosyasına sağ tıkla, **Tümünü ayıkla** de. Zip'in içinden açılan dosyalar çalışmaz.
2. Çıkan klasörde **BASLAT.bat** dosyasına çift tıkla. Mavi uyarı çıkarsa Ek bilgi > Yine de çalıştır.
3. İlk açılışta gerekenleri kendisi kurar, sonra tarayıcıda http://localhost:5000 açılır.

Mac/Linux: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python app.py`

## Cursor'da açma

1. Klasördeki **CURSOR-AC.bat** dosyasına çift tıkla. Cursor bu projeyle açılır.
2. Cursor "Do you trust the authors?" diye sorarsa **Yes, I trust** de.
3. **F5**'e bas (ya da Ctrl+Shift+B). Alttaki terminalde kurulum ve uygulama başlar, tarayıcı açılır.

Kod değiştirince terminalde Ctrl+C ile durdur, yeniden F5'e bas.

## Telefonda açma

- **Bilgisayarsız:** `telefon/` klasörü Python istemeyen, bütün işi telefonda yapan sürümdür.
  Dosyaları https ile sunan herhangi bir yerde (ör. GitHub Pages) açılır.
- **Bilgisayar üzerinden:** uygulamada **Telefonda aç** de, karekodu aynı Wi-Fi'deki telefonla okut.
  Sertifikayı bilgisayar kendisi ürettiği için tarayıcı bir uyarı gösterir.

### Herkesin açabileceği bağlantı (iPhone ve Android)

`site/` klasöründeki dosyaları herkese açık bir GitHub deposuna yükle, Settings > Pages'te
`main` dalını seç. Adres `https://KULLANICI.github.io/DEPO/` olur. Değişiklikten sonra
`python araclar/site_hazirla.py` çalıştırıp dosyaları yeniden yükle.

## Mimari

    app.py                  adresler (API), HTTPS, karekod
    motor/goruntu.py        ortak: aç, efekt ver, kaydet
    motor/yuz.py            yüz bulma, aksesuarı oturtma
    motor/kabin.py          çerçeve, dizilim, yazı, emoji
    motor/donusturucu.py    toplu dönüştürme, PDF, ZIP
    statik/                 arayüz (kabin.js, donusturucu.js, ortak.js)
    telefon/                Python istemeyen telefon sürümü (motor.js = motor/ karşılığı)

İki uygulama da aynı yolu izler: `ac() -> efekt_uygula() -> kaydet()`.
`goruntu.py` içine eklenen yeni bir efekt ya da format iki ekranda da belirir.

## Ekleme yapmak

- **Çerçeve:** `motor/kabin.py` içindeki `CERCEVELER` sözlüğüne satır ekle.
- **Efekt:** `motor/goruntu.py` içindeki `EFEKTLER` sözlüğüne satır ekle.
- **Emoji:** `motor/varliklar/emoji/` içine webp koy, adını `emojiler.json` içindeki kategoriye yaz.
- **Aksesuar:** saydam webp'yi `motor/varliklar/aksesuar/` içine koy, `aksesuarlar.json`'a tanımını yaz.
  `genislik`, `sag`, `yukari` göz aralığı cinsindendir; `ax`, `ay` resmin yüze oturan noktasıdır.
  `"nokta": "burun"` yazılırsa göz yerine buruna tutunur.
- **Hayvan yüzü:** `hayvanlar.json` bir kulak ile bir burnu tek düğmede birleştirir.
- Sonunda `python araclar/telefon_guncelle.py` çalıştır, telefon sürümü de güncellensin.

## Gizlilik

Fotoğraflar yalnızca bilgisayarında çalışan bu programa gider ve diske kaydedilmez.
Telefon sürümünde fotoğraflar telefondan hiç çıkmaz.

## Kaynaklar

- Yüz bulma modeli: YuNet, OpenCV Zoo (MIT)
- Emojiler: Microsoft Fluent Emoji (MIT)
- Yazı tipleri: Grandstander, Figtree, Caveat (SIL Open Font License)
- Aksesuar çizimleri ve çerçeveler bu proje için hazırlandı.
