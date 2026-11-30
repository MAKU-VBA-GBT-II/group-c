---
name: ajan2-alma
description: Ajan 1 piyasa JSON girdisini doğrula ve eksik veya bayat kayıt için gerekçeli red üret.
---

# Ajan 2 alma

## Amaç

Ajan 1 verisini ortak sözleşmeye göre kabul et veya geri gönder.

## Adımlar

1. `docs/mesaj-bicimi.md` dosyasındaki Ajan 1 girdisi ile onay ve red zarfını oku.
2. Gerçek veya örnek piyasa JSON dosyasını seç. Örnekler tarihsel çalıştırmayı destekler. Canlı girdide her kur ve olay kaydının yaşı varsayılan olarak en çok yedi takvim günüdür. İlk bayat kaydın zaman damgası red zarfında tam JSON yoluyla bildirilir.
3. Doğrulamayı çalıştır. Çıkış kodu 2 ise red zarfını Ajan 1’e iletilecek kanıt olarak sakla. Onay gelirse aynı girdiyi işleme adımına geçir.

## Dosyalar

`docs/mesaj-bicimi.md`, `data/ornek-ajan1.json`, `data/ajan2-bozuk-girdi.json`, `data/ajan2-red.json`, `src/ajan2_analiz.py`.

## Çalıştırma

Depo kökünde Python 3 ile çalıştır.

```powershell
python src/ajan2_analiz.py dogrula --piyasa data/ajan2-bozuk-girdi.json --cikti data/ajan2-red.json
```
