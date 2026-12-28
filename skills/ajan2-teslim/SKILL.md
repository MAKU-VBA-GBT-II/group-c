---
name: ajan2-teslim
description: CSV ile JSON arasında kimliği, döviz kodunu, özgün tutarı, kaynağı ve zamanı karşılaştır. Gerekçeli sonucu Ajan 3’e hazırla.
---

# Ajan 2 teslim

## Amaç

Ajan 3’e doğrulanabilir analiz dosyasını ve Ajan 1’e yönelik red kanıtını hazırla.

## Adımlar

1. İşleme becerisindeki komutu çalıştır. Çıkış kodu 0 ise Çekirdeğin belirttiği `ajan2-t<N>.json` dosyasını Ajan 3'e ilet. Kod 2 ise aynı dosyadaki red zarfını Çekirdeğe ilet. Kod 1 yerel CSV veya çıktı hatasıdır. Bu durumda terminaldeki hatayı bildir.
2. JSON dosyasını aç. İşlem kimliklerinin benzersiz olduğunu, her girdinin bir çıktı satırı olduğunu ve sayısal verilerin kaynak ile üretim zamanını taşıdığını kontrol et.
3. #93 döviz oturumunda CSV ve JSON için her kimliğin `doviz_cinsi` ile `doviz_tutari` değerini karşılaştır. JSON tutarı `deger`, `kaynak` ve `uretim_zamani` taşır. TL tutarı içeren çıktıyı döviz teslimi sayma.
4. Aynı tutarlarda kur değişince kararların sabit kaldığını ve aynı müşterinin USD ile EUR medyanlarının ayrıldığını test et. Arşiv tekrarını yeni canlı koşu olarak sunma.
5. Almanın red senaryosundaki çıkış kodunu, sorunlu alanı ve gerekçeyi kontrol et. Rol Issue’suna normal çıktı, red kanıtı, PR ve kullanılan beceri bağlantılarını ekle.

## Dosyalar

`docs/mesaj-bicimi.md`, oturumun `oturum.jsonl` kaydı, Ajan 2 çağrısındaki banka CSV’si ve `beklenen_cikti` yolundaki analiz veya red zarfı.

## Çalıştırma

Bağımsız kontrolde [işleme](../ajan2-isleme/SKILL.md) adımından sonra aynı PowerShell oturumunda çalıştır. Canlı teslimde özgün çıktıyı kontrol etmek için `$adim.beklenen_cikti` yolunu kullan.

```powershell
python -m unittest discover -s tests -p "test_ajan2*.py"
python -m json.tool "$prova/ajan2.json" > $null
```

## Bağımsız doğrulama

6 Aralık 2026'da Ajan 1'in depodaki gerçek ECB çıktısı (`data/canli-ajan1.json`) Python ile işlendi. 29 Ekim tarihli yayın varsayılan yedi günlük sınırda çıkış kodu 2 ve `$.piyasa_olaylari[0].yayin_zamani` yolu ile reddedildi. Aynı girdi tarihsel doğrulama için açıkça `--azami-yas-gun 45` verilince 500 banka işlemi ve 8 olay eşleşmesi üretti. 500 işlem tutarının tamamı kaynak ve üretim zamanı taşıdı. Bu kayıt bağımsız bir Python çalıştırmasına aittir. Zed ACP üzerinden birleşik koşu kaydı entegrasyon sırasında alınır.

6 Aralık 2026'da [TCMB'nin 4 Aralık bülteni](https://www.tcmb.gov.tr/kurlar/202612/04122026.xml) indirildi. Edge üzerinden toplama denemesi `robots.txt` isteğinde bağlantı kesilince bülten, [Ajan 1'in TCMB dönüştürücüsü](https://github.com/MAKU-VBA-GBT-II/group-c/blob/04dfd3cc27ce26034949cdd82604e4e9ba7be21b/src/ajan1_topla.py) ile `ajan1.json` dosyasına çevrildi. Test için banka CSV'sinin geçici kopyasında yalnız `tarih` sütunu bülten gününe alındı. İşlem saatleri ve döviz kodları korundu.

- `dogrula --canli-zorunlu` ve `analiz --canli-zorunlu` aynı `ajan1.json` dosyasını yedi günlük varsayılan sınırla kabul etti. Girdi SHA-256 değeri `e09bbeca033ef3207ba17f0600623159c5be0e330ba2e69761c8d951f36ac657`.
- Analiz 500 benzersiz işlem ve 238 kur eşleşmesi üretti. Her işlem tutarında kaynak ve üretim zamanı vardı. Ajan 3, `--girdi` ile aynı `ajan2.json` dosyasını okuyup `onay` zarfını ve nihai raporu üretti. Analiz dosyasının SHA-256 değeri geçiş öncesi ve sonrası `6d40678ab496627a2ec14e91bf930d58a8de5bce06c671a5241064c391469a8b` olarak doğrulandı.

## Zed ACP oturum doğrulaması

[Çekirdek PR #47'nin yayımladığı oturumda](https://github.com/MAKU-VBA-GBT-II/group-c/tree/fc336f62d832aa36cdf516020e553cbd76119c74/runs/20261206T205132739604Z-b8cbb6fb) tur 0'da Ajan 1'in yazdığı `ajan1-t0.json` dosyası Ajan 2'ye `--piyasa` ile verildi. Ajan 2'nin `--cikti` ile yazdığı `ajan2-t0.json` dosyasını Ajan 3 `--girdi` ile okudu. Oturum kaydında iki geçişin de dosya yolları ve SHA-256 değerleri eşleşiyor. Ajan 3, Ajan 2'ye yönelik `onay` zarfını ve nihai raporu üretti.

Ajan 2 çıktısında 500 benzersiz işlem var. 256 işlem inceleme gerektiriyor, 51 işlem piyasa ile uyumlu ve 193 işlem yetersiz veri olarak işaretlendi. 500 işlem tutarının tamamı kaynak ve üretim zamanı taşıyor. Depo CSV'si 1 Ekim–20 Kasım 2026 tarihlerini, oturumun TCMB bülteni 4 Aralık 2026 tarihini kapsıyor. Aynı tarih ve para birimine göre çalışan eşleştirme bu girdilerle sıfır referans kur üretti. [Tarih uyumu takibi](https://github.com/MAKU-VBA-GBT-II/group-c/issues/49)

Oturumda kaydedilen Ajan 2 komutu `--canli-zorunlu` seçeneğini içermiyor. PR #46'daki canlı girdi kontrollerinin birleşik koşuda da zorunlu olduğunu göstermek için bu seçenekle yeniden koşu alınmalı.

Yayımlanan `ajan1-t0.json` dosyası, PR #46 sürümündeki Ajan 2'ye `--canli-zorunlu` ile doğrudan Python üzerinden yeniden verildi. Depo CSV'sinde 500 işlem ve sıfır kur eşleşmesi, işlem tarihleri bülten gününe alınmış geçici kopyada 500 işlem ve 238 kur eşleşmesi elde edildi. Ajan 3 her iki analiz dosyasını onayladı. [Ajan 1 PR incelemesi](https://github.com/MAKU-VBA-GBT-II/group-c/pull/45#pullrequestreview-6213356647) · [Çekirdek PR incelemesi](https://github.com/MAKU-VBA-GBT-II/group-c/pull/47#pullrequestreview-6213356818)

## Tarih uyumu doğrulaması

[21 Ekim](https://www.tcmb.gov.tr/kurlar/202610/21102026.xml) ve [19 Kasım](https://www.tcmb.gov.tr/kurlar/202611/19112026.xml) tarihli arşiv bültenleriyle depo CSV'sindeki 500 işlem yeniden analiz edildi. Varsayılan yedi günlük sınır arşiv girdisini reddetti. Bu tarihsel testte açıkça `--azami-yas-gun 90` verildiğinde 14 işlem referans kurla eşleşti. Eşleşen kimlikler, aynı tarihte ve döviz cinsinde, bültenin 15.30 yayım saati veya sonrasında gerçekleşen işlemlerle bire bir örtüştü.

Bu test Ajan 2'nin mevcut tarih eşleştirmesini doğruluyor. #49'un kapatılması için zincirin kullanacağı tarih aralığında arşiv girdisini Ajan 1 sağlamalı ve tarihsel koşu ayrı bir ayarla tekrar çalıştırılmalı.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak PowerShell ve Python ile ürettim.
