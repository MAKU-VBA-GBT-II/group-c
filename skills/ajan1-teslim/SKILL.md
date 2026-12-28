---
name: ajan1-teslim
description: Ajan 1 canlı JSON çıktısını ve çalıştırma kanıtını Ajan 2 teslimi için kontrol eder.
---

# Ajan 1 veri teslimi

1. Depo kökünde `python baslat.py --sadece-kur` ile izole Python ortamını ve Playwright Chromium’u hazırla. Zinciri `python baslat.py` ile açıp ACP aracını seç. Çekirdek kendi oturum kimliğini ve tur numarasını dosya yoluna verir.
2. Ajan 1’e yöneltilmiş red alınırsa Çekirdek `--red` ile red zarfının yolunu, `--cikti` ile yeni turun çıktı yolunu betiğe verir. Varsayılan tarayıcı, başlatıcının kurduğu Chromium’dur.
3. Çıkış kodu sıfırsa o turun JSON’unu aç ve [mesaj sözleşmesine](../../docs/mesaj-bicimi.md) göre `veri_turu`, `kurlar` ve `piyasa_olaylari` alanlarını kontrol et. Sıfır dışı kodu toplama hatası olarak kaydet ve akışı durdur.
4. Çekirdek, çalıştırılan komutu, terminal özetini ve çıktı yolunu oturum kaydına ekler. Ajan 2’ye aynı turda üretilen JSON yolunu verir.

Beş bültenin tamamını Ajan 2’ye ilet. Ajan 2 ve Ajan 3 her kayda yedi günlük yaş sınırı uygular. Uzun tatillerde en eski bülten bu sınırı aşarsa red gerekçesini bildir. Aynı gün kur eşleşmesi göstermek için sentetik banka CSV’sindeki işlem tarihlerini ve saatlerini gerçek bültenin geçerli olduğu zamanla hizala. Eski tarihli ECB demosunu `--kaynak ecb` ile seç.

## Tek başına toplama

Windows PowerShell:

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = (Join-Path (Get-Location).Path '.venv/playwright-browsers')
.\.venv\Scripts\python.exe src/ajan1_topla.py --kaynak tcmb --cikti runs/demo/ajan1-t0.json
```

macOS ve Linux:

```sh
PLAYWRIGHT_BROWSERS_PATH="$PWD/.venv/playwright-browsers" \
  ./.venv/bin/python src/ajan1_topla.py --kaynak tcmb --cikti runs/demo/ajan1-t0.json
```

Tek başına red provasında komuta mevcut bir zarf için `--red runs/demo/red-t0.json` ekle ve `--cikti` değerini `runs/demo/ajan1-t1.json` olarak ver.

## Canlı kurla eşleşen demo verisi

[#49](https://github.com/MAKU-VBA-GBT-II/group-c/issues/49) için Ajan 1 başarıyla tamamlandığında, aynı turun JSON’undan bülten tarihini al ve oturuma özel bir sentetik banka CSV’si üret. `$run` ve `$market` değerlerini Çekirdek’in gerçek oturum ve çıktı yollarıyla değiştir.

```powershell
$run = 'runs/OTURUM'
$market = "$run/ajan1-t0.json"
$piyasa = Get-Content -LiteralPath $market -Raw -Encoding utf8 -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
if ($piyasa.veri_turu -ne 'canli' -or -not $piyasa.kurlar) {
    throw 'Canlı TCMB kur çıktısı gerekli.'
}
$tarihler = @($piyasa.kurlar.tarih | Sort-Object -Unique)
if ($tarihler.Count -ne 5 -or $tarihler[0] -notmatch '^\d{4}-\d{2}-\d{2}$') {
    throw 'Beş TCMB bülten tarihi gerekli.'
}
$gun = $tarihler[-1]
$banka = "$run/banka-demo.csv"
python src/banka_veri_uret.py --baslangic $gun --bitis $gun --doviz-listesi USD,EUR --cikti $banka
if ($LASTEXITCODE -ne 0) { throw 'Demo banka CSV üretimi başarısız.' }
```

Ajan 2’ye `--piyasa` ile aynı canlı JSON’u, Ajan 2 ve Ajan 3’e `--banka` ile aynı sentetik CSV’yi ver. Eşleşme için işlemin bülten saati olan 15.30’da veya sonrasında gerçekleşmesi gerekir. Sabit banka CSV’si, demo CSV’sinden ayrı bir dosya olarak kalır.

## Özgün banka CSV’siyle tarihsel analiz

Depo kökünde Python ile TCMB’nin tarihli XML bültenlerini topla. Arşiv JSON’u ortak mesaj biçimini kullanır. Kontrol kaydı, bulunan bültenleri, HTTP 404 dönen günleri ve diğer okuma hatalarını ayrı listeler.

```powershell
python src/ajan1_tcmb_arsiv.py --baslangic 2026-10-01 --bitis 2026-11-20 --cikti data/ajan1-tcmb-arsiv.json --kayit reports/ajan1-tcmb-arsiv-kaydi.json
```

Tarihsel koşuda Ajan 2’ye arşiv JSON’unu `--piyasa` ile ver ve `--canli-zorunlu --azami-yas-gun 90` kullan. Ajan 3’e analiz çıktısını geçir ve `--azami-yas-gun 90` kullan. Her iki ajan için banka girdisi `data/banka-islemleri.csv` olmalı. Güncel TCMB koşusunda yedi günlük varsayılanı kullan.
