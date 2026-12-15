---
name: ajan3-alma
description: Ajan 2 JSON çıktısını ve banka CSV'sini al, sözleşme ve kaynak tutarlılığını doğrula.
---

# Ajan 3 alma

## Amaç

Ajan 2 analizini denetim için kabul et veya ilk sorunlu alanı gerekçesiyle Ajan 2'ye geri gönder.

## Adımlar

1. `docs/mesaj-bicimi.md` dosyasındaki Ajan 2 → Ajan 3 bölümünü oku. Ajan 2'nin analiz dosyasını ve analizde kullandığı banka CSV'sini seç.
2. Python betiğini çalıştır. Betik zorunlu alanları, JSON türlerini, benzersiz anahtarları, en az bir işlem bulunduğunu, işlem kimliğini, döviz cinsini ve TRY tutarını kontrol eder. Tutarın kaynağı ve zamanı banka kaydıyla eşleşmelidir.
3. Kur bülteni işlem anına kadar, aday olaylar ise işlemden önce yayımlanmış olmalıdır. Canlı piyasa kaynakları için İstanbul takviminde varsayılan azami yaş yedi gündür. Tarihsel örnekler bu takvim sınırından muaftır.
4. Çıkış kodu 2 ve red zarfı varsa zarfı Ajan 2'ye iletilecek çıktı olarak sakla. Çıkış kodu 1 ise yerel dosya veya yazma hatasını incele. Onay ile tamamlanan çalıştırmada betik işleme adımını da yürütür.

Çekirdek zincirinde bağımsız hesaplama denetimi desteklendiğinde, Ajan 2’nin kullandığı özgün piyasa dosyası `--piyasa` ile gelir. `--tutar-esigi`, `--medyan-carpani`, `--kur-degisim-orani` ve `--azami-yas-gun` değerlerini Çekirdek her iki role de aynı verir. Zincirin tüm sentetik CSV’yi işlediği koşuda `--tam-csv` kullanılır. [Çekirdek entegrasyonu](../../docs/cekirdek-acp.md#ajan-3-tam-hesaplama-denetimi)

## Kullanılan dosyalar

`docs/mesaj-bicimi.md`, `data/banka-islemleri.csv`, `data/ornek-ajan2.json`, `data/ajan2-analiz.json`, `data/ajan3-bozuk-girdi.json`, `src/ajan3_denetim.py`.

## Çalıştırma

Depo kökünde çalıştır. Yeni çıktı yolları kullan.

```powershell
python src/ajan3_denetim.py --girdi data/ajan3-bozuk-girdi.json --yanit red-deneme.json --rapor red-rapor-deneme.json
```
