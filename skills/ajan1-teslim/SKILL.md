---
name: ajan1-teslim
description: Ajan 1 canlı JSON çıktısını ve çalıştırma kanıtını Ajan 2 teslimi için kontrol eder.
---

# Ajan 1 veri teslimi

1. `python src/ajan1_topla.py` çalıştır ve zaman damgalı terminal özetini kaydet.
2. `python -m json.tool data/canli-ajan1.json` ile dosyayı aç. [Mesaj sözleşmesine](../../docs/mesaj-bicimi.md) göre `veri_turu`, `kurlar` ve `piyasa_olaylari` alanlarını kontrol et.
3. Başarılı çalıştırmanın `data/canli-ajan1.json` dosyasını ve araç bilgisini teslim PR’ına ekle. Teslim kanıtında kullandığın aracı ve skill’i belirt.
