# Ajan 2 · Canlı sunum kartı

## Bir dakikalık anlatım

Ajan 1’in TCMB bültenini alıp önce kaynak, tarih, kur ve üretim zamanı alanlarını kontrol ediyorum. Kaggle’daki SAML-D veri setinden seçtiğimiz 250 USD ve 250 EUR işlemi sentetik. Alış kurları TCMB’nin gerçek bülteninden geliyor. Çekirdek döviz tutarlarını TL’ye çevirip kuruşa yuvarlıyor. Bülten gününe uyarlanan bu işlemlerin her birinde yalnızca o anda yayımlanmış kuru kullanıyorum. İlk eşik 500 bin TL. Müşterinin en az üç önceki işlemi varsa geçmiş tutarların medyanını üçle çarpıp iki eşiğin yüksek olanını seçiyorum. Eşiğe ulaşan işlemleri incelemeye ayırıyorum. Bu karar tek başına suistimal kanıtı oluşturmaz. Ajan 3 aynı verilerle hesapları bağımsız olarak kontrol ediyor.

## Panelde sınama

1. Varsayılan eşikleri koru. Aşağıdaki satırları ek işlemlere yapıştır. USD ek işlemleri aynı sentetik müşteriye aittir.

       USD 180000
       USD 200000
       USD 220000
       USD 550000
       USD 850000

2. Analizi başlat. Her komutun ajanını, dosya yollarını ve eşiklerini kontrol et. İki kurla 505 işlem beklenir.
3. İlk üç tutarın medyanı 200.000 TL olduğu için EK-4 eşiği 600.000 TL olur. 550.000 TL uyumlu kalır. EK-5 için medyan 210.000 TL, eşik 630.000 TL olur. 850.000 TL incelemeye girer. JSON çıktısında EK-4 ve EK-5 kimliklerini göster.
4. 21 Aralık’ta ek satırsız [ön kontrolde](kontrol.json) 433 uyumlu ve 67 inceleme sonucu çıktı. Yeni bültende sayılar değişebilir.

## Kurada diğer roller

- Çekirdek — Komut izni reddedilirse akış durur. İş kuralı reddinde önceki ajana en fazla iki geri gönderme yapılır.
- Ajan 1 — Bülten tarihini, URL’yi ve yayın saatini göster. Önceki bülten yoksa yüzde değişim hesaplanamaz.
- Ajan 3 — Tam CSV kapsamı ve bağımsız hesaplama sonuçlarını göster. Kontrollü red denemesinde hangi alanın geri döndüğünü açıkla.

## Teslim kontrolü

#77 birleşince temiz klonda kurulum ve testleri tekrarla. #75 için panelde varsayılan ayarlarla canlı koşu yap. Oturum kaydında tam_hesaplama_denetimi değerinin true olduğunu, raporda her satırın hesaplama_denetimi içerdiğini ve hesaplama_sinirlari alanını kontrol et. Oturum ve raporu gizlilik kontrolünden sonra kaydet. Test günlüğünü ve final sürümünü doğrulanmış commit ile güncelle.

#76 için dört kişinin katılımı, kura sonucu, sorular, tarih, commit ve oturum yolu kaydedilince #65 kutusunu işaretle.

Kanıt: skills/ajan2-isleme/SKILL.md becerisini kullanarak Python ve PowerShell ile ürettim.
