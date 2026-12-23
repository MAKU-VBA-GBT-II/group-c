# DQ Test — Test Senaryoları

## Amaç
Banka işlemleri veri hattındaki veri dosyasının yapısını, veri kalitesini ve analiz çıktısını kontrol etmek.

## Test 1 — CSV dosyasının varlığı
- **Kontrol:** `data/banka-islemleri.csv` dosyası mevcut mu?
- **Beklenen sonuç:** Dosya bulunmalı ve okunabilmeli.
- **Durum:** Henüz test edilmedi.

## Test 2 — Satır sayısı
- **Kontrol:** CSV dosyasında başlık satırı dışında 500 kayıt var mı?
- **Beklenen sonuç:** Toplam 500 veri kaydı bulunmalı.
- **Durum:** Henüz test edilmedi.

## Test 3 — Sütun adları
- **Kontrol:** Dosyada beklenen 10 sütun bulunuyor mu?
- **Beklenen sütunlar:** `islem_id`, `tarih`, `musteri_id`, `islem_turu`, `tutar`, `kanal`, `sehir`, `durum`, `musteri_segmenti`, `islem_suresi_sn`.
- **Beklenen sonuç:** Sütun adları ve sıraları doğru olmalı.
- **Durum:** Henüz test edilmedi.

## Test 4 — Veri türleri ve boş değerler
- **Kontrol:** `islem_id` ve `musteri_id` alanları kimlik değerleri içermeli; `tarih` geçerli bir tarih olmalı; `tutar` sayısal, `islem_suresi_sn` tam sayı olmalı. Zorunlu alanlar boş olmamalı.
- **Beklenen sonuç:** Değerler uygun türde olmalı ve zorunlu alanlarda boşluk bulunmamalı.
- **Durum:** Henüz test edilmedi.

## Test 5 — Kategori değerleri
- **Kontrol:** `islem_turu`, `kanal`, `sehir`, `durum` ve `musteri_segmenti` alanlarındaki kategoriler veri sözlüğündeki değerlerle uyumlu mu?
- **Beklenen sonuç:** Tanımsız veya beklenmeyen kategori değerleri bulunmamalı.
- **Durum:** Henüz test edilmedi.

## Test 6 — İşlem kimliklerinin benzersizliği
- **Kontrol:** `islem_id` değerleri tekrarlanıyor mu?
- **Beklenen sonuç:** Her işlem kimliği benzersiz olmalı.
- **Durum:** Henüz test edilmedi.

## Test 7 — Analiz raporunun varlığı
- **Kontrol:** `docs/analiz-g1.md` dosyası mevcut mu ve temel analiz sonuçlarını içeriyor mu?
- **Beklenen sonuç:** Rapor bulunmalı; toplam işlem sayısı, ortalama tutar ve başarılı işlem hacmi gibi temel sonuçlar yer almalı.
- **Durum:** Henüz test edilmedi.

## Genel değerlendirme
Testler çalıştırıldıktan sonra her senaryonun gerçek sonucu kaydedilmeli ve durumu **Başarılı** veya **Başarısız** olarak güncellenmelidir.

## #74 ACP ortamı ve zaman aşımı

Depo kökünde `python -m unittest discover -s tests` çalıştırılır.

| ID | Adım ve girdi | Beklenen |
|---|---|---|
| ACP74-01 | test_anahtarlar ile yedi sağlayıcı değişkenini tanımla | Temiz ortamda hiçbiri bulunmaz |
| ACP74-02 | test_alt_surec_anahtarlari_almaz ile örnek ortam ve ayar dosyasından Python başlat | Anahtarlar aktarılmaz, süre ayarı 12 kalır |
| ACP74-03 | test_sessiz_adaptor ile 0,2 saniye sınırında session/prompt gönder | Süreç kapanır, TimeoutError oluşur ve olay adı, metot, süre kaydedilir |

## Tam rapor denetimi (#79, #82)

`python -m unittest tests.test_cekirdek_zincir tests.test_final_kontrol` komutuyla çalıştırılır.

| ID | Tam denetim girdisi | Beklenen |
|---|---|---|
| ACP79-01 | İlk satırdan denetim_gerekcesi çıkarılır | Çıkış 1, zincir hata ile biter ve alan yolu bildirilir |
| ACP79-02 | İlk satırdan denetim_etiketi çıkarılır | Çıkış 1, zincir hata ile biter ve alan yolu bildirilir |
| ACP79-03 | hesaplama_denetimi.gecmis_medyan_try çıkarılır | Geçmiş boş olsa bile çıkış 1 ve eksik alan yolu |
| ACP79-04 | hesaplama_denetimi.onceki_kur çıkarılır | Önceki kur bulunmasa bile çıkış 1 ve eksik alan yolu |
| ACP79-05 | Önceki işlem sayısı sıfır, medyan ve önceki kur açıkça null | Geçerli raporda onay ve çıkış 0 |
| ACP79-06 | Üç önceki işlemde medyan null, boş kur nesnesi, yanlış etiket veya boş gerekçe ayrı ayrı denenir | Her birinde doğrulama hatası |
| ACP79-07 | Denetim gerekçesi veya etiketi ayrı ayrı null yapılır | Zincir her ikisinde de 1/hata ile durur |
| ACP79-08 | Önceki kur null iken açıklama çıkarılır veya hesaplanmış oran verilir | Eksik açıklama ya da tutarsız oran reddedilir |
| ACP79-09 | 505 işlem kaydındaki bir geçmiş sayısı bir artırılır | CSV ile uyuşmayan sayı reddedilir |
| ACP79-10 | Önceki kur yokken eşik sinyali true yapılır | Sinyal reddedilir |
| ACP79-11 | Medyan ayrı ayrı -1e-500 ve yanlış pozitif 0.00001 yapılır | İkisi de reddedilir |
| ACP79-12 | Aynı müşterinin eşzamanlı iki işlemi ters kimlik sırasıyla verilir | İki işlemin de geçmiş sayısı sıfırdır |
