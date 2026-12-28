---
name: ajan1-alma
description: Ajan 1 için TCMB gösterge kurlarını veya ECB kararını Playwright ile alır.
---

# Ajan 1 veri alma

1. [Kaynak kontrolünü](../../docs/kaynak-kontrolu-ajan1.md) oku.
2. Depo kökünde `python baslat.py --sadece-kur` çalıştır. Başlatıcı Playwright, tzdata ve Chromium’u izole `.venv` altında hazırlar. Linux’ta eksik Chromium sistem paketlerinin kurulumunu onay vermeden önce incele. Üç ajanlı zincir için `python baslat.py` çalıştır. Çekirdek, Ajan 1’e bu ortamdaki Python’u ve Chromium’u iletir.
3. [Teslim komutuyla](../ajan1-teslim/SKILL.md) betiği çağır. Güncel TCMB bülteninden başlayarak önceki dört yayın gününü de topla. Hafta sonlarını ve HTTP 404 dönen günleri atla. Diğer HTTP hatalarında eksik çıktı yayımlama. `--kaynak ecb` tarihsel karar demosunu seçer. `--bekleme-sn` bekleme sınırını ayarlar. Zaman aşımı, boş veri veya ağ hatasında çıkış kodunu ve hata mesajını Çekirdek’e bildir.
4. Çekirdek Ajan 1’e yöneltilmiş bir red zarfı gönderirse `--red <dosya>` ile gerekçeyi ve sorunlu alanları kayda geçirip seçili kaynağı yeniden oku.

Kullanılan dosya `src/ajan1_topla.py`, varsayılan çıktı `data/canli-ajan1.json`.
