# Ajan 1 canlı kaynak kontrolü

30 Kasım 2026 tarihinde [ECB para politikası karar arşivi](https://www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html) incelendi. Karar listesi ilk HTML’de boş bir kapsayıcı olarak geliyor. Playwright arşivin JavaScript ile yüklenen kayıtlarını okuyor.

[ECB robots.txt](https://www.ecb.europa.eu/robots.txt) arşiv ve yıl listesine izin veriyor ve beş saniyelik istek aralığı belirtiyor. Betik erişim kurallarını her çalıştırmada yeniden okuyor. [ECB kullanım şartları](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) bilginin doğru aktarılmasını ve ECB’nin kaynak olarak belirtilmesini istiyor. Çıktı duyuru URL’sini ve özgün bir kısa açıklamayı içeriyor.

Yayın tarihi arşiv kaydından, 14.15 Frankfurt saati arşivde belirtilen yayın takviminden alınır. Bu çalıştırma yalnızca ECB piyasa olayını kapsar. Mesaj sözleşmesi kur listesi için boş diziye izin verir.

## Çalıştırma kaydı

- Araç Codex terminali, Python Playwright ve Microsoft Edge.
- Komut `python src/ajan1_topla.py --tarayici msedge`.
- 30 Kasım 2026 saat 14.42 UTC’de tarayıcı, dinamik 2026 listesini yükledi ve 29 Ekim kararını okudu.
- [Canlı JSON çıktısı](../data/canli-ajan1.json) bir olay içeriyor. Olayın tarihi ve duyuru bağlantısı [ECB karar kaydına](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp261029~9a493adf17.en.html) karşılık geliyor.
