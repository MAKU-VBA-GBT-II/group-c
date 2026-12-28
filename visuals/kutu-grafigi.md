# 23 Aralık 2026 işlem tutarları

![Sunumdaki kutu grafiği. Mor kutu işlemlerin ortadaki yarısını, turuncu noktalar sekiz aykırı işlemi gösteriyor.](kutu-grafigi.png)

Mor kutunun sol kenarı 307.569,08 TL’yi (Q1), sağ kenarı 676.823,12 TL’yi (Q3) gösteriyor. 500 işlemin ortadaki yarısı bu aralıkta. Kutudaki koyu çizgi medyanı gösteriyor (453.788,12 TL). Birkaç yüksek tutar, özellikle de 9.644.090,34 TL’lik işlem, ortalamayı 537.393,16 TL’ye çekiyor.

Bıyıkların nerede biteceğini bulmak için Q1’den 1,5 × IQR çıkarıp Q3’e aynı miktarı ekledik. IQR iki çeyrek arasındaki fark, yani 369.254,04 TL. Bu aralıkta kalan en küçük ve en büyük tutarlar 2.757,62 TL ve 1.224.864,98 TL. Bıyıklar burada bitiyor. Yatay eksen logaritmik, hesaplar ise TL üzerinden yapıldı.

Sağdaki sekiz turuncu nokta aykırı işlemleri gösteriyor. Bunlar SAML-1316, SAML-2412, SAML-5800, SAML-7955, SAML-16670, SAML-16941, SAML-31432 ve SAML-33451.

### Veri ve kod

Grafik, [23 Aralık oturumundaki Ajan 2 çıktısının](../runs/20261223T222119276120Z-578e1de4/ajan2-t0.json) `tutar_try.deger` alanını kullanıyor. Aynı tutarlar [banka CSV’sinde](../runs/20261223T222119276120Z-578e1de4/sentetik-demo-banka-t0.csv) yer alıyor.

Sunum panelinden ayrılan [JavaScript kodunu](../src/kutu_grafigi.js) çalıştırmak için depo kökünde `node src/kutu_grafigi.js` komutunu kullanın. [HTML grafiğini](kutu-grafigi.html) tarayıcıda açıp turuncu noktaların üzerine geldiğinizde işlem kimliğini ve tutarını görebilirsiniz.
