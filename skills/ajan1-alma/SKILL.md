---
name: ajan1-alma
description: Ajan 1 için ECB karar arşivindeki canlı piyasa olayını Playwright ile alır.
---

# Ajan 1 veri alma

1. [Kaynak kontrolünü](../../docs/kaynak-kontrolu-ajan1.md) oku.
2. Depo kökünde `python -m pip install playwright tzdata` çalıştır. Varsayılan Chromium için `python -m playwright install chromium` çalıştır. Edge kuruluysa betiğe `--tarayici msedge` verilebilir.
3. [Teslim komutuyla](../ajan1-teslim/SKILL.md) betiği çağır. Arşivin JavaScript ile yüklediği ilk duyurunun tarihini ve bağlantısını alır. `--bekleme-sn` sayfa ve liste adımlarının bekleme sınırını ayarlar. Zaman aşımı, boş liste veya ağ hatasında çıkış kodunu ve hata mesajını Çekirdek’e bildir.
4. Çekirdek Ajan 1’e yöneltilmiş bir red zarfı gönderirse `--red <dosya>` ile gerekçeyi ve sorunlu alanları kayda geçirip ECB’yi yeniden oku.

Kullanılan dosya `src/ajan1_topla.py`, varsayılan çıktı `data/canli-ajan1.json`.
