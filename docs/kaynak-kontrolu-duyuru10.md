# Duyuru 10 kaynak kullanimi inceleme kaydi

**Kontrol tarihi:** 2026-11-26

## TCMB

- Veri adresi: https://www.tcmb.gov.tr/kurlar/today.xml
- Resmi kullanim sartlari: https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Bottom+Menu/Diger/Kullanim+Sartlari
- Sonuc: TCMB, bilgilerin kaynak gosterilerek yayimlanabilecegini; ticari kullanim icin yazili izin gerektigini belirtiyor.
- robots.txt: https://www.tcmb.gov.tr/robots.txt adresinin icerigi bu incelemede dogrulanamadi. Otomatik isteklerden once dogrudan kontrol edilip izin verilen yollar kayda alinmalidir.

## KAP

- Bildirim arama sayfasi: https://kap.org.tr/tr/bildirim-sorgu
- Resmi telif ve kullanim bildirimi: https://kap.org.tr/tr/icerik/Diger/telif-hakki-ve-cekince-ihbari
- Sonuc: KAP bilgileri bilgi edinme amaciyla kullanilabilir; bildirim onceden yazili izin olmadan kopyalama, dagitma veya ileride kullanilmak uzere saklama kisitlari iceriyor. Bu nedenle ekip KAP verisini otomatik olarak toplama veya saklama yontemini netlestirmeden tarama yapmamalidir.
- robots.txt: https://kap.org.tr/robots.txt adresinin icerigi bu incelemede dogrulanamadi. Tarama oncesinde dogrudan kontrol edilip izin verilen yollar kayda alinmalidir.

## Uygulama notu

robots.txt iceriklerinin dogrulanmadigi acikca isaretlendi; izin verildigi varsayilmadi. Otomatik tarama baslamadan once her iki robots.txt dosyasi kontrol edilmeli, istek araligi belirlenmeli ve kontrol zamani ile arac komutlari oturum kaydina eklenmelidir. KAP kosullari saklama/kopyalama kisitlari getirdiginden, bu kisim ogretim elemani veya KAP yetkilisiyle netlestirilmelidir.

## 30 Kasım 2026 yeniden kontrolü

| Kaynak | İstenen adres | HTTP sonucu |
| --- | --- | --- |
| TCMB | `https://www.tcmb.gov.tr/robots.txt` | 404 |
| KAP | `https://kap.org.tr/robots.txt` | 307 ile `/en/robots.txt` adresine yönlendi, ardından 404 |

Kontrol, her adres için `curl.exe -sSL -i --max-time 10 <adres>` komutuyla yapıldı. Her iki yanıt da HTML hata sayfası döndürdü. İlk incelemede bağlantısı verilen resmî kullanım şartları yeniden okundu ve yukarıdaki koşullar doğrulandı. KAP verisinin kopyalanması, dağıtılması veya saklanması yazılı izne bağlıdır.
