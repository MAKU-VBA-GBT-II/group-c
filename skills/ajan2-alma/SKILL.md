---
name: ajan2-alma
description: Canlı bültenlerin kaynak, tarih ve döviz bilgilerini doğrula. İlk hatayı alan yoluyla Ajan 1’e bildir.
---

# Ajan 2 alma

## Amaç

Ajan 1 verisini ortak sözleşmeye göre kabul et veya geri gönder.

## Adımlar

1. `docs/mesaj-bicimi.md` dosyasındaki Ajan 1 girdisi ile onay ve red zarfını oku.
2. Oturumdaki gerçek Ajan 1 çıktı yolunu al ve `--canli-zorunlu` ile doğrula. Örnek JSON yalnız geliştirme testi içindir. Canlı girdide her kur ve olay kaydının yaşı varsayılan olarak en çok yedi takvim günüdür. İlk hatalı alan red zarfında JSON yoluyla bildirilir.
3. Doğrulamayı çalıştır. Çıkış kodu 2 ise red zarfını Ajan 1’e iletilecek kanıt olarak sakla. Onay gelirse aynı girdiyi işleme adımına geçir.

4. #93 entegrasyon kontrolünde her döviz için farklı bülten tarihlerini say. Ajan 1’in beş iş günü hedefindeki eksikleri raporla. Tek bültenin şema doğrulamasını geçmesi, kur değişiminin hesaplanabildiğini göstermez. Aynı dövizin farklı günlere ait kayıtlarını koru. Aynı gün ve döviz çiftinin tekrarını reddet. İşlem değerini kurla çarpma.

## Dosyalar

`docs/mesaj-bicimi.md`, `data/ornek-ajan1.json`, `data/ajan2-bozuk-girdi.json`, `data/ajan2-red.json`, `src/ajan2_analiz.py`.

## Çalıştırma

Canlı ACP koşusunda Çekirdeğin verdiği komutu kullan. Aşağıdaki bağımsız kontrolü depo kökünde çalıştır. `$oturum` için Çekirdeğin gösterdiği dizini kullan. Son Ajan 2 çağrısının girdisini oturum kaydından al. Geri gönderme sonrasında Ajan 1 ve Ajan 2 tur numaraları farklı olabilir.

```powershell
$oturum = Read-Host "Oturum dizini (runs/... biçiminde)"
$kayitlar = Get-Content -Encoding UTF8 "$oturum/oturum.jsonl" | ForEach-Object { $_ | ConvertFrom-Json }
$adim = $kayitlar | Where-Object { $_.olay -eq "ajan_basladi" -and $_.ajan -eq "ajan2" } | Select-Object -Last 1
if (!$adim) { throw "Bu oturumda Ajan 2 henüz başlamadı." }
$prova = New-Item -ItemType Directory -Path ("runs/prova-" + [guid]::NewGuid())
$baslangic = $kayitlar | Where-Object { $_.olay -eq "zincir_basladi" } | Select-Object -First 1
$yas = $baslangic.esikler.'--azami-yas-gun'
if ($null -eq $yas) { $yas = 7 }
python src/ajan2_analiz.py dogrula --azami-yas-gun $yas --canli-zorunlu --piyasa $adim.girdi --cikti "$prova/dogrulama.json"
$LASTEXITCODE
```
