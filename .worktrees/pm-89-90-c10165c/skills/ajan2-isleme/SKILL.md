---
name: ajan2-isleme
description: Ajan 1 kur ve olay kayıtlarını sentetik banka CSV verisiyle eşleştir ve Ajan 2 analizini çalıştır.
---

# Ajan 2 işleme

## Amaç

İşlem zamanında mevcut piyasa verisini ve müşterinin önceki tutarlarını kullanarak inceleme gerektiren işlemleri belirle.

## Adımlar

1. Aynı oturumda Ajan 1'in ürettiği JSON yolunu ve sentetik banka CSV yolunu kullan. Analiz komutu girdiyi tekrar doğrular ve hata varsa analiz dosyası yerine ortak red zarfını yazar.
2. Gün ve döviz cinsi üzerinden eşleştir, işlem anından sonra yayımlanan kuru dışarıda bırak ve önceki 24 saatteki olayları aday olarak ekle.
3. Panelde seçilen eşikleri kullan. Varsayılan ayarlarda tutarı 500.000 TL eşiğiyle karşılaştır. En az üç önceki müşteri işlemi varsa 500.000 TL ile medyanın üç katından yüksek olanı kullan. Ondalık aritmetikle |referans − önceki| ≥ önceki × oran kuralını uygula. En az %2 kur değişimini ve aday olayları gerekçede değerlendir. Piyasa sinyallerini tek başına kesin açıklama olarak kullanma.

## Dosyalar

Çekirdek, [Kaggle SAML-D örneklemindeki](../../README.md#kaggle-saml-d) 250 USD ve 250 EUR işlemini mevcut TCMB alış kurlarıyla TL’ye çevirir. İki kur varsa 500 satır, tek kur varsa o dövize ait 250 satır üretilir. Panelde eklenen işlemler ayrıca sayılır. Ham `data/saml-d-500.csv` döviz tutarlarını içerir. Ajan 2, tarih, saat ve TL tutarı eklenmiş oturum CSV’sini okur.

## Çalıştırma

Canlı ACP koşusunda Çekirdeğin verdiği komutu aynen kullan. İlk turda girdiler `ajan1-t0.json` ve `sentetik-demo-banka-t0.csv`, çıktı `ajan2-t0.json` olur. Sonraki turlarda yolları komuttan al. Örneğin Ajan 3 geri gönderirse Ajan 2 önceki turdaki banka dosyasını tekrar kullanabilir.

Bağımsız kontrol için önce [alma adımını](../ajan2-alma/SKILL.md) çalıştır. Kod 0 ise aynı PowerShell oturumunda aşağıdaki komutu kullan. Kayıtlı eşikler varsa onları aktar. Eski sabit eşikli oturumlarda varsayılanlar geçerlidir. Prova çıktısı özgün kaydı değiştirmez.

```powershell
$baslangic = $kayitlar | Where-Object { $_.olay -eq "zincir_basladi" } | Select-Object -First 1
$ayarlar = @()
if ($baslangic.esikler) {
    foreach ($ad in "--tutar-esigi", "--medyan-carpani", "--kur-degisim-orani", "--azami-yas-gun") {
        $ayarlar += $ad, $baslangic.esikler.$ad
    }
}
python src/ajan2_analiz.py analiz --canli-zorunlu --piyasa $adim.girdi --banka $adim.banka --cikti "$prova/ajan2.json" @ayarlar
$LASTEXITCODE
```
