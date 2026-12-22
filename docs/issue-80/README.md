# [#80](https://github.com/MAKU-VBA-GBT-II/group-c/issues/80) · Ajan 1 piyasa özeti

Rüveyda için kur alanları

- `ajan1-t<N>.json` içindeki `kurlar[]` kayıtlarından `doviz_cinsi`, `tarih` ve `alis_kuru_try.{deger,uretim_zamani,kaynak}` okunur. Sayısal değer hesaplamalarda korunur. Dört basamak yalnızca ekranda uygulanır.
- `piyasaOzeti(s).kartlar` her geçerli kur için `kod, fiyat, zaman, url` döndürür. Eksik veya geçersiz kayıtta `hata` döner. Yeni Ajan 1 turunda önceki fiyatlar kaldırılır.

Melih için #79 bağlantısı

- `src/web_demo.html` içinde `#piyasa`, izin alanından sonra ve işlem analizinden önce gelir. `guncelle(s)` içinde `kurKartlari` kartları `#ajan1` alanına ekler. Sunucu yalnızca sabit `src/tcmb.js` ve `src/tcmb.css` dosyalarını sayfaya yerleştirir.
- `python tests/tcmb_tarayici.py` Playwright Chromium ile kayıtlı örnek bülteni, iki kur, eksik kur, boş veri, geçersiz kaynak, red ve tur geçişlerini sınar. Ekran görüntülerini yeniden üretir.
- `python -m unittest discover -s tests` ile 98 test geçti. Tarayıcı kontrolü ayrıca geçti.

![390 piksel mobil görünüm](tcmb-390.png)

![1440 piksel masaüstü görünüm](tcmb-1440.png)

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Playwright ile ürettim.
