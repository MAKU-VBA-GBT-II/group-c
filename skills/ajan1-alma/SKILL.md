---
name: ajan1-alma
description: Ajan 1 için ECB karar arşivindeki canlı piyasa olayını Playwright ile alır.
---

# Ajan 1 veri alma

1. [Kaynak kontrolünü](../../docs/kaynak-kontrolu-ajan1.md) oku.
2. Depo kökünde `python -m pip install playwright tzdata` çalıştır. Varsayılan Chromium için `python -m playwright install chromium` çalıştır. Edge kuruluysa betiğe `--tarayici msedge` verilebilir.
3. `python src/ajan1_topla.py` komutunu çalıştır. Arşivin JavaScript ile yüklediği ilk duyurunun tarihini ve bağlantısını alır. HTTP veya sayfa hatasında çalıştırmayı başarısız olarak bildir.

Kullanılan dosya `src/ajan1_topla.py`, varsayılan çıktı `data/canli-ajan1.json`.
