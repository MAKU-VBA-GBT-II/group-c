---
name: ajan3-alma
description: Ajan 2 JSON çıktısını ve banka CSV'sini al, sözleşme ve kaynak tutarlılığını doğrula.
---

# Ajan 3 alma

## Amaç

Ajan 2 analizini denetim için kabul et veya ilk sorunlu alanı gerekçesiyle Ajan 2'ye geri gönder.

## Adımlar

1. `docs/mesaj-bicimi.md` dosyasındaki Ajan 2 → Ajan 3 bölümünü oku. Ajan 2'nin analiz dosyasını ve analizde kullandığı banka CSV'sini seç.
2. Python betiğini çalıştır. Betik zorunlu alanları, JSON türlerini, benzersiz anahtarları, en az bir işlem bulunduğunu, işlem kimliğini, döviz cinsini ve özgün tutarı kontrol eder. Tutarın kaynağı ve zamanı banka kaydıyla eşleşmelidir.
3. Kur bülteni işlem anına kadar, aday olaylar ise işlemden önce yayımlanmış olmalıdır. Canlı piyasa kaynakları için İstanbul takviminde varsayılan azami yaş yedi gündür. Tarihsel örnekler bu takvim sınırından muaftır.
4. Çıkış kodu 2 ve red zarfı varsa zarfı Ajan 2'ye iletilecek çıktı olarak sakla. Çıkış kodu 1 ise yerel dosya veya yazma hatasını incele. Onay ile tamamlanan çalıştırmada betik işleme adımını da yürütür.
5. Tam hesaplama denetimi için aynı koşunun banka CSV'sini ve Ajan 2'nin kullandığı özgün piyasa JSON'unu ver. Döviz oturumunda yalnız açıkça verilen `--usd-esigi` ve `--eur-esigi` seçeneklerini aktar. Eski TL eşiğini bu oturuma katma. Ajan 2 komutundan etkin tutar eşiğini, medyan çarpanını ve kur değişim eşiğini doğrula. Ajan 2 tüm CSV'yi işlediyse `--tam-csv` kullan.
6. Tam CSV denetiminde veya tutar eşiği ve medyan çarpanı birlikte verildiğinde her banka kaydında `musteri_id` bulunmalıdır. Boş ya da yalnızca boşluk içeren kimlik yerel girdi hatasıdır. Çıkış kodu 1 olur, yanıt ve rapor üretilmez.

Eski ACP ve Çekirdek çağrıları ek argüman gerektirmez. Piyasa dosyası veya koşu parametreleri sağlanmadığında denetim eldeki kontrolleri uygular ve kapsamadığı hesaplamaları raporda belirtir. Piyasa dosyası açıkça verilmiş ancak okunamıyor veya geçersizse çıkış kodu 1 döner. Bu yerel girdi hatasında Ajan 2'ye red gönderilmez.

Çekirdek zincirinde bağımsız hesaplama denetimi desteklendiğinde, Ajan 2’nin kullandığı özgün piyasa dosyası `--piyasa` ile gelir. `--tutar-esigi`, `--medyan-carpani`, `--kur-degisim-orani` ve `--azami-yas-gun` değerlerini Çekirdek her iki role de aynı verir. Zincirin tüm sentetik CSV’yi işlediği koşuda `--tam-csv` kullanılır. [Çekirdek entegrasyonu](../../docs/cekirdek-acp.md#ajan-3-tam-hesaplama-denetimi)

## Kullanılan dosyalar

`docs/mesaj-bicimi.md`, `data/banka-islemleri.csv`, `data/ornek-ajan1.json`, `data/ornek-ajan2.json`, `data/ajan2-analiz.json`, `data/ajan3-bozuk-girdi.json`, `src/ajan3_denetim.py`.

## Çalıştırma

Ajan 2’nin çalıştığı depo kökünden başlat. Göreli tutar kaynağı bu dizine göre çözülür. Yeni çıktı yolları kullan. Depo kökünde etkin sanal ortamın `python` komutunu kullan. Ortam etkin değilse komutun başındaki `python` yerine Windows’ta `.venv/Scripts/python.exe`, macOS ve Linux’ta `.venv/bin/python` yaz.

```text
python src/ajan3_denetim.py --girdi data/ajan3-bozuk-girdi.json --yanit red-deneme.json --rapor red-rapor-deneme.json
```
