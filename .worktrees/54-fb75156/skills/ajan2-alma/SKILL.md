---
name: ajan2-alma
description: Ajan 1 piyasa JSON girdisini doğrula ve eksik veya bayat kayıt için gerekçeli red üret.
---

# Ajan 2 alma

## Amaç

Ajan 1 verisini ortak sözleşmeye göre kabul et veya geri gönder.

## Adımlar

1. `docs/mesaj-bicimi.md` dosyasındaki Ajan 1 girdisi ile onay ve red zarfını oku.
2. Oturumdaki gerçek Ajan 1 çıktı yolunu al ve `--canli-zorunlu` ile doğrula. Örnek JSON yalnız geliştirme testi içindir. Canlı girdide her kur ve olay kaydının yaşı varsayılan olarak en çok yedi takvim günüdür. İlk hatalı alan red zarfında JSON yoluyla bildirilir.
3. Doğrulamayı çalıştır. Çıkış kodu 2 ise red zarfını Ajan 1’e iletilecek kanıt olarak sakla. Onay gelirse aynı girdiyi işleme adımına geçir.

## Dosyalar

`docs/mesaj-bicimi.md`, `data/ornek-ajan1.json`, `data/ajan2-bozuk-girdi.json`, `data/ajan2-red.json`, `src/ajan2_analiz.py`.

## Çalıştırma

Depo kökünde Python 3 ile çalıştır. `$oturum` değişkeni Çekirdeğin oluşturduğu oturum dizinidir.

```powershell
python src/ajan2_analiz.py dogrula --canli-zorunlu --piyasa "$oturum/ajan1.json" --cikti "$oturum/ajan2-dogrulama.json"
```
