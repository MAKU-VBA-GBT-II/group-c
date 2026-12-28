---
name: ajan3-isleme
description: Denetimden geçen Ajan 2 analizini işle ve kaynaklı nihai raporu üret.
---

# Ajan 3 işleme

## Amaç

İnsan incelemesi gerektiren açıklanamayan banka işlemlerini gerekçeleriyle işaretle.

## Adımlar

1. Alma adımında seçilen girdiyle Python denetimini çalıştır. Betik, doğrulamayı ve raporlamayı aynı çalıştırmada yapar.
2. Döviz şemasında eksik kuru hesaplama sınırı olarak say, tutar kararını koru. Aşağıdaki eksik kur kuralı yalnız eski TL şeması içindir. Eksik döviz kuruyla piyasa uyumu bildirilirse veya mevcut kura rağmen yetersiz veri bildirilirse gerekçeli red üret.
3. `inceleme_gerekli` bulgularını `aciklanamayan_islem` olarak etiketle. `piyasa_ile_uyumlu` ve `yetersiz_veri` durumlarını ayrı tut.
4. Her karar için Ajan 2 gerekçesini, işlem kimliğini, zamanını ve tutarın kaynak kaydını koru. Ajan 3 kararının gerekçesini `denetim_gerekcesi` alanında yaz. Referans kuru ve aday olayları varsa kaynak adresleriyle birlikte göster. Olayın zamansal yakınlığından nedensellik çıkarma.
5. Özgün piyasa girdisi verildiğinde aynı işlem günü ve döviz cinsine ait, işlem anına kadar yayımlanmış referans kuru seç. Kur değeri, kaynak adresi ve üretim zamanını Ajan 2 ile karşılaştır. Aday olayları işlemden önceki 24 saatlik pencerede özgün kayıtlarla eşleştir.
6. İşlem anına kadar yayımlanmış en yakın eski günlük kuru seç. İki kur da varsa mutlak değişimi `|referans / önceki − 1|` olarak hesapla. Koşunun oran eşiği biliniyorsa eşik sonucunu ondalık hesapla. Ajan 2 gerekçesini bağımsız ondalık hesapla karşılaştır. Ajan 2 gerekçesi yeniden üretilen sonuçla çelişirse red üret.
7. Aynı müşterinin aynı dövizdeki önceki tutarlarını kullan. Aynı zamanlı kayıtları dışla. Her dövizin sabit eşiğini kendi SAML-D tutarlarının en yakın sıra P95 değerinden veya o dövizin komut parametresinden al. Eski TL kayıtlarını ayrı değerlendir. En az üç kayıt varsa eşik, sabit tutar eşiği ile geçmiş medyanı × çarpanın büyük olanıdır. Daha kısa geçmişte sabit eşik uygulanır. Tutar eşiğe eşit veya üzerindeyse inceleme kararı beklenir. `--tam-csv` ile banka CSV'sindeki eksik işlem kimlikleri de denetlenir.

## Kullanılan dosyalar

`data/ornek-ajan1.json`, `data/ornek-ajan2.json`, `data/ajan2-analiz.json`, `data/banka-islemleri.csv`, `src/ajan3_denetim.py`, `reports/ajan3-nihai-rapor.json`.

## Çalıştırma

Depo kökünde etkin sanal ortamın `python` komutunu kullan. Ortam etkin değilse komutun başındaki `python` yerine Windows’ta `.venv/Scripts/python.exe`, macOS ve Linux’ta `.venv/bin/python` yaz.

```text
python src/ajan3_denetim.py --girdi data/ajan2-analiz.json --banka data/banka-islemleri.csv --piyasa data/ornek-ajan1.json --tutar-esigi 500000 --medyan-carpani 3 --kur-degisim-orani 0.02 --tam-csv --yanit onay-deneme.json --rapor rapor-deneme.json
```

Örnekteki eşikleri yalnız bu ayarlarla üretilen analizlerde kullan. Tarihsel bir canlı koşuda `--azami-yas-gun` değerini koşuya uygun seç.
