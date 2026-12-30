# Ajan 1 canlı kaynak kontrolü

30 Kasım 2026 tarihinde [ECB para politikası karar arşivi](https://www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html) incelendi. Karar listesi ilk HTML’de boş bir kapsayıcı olarak geliyor. Playwright arşivin JavaScript ile yüklenen kayıtlarını okuyor.

[ECB robots.txt](https://www.ecb.europa.eu/robots.txt) arşiv ve yıl listesine izin veriyor ve beş saniyelik istek aralığı belirtiyor. Betik erişim kurallarını her çalıştırmada yeniden okuyor. [ECB kullanım şartları](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) bilginin doğru aktarılmasını ve ECB’nin kaynak olarak belirtilmesini istiyor. Çıktı duyuru URL’sini ve özgün bir kısa açıklamayı içeriyor.

Yayın tarihi arşiv kaydından, 14.15 Frankfurt saati arşivde belirtilen yayın takviminden alınır. Bu çalıştırma yalnızca ECB piyasa olayını kapsar. Mesaj sözleşmesi kur listesi için boş diziye izin verir.

## Çalıştırma kaydı

- Araç Codex terminali, Python Playwright ve Microsoft Edge.
- Komut `python src/ajan1_topla.py --tarayici msedge`.
- 30 Kasım 2026 saat 14.42 UTC’de tarayıcı, dinamik 2026 listesini yükledi ve 29 Ekim kararını okudu.
- [Canlı JSON çıktısı](../data/canli-ajan1.json) bir olay içeriyor. Olayın tarihi ve duyuru bağlantısı [ECB karar kaydına](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp261029~9a493adf17.en.html) karşılık geliyor.
- Hiranur’un ChatGPT hesabıyla yapılan Codex CLI çalıştırmasının başarı satırı [Ajan 1 teslim kaydında](https://github.com/MAKU-VBA-GBT-II/group-c/issues/36#issuecomment-7282827156) yer alıyor.

## Ajan 2 tarihsel demo teslimi

ECB olayının yayın tarihi 29 Ekim 2026’dır. 30 Kasım’daki tarihsel demoda kayıt 32 günlük olduğu için Ajan 2’nin varsayılan 7 günlük eşiğini aşar. Bu örneği doğrulamak için yalnızca demo komutunda 45 günlük üst sınır kullanılır. Kaynak yayın zamanı ve Ajan 2’nin varsayılanı korunur. Düzenli çalışmalar için kabul edilecek güncellik sınırı ekipçe kararlaştırılır.

Ajan 2 betiği [PR #38’den](https://github.com/MAKU-VBA-GBT-II/group-c/pull/38) erişilebilir. Betiğin bulunduğu depo kökünde çalıştırılacak komut:

```powershell
python src/ajan2_analiz.py analiz --piyasa data/canli-ajan1.json --banka data/banka-islemleri.csv --azami-yas-gun 45 --cikti (Join-Path ([IO.Path]::GetTempPath()) 'ajan2-ecb-demo.json')
```

Komut 30 Kasım 2026’da Ajan 2’nin `ed18761` sürümüyle doğrulandı. 500 işlem analiz edildi, 8 işlem için ECB olayı eşleşti.

## İnşa Haftası 2 doğrulaması

6 Aralık 2026 saat 13.19 UTC’de Ajan 1’e yöneltilmiş bir test red zarfıyla Python, Playwright ve Edge üzerinden ECB yeniden okundu. Betik gerekçe ile sorunlu alanı terminale yazdı ve yeni canlı JSON üretti. ECB listesindeki ilk karar yine 29 Ekim tarihliydi. Ajan 2’nin 45 günlük tarihsel demo ayarı güncel çalıştırmanın JSON’uyla 500 işlemi analiz etti ve 8 eşleşme üretti.

Çekirdek çağırma komutu, red zarfı girişi ve oturuma özel dosya yolları [Ajan 1 teslim becerisinde](../skills/ajan1-teslim/SKILL.md) yer alır. Bu doğrulama terminalde doğrudan Python çalıştırmasıyla yapıldı. Çekirdek üzerinden Zed ACP oturum kaydı bütünleştirme sırasında alınır.

## Güncel akış için TCMB bülteni

Varsayılan kaynak [TCMB gösterge kur bülteni](https://www.tcmb.gov.tr/kurlar/today.xml). Playwright bülteni Edge içinde açar ve XML yanıtını okur. 6 Aralık kontrolünde TCMB `robots.txt` HTTP 404 döndürdü. Betik bu durumda beş saniye bekleyip bülteni açar. TCMB’nin kullanım şartları ve kaynak gösterme koşulu [önceki kaynak kaydında](kaynak-kontrolu-duyuru10.md) yer alır. Kurun üretim zamanı bülten tarihi ile TCMB’nin [kur belirleme saati](https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB%2BTR/Main%2BMenu/Temel%2BFaaliyetler/Doviz%2BEfektif/Doviz%2Bve%2BEfektif%2BPiyasalari/Gosterge%2BNiteligindeki%2BKurlar) kullanılarak yazılır.

6 Aralık 2026 saat 14.14 UTC’de canlı toplama, saat 14.15 UTC’de Ajan 1’e yöneltilmiş test red zarfıyla yeniden toplama başarılı oldu. [4 Aralık bülteni](https://www.tcmb.gov.tr/kurlar/202612/04122026.xml) USD ve EUR alış kurlarını sağladı. Mevcut banka CSV’siyle Ajan 2 analizi ve Ajan 3 onayı varsayılan yedi günlük ayarla tamamlandı. Bülten tarihiyle aynı güne ayarlanan 500 sentetik USD/EUR işleminin 259’u, bültenin belirlenme saatinden sonra gerçekleşti ve kurla eşleşti. Ajan 3 bu çıktıyı da onayladı. Bu kontroller Python komutlarıyla yapıldı.

7 Aralık 2026 saat 00.36 Türkiye saatiyle [#49](https://github.com/MAKU-VBA-GBT-II/group-c/issues/49) için yeni bir canlı çekim yapıldı. Bülten tarihi JSON’dan okunarak oturuma özel sentetik banka CSV’si oluşturuldu. Aynı CSV ile Ajan 2 500 işlemde 259 referans kur eşleşmesi üretti ve Ajan 3 onay verdi. [Çekirdek için komutlar](../skills/ajan1-teslim/SKILL.md) ve dosya yolları teslim becerisinde yer alır.
