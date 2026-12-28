---
name: ajan2-isleme
description: Özgün tutarı USD veya EUR eşiği ve aynı müşterinin aynı dövizdeki geçmişiyle değerlendir. Kur değişimini ayrı sinyal olarak işle.
---

# Ajan 2 işleme

## Amaç

İşlem zamanında mevcut piyasa verisini ve müşterinin önceki tutarlarını kullanarak inceleme gerektiren işlemleri belirle.

## Adımlar

1. Aynı oturumda Ajan 1'in ürettiği JSON yolunu ve sentetik banka CSV yolunu kullan. Analiz komutu girdiyi tekrar doğrular ve hata varsa analiz dosyası yerine ortak red zarfını yazar.
2. Gün ve döviz cinsi üzerinden eşleştir, işlem anından sonra yayımlanan kuru dışarıda bırak ve önceki 24 saatteki olayları aday olarak ekle.
3. Her USD ve EUR işlemini özgün biriminde değerlendir. SAML-D örnekleminden ayrı hesaplanan en yakın sıra P95’leri 20.981,53 USD ve 22.103,20 EUR. Panelin açıkça verdiği döviz eşikleri önceliklidir. Aynı müşterinin aynı dövizde en az üç önceki işlemi varsa sabit eşik ile medyan × çarpanın büyüğünü kullan. Eşitlik de inceleme gerektirir.
4. Kuru yalnız değişim sinyali için kullan. Önceki uygun kura göre mutlak değişim en az %2 ise gerekçeye ekle. Eksik kurda sinyal hesaplanamaz ama tutar kararı korunur.

5. Aynı zaman damgasındaki işlemleri geçmişe katma. USD ve EUR eşiklerini ayrı uygula. Oturum CSV’sinde yalnız eski TL alanı varsa #93 provası için Çekirdeğe bildir. Girdi dosyasını değiştirme.

## Dosyalar

Oturum CSV’sinde işlem kimliği, tarih, saat, müşteri kodu, `doviz_cinsi` ve `doviz_tutari` bulunur. Eşik örneklemi `data/saml-d-500.csv` dosyasıdır. Ek işlemler örneklemi değiştirmez. Eski TL kayıtlarını döviz girişi olarak kullanma.

## Çalıştırma

Canlı ACP koşusunda Çekirdeğin verdiği komutu aynen kullan. İlk turda girdiler `ajan1-t0.json` ve `sentetik-demo-banka-t0.csv`, çıktı `ajan2-t0.json` olur. Sonraki turlarda yolları komuttan al. Örneğin Ajan 3 geri gönderirse Ajan 2 önceki turdaki banka dosyasını tekrar kullanabilir.

Bağımsız kontrol için önce [alma adımını](../ajan2-alma/SKILL.md) çalıştır. Kod 0 ise aynı PowerShell oturumunda aşağıdaki komutu kullan. Kayıtlı eşikler varsa onları aktar. Eski sabit eşikli oturumlarda varsayılanlar geçerlidir. Prova çıktısı özgün kaydı değiştirmez.

```powershell
$baslangic = $kayitlar | Where-Object { $_.olay -eq "zincir_basladi" } | Select-Object -First 1
$ayarlar = @()
if ($baslangic.esikler) {
    foreach ($ad in "--usd-esigi", "--eur-esigi", "--medyan-carpani", "--kur-degisim-orani", "--azami-yas-gun") {
        if ($null -ne $baslangic.esikler.$ad) { $ayarlar += $ad, $baslangic.esikler.$ad }
    }
}
python src/ajan2_analiz.py analiz --canli-zorunlu --piyasa $adim.girdi --banka $adim.banka --cikti "$prova/ajan2.json" @ayarlar
$LASTEXITCODE
```
