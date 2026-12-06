---
name: ajan1-teslim
description: Ajan 1 canlı JSON çıktısını ve çalıştırma kanıtını Ajan 2 teslimi için kontrol eder.
---

# Ajan 1 veri teslimi

1. Depo kökünde `python src/ajan1_topla.py --tarayici msedge --cikti runs/demo/ajan1-t0.json` çalıştır. Windows’ta Edge ve kullanılan Python ortamında Playwright ile tzdata kurulu olmalı. Çekirdek kendi oturum kimliğini ve tur numarasını dosya yoluna verir.
2. Ajan 1’e yöneltilmiş red alınırsa `python src/ajan1_topla.py --tarayici msedge --red runs/demo/red-t0.json --cikti runs/demo/ajan1-t1.json` çalıştır. Tur sayısını Çekirdek yönetir.
3. Çıkış kodu sıfırsa o turun JSON’unu aç ve [mesaj sözleşmesine](../../docs/mesaj-bicimi.md) göre `veri_turu`, `kurlar` ve `piyasa_olaylari` alanlarını kontrol et. Sıfır dışı kodu toplama hatası olarak kaydet ve akışı durdur.
4. Çekirdek, çalıştırılan komutu, terminal özetini ve çıktı yolunu oturum kaydına ekler. Ajan 2’ye aynı turda üretilen JSON yolunu verir.

Varsayılan TCMB çıktısını Ajan 2 ve Ajan 3’ün yedi günlük ayarıyla kullan. Aynı gün kur eşleşmesi göstermek için sentetik banka CSV’sindeki işlem tarihlerini ve saatlerini gerçek bültenin geçerli olduğu zamanla hizala. Eski tarihli ECB demosunu `--kaynak ecb` ile seç.
