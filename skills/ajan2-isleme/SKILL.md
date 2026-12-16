---
name: ajan2-isleme
description: Ajan 1 kur ve olay kayıtlarını sentetik banka CSV verisiyle eşleştir ve Ajan 2 analizini çalıştır.
---

# Ajan 2 isleme

## Amaç

İşlem zamanında mevcut piyasa verisini ve müşterinin önceki tutarlarını kullanarak inceleme gerektiren işlemleri belirle.

## Adımlar

1. Aynı oturumda Ajan 1'in ürettiği JSON yolunu ve sentetik banka CSV yolunu kullan. Analiz komutu girdiyi tekrar doğrular ve hata varsa analiz dosyası yerine ortak red zarfını yazar.
2. Gün ve döviz cinsi üzerinden eşleştir, işlem anından sonra yayımlanan kuru dışarıda bırak ve önceki 24 saatteki olayları aday olarak ekle.
3. Tutarı varsayılan 500.000 TL eşiğiyle karşılaştır. En az üç önceki müşteri işlemi varsa 500.000 TL ile medyanın üç katından yüksek olanı kullan. Ondalık aritmetikle |referans − önceki| ≥ önceki × oran kuralını uygula. En az %2 kur değişimini ve aday olayları gerekçede değerlendir. Piyasa sinyallerini tek başına kesin açıklama olarak kullanma.

## Dosyalar

`src/ajan2_analiz.py`, `data/banka-islemleri.csv`, piyasa JSON girdisi ve `data/ajan2-analiz.json`.

## Çalıştırma

Depo kökünde Python 3 ile çalıştır. `$oturum` değişkeni Çekirdeğin oluşturduğu oturum dizinidir.

```powershell
python src/ajan2_analiz.py analiz --canli-zorunlu --piyasa "$oturum/ajan1.json" --banka data/banka-islemleri.csv --cikti "$oturum/ajan2.json"
```
