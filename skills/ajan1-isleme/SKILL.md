---
name: ajan1-isleme
description: ECB duyuru kaydını Ajan 1 piyasa olayı biçimine dönüştürür ve doğrular.
---

# Ajan 1 veri işleme

1. [Mesaj biçiminin Ajan 1 → Ajan 2 bölümünü](../../docs/mesaj-bicimi.md) oku.
2. `python src/ajan1_topla.py` çalıştır. Betikteki `normalize` adımı kaynağın ECB duyuru yolu olduğunu ve tarihin ISO biçiminde okunduğunu doğrular.
3. `data/canli-ajan1.json` içindeki yayın zamanı, olay türü, açıklama ve kaynak URL’sini kontrol et. Saat, ECB’nin duyurduğu 14.15 Frankfurt yayın takviminden gelir. Kur verisi alınmadığında `kurlar` boş dizidir.
