---
name: ajan3-teslim
description: Ajan 3 onay ve red zarflarını doğrula ve nihai denetim raporunu teslim et.
---

# Ajan 3 teslim

## Amaç

Kararı ortak sözleşme zarfıyla bildir ve başarılı denetimin nihai raporunu sun.

## Adımlar

1. Python çalıştırmasının çıkış kodunu ve UTF-8 JSON yanıtını kontrol et. Yanıt `durum`, `hedef_ajan`, `gerekce` ve `sorunlu_alanlar` alanlarıyla kaydedilir. Hedef `ajan2` olmalıdır.
2. Onayda çıkış kodunun 0, `sorunlu_alanlar` dizisinin boş ve raporun mevcut olduğunu doğrula. Rapordaki sayısal tutar ve kur verileri kendi `kaynak` ve `uretim_zamani` alanlarını taşımalıdır.
3. Redde çıkış kodunun 2, gerekçenin dolu ve sorunlu alanın JSON yoluyla belirtilmiş olduğunu doğrula. Red çalıştırmasının rapor yolunda dosya bulunmamalıdır.
4. Onay zarfını, nihai raporu, bozuk girdiyi ve red zarfını sakla. Rol Issue'sundaki kanıt yorumuna ilgili dosya ve PR veya commit bağlantılarıyla gerçekten kullanılan aracı ve beceriyi ekle.
5. Rapordaki `hesaplama_sinirlari` alanından hangi kontrollerin atlandığını, işlem başına `hesaplama_denetimi` alanından elde edilen değerleri kontrol et. Hesaplanan medyan, işlem eşiği ve oran ondalık metin olarak verilir. Oran yüzde yerine kesir olarak gösterilir. `kur_degisimi_esige_ulasti` ondalık sonucu, `ajan2_float_kur_degisim_orani` ve `ajan2_float_kur_degisimi_esige_ulasti` yeniden hesaplanan Ajan 2 değerlerini gösterir. Eşik kararları ayrışırsa `kur_degisim_durumu` farkı açıklar. Kur çifti yoksa oran `null` olur ve gerekçe belirtilir. Üçten az geçmiş işlem varsa medyan `null` olur. Onay, raporda atlandığı belirtilen kontrollerin de yapıldığı anlamına gelmez.
6. Kaynak, hesaplama veya karar uyuşmazlığında red zarfındaki JSON yolunu doğrula. Tam CSV kontrolünde eksikler `$.islemler` alanına bağlanır. Oran sinyali uyuşmazlığı ilgili işlemin `gerekce` alanına bağlanır.

## Kullanılan dosyalar

`docs/mesaj-bicimi.md`, `data/ajan3-onay.json`, `data/ajan3-red.json`, `reports/ajan3-nihai-rapor.json`, `tests/test_ajan3_denetim.py`.

## Çalıştırma

Depo kökünde etkin sanal ortamın `python` komutunu kullan. Ortam etkin değilse komutun başındaki `python` yerine Windows’ta `.venv/Scripts/python.exe`, macOS ve Linux’ta `.venv/bin/python` yaz.

Zincirde yeniden denemeyi Çekirdek yönetir. Varsayılan iki geri gönderme hakkıyla ilk deneme tur 0, son deneme tur 2 olur. Üçüncü redde Çekirdek `tur_siniri` ile durur. Ajan 3 kendi başına yeniden deneme başlatmaz.

```text
python -B -m unittest discover -s tests -p test_ajan3_denetim.py -v
```

Testler CLI argümanlarını ve çıkış kodlarını Python içinde çalıştırır, çıktı ve hata senaryolarını bellekte sınar.
