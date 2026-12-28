# 23 Aralık 2026 işlem tutarları

![500 işlemin kutu grafiği ve yakın görünümü](kutu-grafigi.png)

Kutu, işlemlerin ortadaki yarısını gösterir. Koyu çizgi ortancadır. Bıyıklar, kutunun her iki ucundan en fazla 1,5 kutu genişliği uzaktaki son işlemde biter. Turuncu noktalar bu aralığın dışındadır. Alttaki görünüm aynı grafiğin yakınlaştırılmış hâlidir.

[23 Aralık koşusundaki CSV](../runs/20261223T222119276120Z-578e1de4/sentetik-demo-banka-t0.csv) dosyasının `islem_tutari_try` sütunundaki 500 tutar kullanıldı. [Python kodu](../src/kutu_grafigi.py) Matplotlib gerektirir. Depo kökünde `python src/kutu_grafigi.py` çalıştırıldığında grafik yenilenir ve aykırı işlemler tutarlarıyla birlikte listelenir.
