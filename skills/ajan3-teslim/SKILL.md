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

## Kullanılan dosyalar

`docs/mesaj-bicimi.md`, `data/ajan3-onay.json`, `data/ajan3-red.json`, `reports/ajan3-nihai-rapor.json`, `tests/test_ajan3_denetim.py`.

## Çalıştırma

```powershell
python -m unittest discover -s tests -p test_ajan3_denetim.py -v
```
