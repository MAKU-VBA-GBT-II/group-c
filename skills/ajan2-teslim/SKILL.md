---
name: ajan2-teslim
description: Ajan 2 analiz JSON dosyasını ve gerekçeli red kanıtını ortak biçimde doğrula ve teslim et.
---

# Ajan 2 teslim

## Amaç

Ajan 3’e doğrulanabilir analiz dosyasını ve Ajan 1’e yönelik red kanıtını hazırla.

## Adımlar

1. İşleme becerisindeki komutu çalıştır. Çıkış kodu 0 ise `ajan2.json` dosyasını Ajan 3'e ilet. Kod 2 ise aynı dosyadaki red zarfını Çekirdeğe ilet. Kod 1 yerel CSV veya çıktı hatasıdır. Bu durumda terminaldeki hatayı bildir.
2. JSON dosyasını aç. İşlem kimliklerinin benzersiz olduğunu, her girdinin bir çıktı satırı olduğunu ve sayısal verilerin kaynak ile üretim zamanını taşıdığını kontrol et.
3. Almanın red senaryosundaki çıkış kodunu, sorunlu alanı ve gerekçeyi kontrol et. Rol Issue’suna normal çıktı, red kanıtı, PR ve kullanılan beceri bağlantılarını ekle.

## Dosyalar

`docs/mesaj-bicimi.md`, `data/ajan2-analiz.json` ve `data/ajan2-red.json`.

## Çalıştırma

Depo kökünde Python 3 ile çalıştır.

```powershell
python -m json.tool "$oturum/ajan2.json" > $null
```

## Bağımsız doğrulama

6 Aralık 2026'da Ajan 1'in depodaki gerçek ECB çıktısı (`data/canli-ajan1.json`) Python ile işlendi. 29 Ekim tarihli yayın varsayılan yedi günlük sınırda çıkış kodu 2 ve `$.piyasa_olaylari[0].yayin_zamani` yolu ile reddedildi. Aynı girdi tarihsel doğrulama için açıkça `--azami-yas-gun 45` verilince 500 banka işlemi ve 8 olay eşleşmesi üretti. 500 işlem tutarının tamamı kaynak ve üretim zamanı taşıdı. Bu kayıt bağımsız bir Python çalıştırmasına aittir. Zed ACP üzerinden birleşik koşu kaydı entegrasyon sırasında alınır.

6 Aralık 2026'da [TCMB'nin 4 Aralık bülteni](https://www.tcmb.gov.tr/kurlar/202612/04122026.xml) indirildi. Edge üzerinden toplama denemesi `robots.txt` isteğinde bağlantı kesilince bülten, [Ajan 1'in TCMB dönüştürücüsü](https://github.com/MAKU-VBA-GBT-II/group-c/blob/04dfd3cc27ce26034949cdd82604e4e9ba7be21b/src/ajan1_topla.py) ile `ajan1.json` dosyasına çevrildi. Test için banka CSV'sinin geçici kopyasında yalnız `tarih` sütunu bülten gününe alındı. İşlem saatleri ve döviz kodları korundu.

- `dogrula --canli-zorunlu` ve `analiz --canli-zorunlu` aynı `ajan1.json` dosyasını yedi günlük varsayılan sınırla kabul etti. Girdi SHA-256 değeri `e09bbeca033ef3207ba17f0600623159c5be0e330ba2e69761c8d951f36ac657`.
- Analiz 500 benzersiz işlem ve 238 kur eşleşmesi üretti. Her işlem tutarında kaynak ve üretim zamanı vardı. Ajan 3, `--girdi` ile aynı `ajan2.json` dosyasını okuyup `onay` zarfını ve nihai raporu üretti. Analiz dosyasının SHA-256 değeri geçiş öncesi ve sonrası `6d40678ab496627a2ec14e91bf930d58a8de5bce06c671a5241064c391469a8b` olarak doğrulandı.

Melih'in Zed ACP çalıştırma kaydı yayımlandığında oturum ve tur kimliğini, Ajan 1'in çıktı yolunu, Ajan 2'nin `--piyasa` ve `--cikti` yollarını ve Ajan 3'ün `--girdi` yoluyla onay zarfını karşılaştır. Yukarıdaki dosya geçişi doğrudan Python komutlarıyla doğrulandı.
