---
name: ajan2-teslim
description: Ajan 2 analiz JSON dosyasını ve gerekçeli red kanıtını ortak biçimde doğrula ve teslim et.
---

# Ajan 2 teslim

## Amaç

Ajan 3’e doğrulanabilir analiz dosyasını ve Ajan 1’e yönelik red kanıtını hazırla.

## Adımlar

1. Analiz komutunu çalıştır ve çıkış kodunun 0 olduğunu doğrula.
2. JSON dosyasını aç. İşlem kimliklerinin benzersiz olduğunu, her girdinin bir çıktı satırı olduğunu ve sayısal verilerin kaynak ile üretim zamanını taşıdığını kontrol et.
3. Almanın red senaryosundaki çıkış kodunu, sorunlu alanı ve gerekçeyi kontrol et. Rol Issue’suna normal çıktı, red kanıtı, PR ve kullanılan beceri bağlantılarını ekle.

## Dosyalar

`docs/mesaj-bicimi.md`, `data/ajan2-analiz.json` ve `data/ajan2-red.json`.

## Çalıştırma

Depo kökünde Python 3 ile çalıştır.

```powershell
python -m json.tool data/ajan2-analiz.json > $null
python -m json.tool data/ajan2-red.json > $null
```
