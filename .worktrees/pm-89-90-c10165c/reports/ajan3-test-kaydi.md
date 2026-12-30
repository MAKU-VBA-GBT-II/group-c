# Ajan 3 çalışma ve test kaydı

3 Aralık 2026, Grup C çalışma dizini. Komutlar Codex Work oturumunun PowerShell aracından Python 3.13.7 ile çalıştırıldı.

## Onay ve red çalıştırmaları

```powershell
python src/ajan3_denetim.py --girdi data/ornek-ajan2.json --yanit data/ajan3-onay.json --rapor reports/ajan3-nihai-rapor.json
python src/ajan3_denetim.py --girdi data/ajan3-bozuk-girdi.json --yanit data/ajan3-red.json --rapor reports/ajan3-red-raporu.json
```

Komutları yeniden çalıştırırken yeni çıktı yolları kullan.

| Senaryo | Çıkış kodu | Gözlenen sonuç |
| --- | --- | --- |
| Geçerli Ajan 2 örneği | 0 | [Onay zarfı](../data/ajan3-onay.json) ve [nihai rapor](ajan3-nihai-rapor.json) üretildi. İşlem 1237, gerekçesi ve kaynak bilgileriyle inceleme için işaretlendi. |
| Tutarın üretim zamanı eksik | 2 | [Red zarfı](../data/ajan3-red.json) Ajan 2'yi hedefledi ve `$.islemler[0].tutar_try.uretim_zamani` alanını bildirdi. Rapor dosyası oluşmadı. |

## Otomatik doğrulama

```powershell
python -m unittest discover -s tests -p test_ajan3_denetim.py -v
python -m unittest discover -s tests -v
```

Ajan 3'ün 15 testi ve deponun 18 testi geçti. Bayat canlı kur, işlemden sonra yayımlanan kur, işlemle aynı anda yayımlanan olay, banka tutarı ve döviz kodu uyuşmazlığı, boş analiz, çelişkili karar, yinelenen JSON anahtarı ve sonlu olmayan sayı gerekçeli red üretti. Yerel banka dosyası ve çıktı yazma hataları çıkış kodu 1 ile sonuçlandı. Red senaryosunda rapor oluşmadı. Yanıt yazılamadığında yarım onay raporu temizlendi.

## Ajan 2 → Ajan 3 dosya aktarımı

```powershell
$auditDir = Join-Path ([IO.Path]::GetTempPath()) ('group-c-ajan3-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $auditDir | Out-Null
python src/ajan2_analiz.py analiz --piyasa data/ornek-ajan1.json --cikti "$auditDir/ajan2.json"
python src/ajan3_denetim.py --girdi "$auditDir/ajan2.json" --yanit "$auditDir/zincir-onay.json" --rapor "$auditDir/zincir-rapor.json"
```

Her iki komut 0 koduyla tamamlandı. Ajan 2'nin yeniden üretilen çıktısından 500 işlem raporlandı. Komutlardaki geçici dizin yerel çalıştırmada oluşturuldu.

## Elle Codex CLI doğrulaması

Yerel Codex CLI 0.173.0, `codex login status` komutuyla ChatGPT oturumunun etkin olduğunu bildirdi. İnteraktif olmayan elle başlatılan Codex oturumu üç skill dosyasını okudu ve aşağıdaki komutu gerçekten yürüttü. Testler Python betiğini alt süreç olarak çağırdı. Bu oturumun bağlantısı doğrudan Codex CLI ile kuruldu.

```text
python -m unittest discover -s tests -p test_ajan3_denetim.py -v
test_onay_ve_kaynakli_rapor (test_ajan3_denetim.AuditTests.test_onay_ve_kaynakli_rapor) ... ok
test_red_kaniti (test_ajan3_denetim.AuditTests.test_red_kaniti) ... ok
Ran 15 tests in 2.059s
OK
```

Kanıt: `skills/ajan3-alma/SKILL.md`, `skills/ajan3-isleme/SKILL.md` ve `skills/ajan3-teslim/SKILL.md` becerilerini kullanarak Python ile onay ve red zarflarını ve nihai raporu ürettim.
