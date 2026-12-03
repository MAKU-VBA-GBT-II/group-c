---
name: ajan3-isleme
description: Denetimden geçen Ajan 2 analizini işle ve kaynaklı nihai raporu üret.
---

# Ajan 3 işleme

## Amaç

İnsan incelemesi gerektiren açıklanamayan banka işlemlerini gerekçeleriyle işaretle.

## Adımlar

1. Alma adımında seçilen girdiyle Python denetimini çalıştır. Betik, doğrulamayı ve raporlamayı aynı çalıştırmada yapar.
2. Ajan 2'nin kararını eldeki kur bilgisiyle karşılaştır. Eksik döviz kuruyla piyasa uyumu bildirilirse veya mevcut kura rağmen yetersiz veri bildirilirse gerekçeli red üret.
3. `inceleme_gerekli` bulgularını `aciklanamayan_islem` olarak etiketle. `piyasa_ile_uyumlu` ve `yetersiz_veri` durumlarını ayrı tut.
4. Her karar için Ajan 2 gerekçesini, işlem kimliğini, zamanını ve tutarın kaynak kaydını koru. Ajan 3 kararının gerekçesini `denetim_gerekcesi` alanında yaz. Referans kuru ve aday olayları varsa kaynak adresleriyle birlikte göster. Olayın zamansal yakınlığından nedensellik çıkarma.

## Kullanılan dosyalar

`data/ornek-ajan2.json`, `data/ajan2-analiz.json`, `data/banka-islemleri.csv`, `src/ajan3_denetim.py`, `reports/ajan3-nihai-rapor.json`.

## Çalıştırma

```powershell
python src/ajan3_denetim.py --girdi data/ornek-ajan2.json --yanit onay-deneme.json --rapor rapor-deneme.json
```
