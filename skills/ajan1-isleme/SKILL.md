---
name: ajan1-isleme
description: TCMB kurlarını veya ECB kararını Ajan 1 mesaj biçimine dönüştürür ve doğrular.
---

# Ajan 1 veri işleme

1. [Mesaj biçiminin Ajan 1 → Ajan 2 bölümünü](../../docs/mesaj-bicimi.md) oku.
2. [Teslim komutuyla](../ajan1-teslim/SKILL.md) `src/ajan1_topla.py` betiğini çalıştır. TCMB yolunda bülten tarihi, USD ve EUR alış kuru ve döviz birimi doğrulanır.
3. Her kurda bülten kaynağını ve İstanbul saatiyle üretim zamanını kontrol et. TCMB kurlarının belirlenme saati 15.30’dur. Bu kaynak için `piyasa_olaylari` boş dizidir. ECB modu gerçek karar tarihini ve Frankfurt yayın saatini kullanır.
4. Güncel TCMB çıktısında `veri_turu` değeri `canli` olmalı. Yeniden eskiye beş farklı tarih ve toplam on kayıt bulunmalı. Her tarihte USD ve EUR birer kez bulunmalı. Her `alis_kuru_try.deger` pozitif olmalı. Kaynak URL’sindeki tarih ile `uretim_zamani` ve `tarih` alanlarını karşılaştır.
5. Ajan 2 ile eşleşmeyi kontrol ederken aynı gün ve döviz cinsindeki işlemleri yayın saatine göre ayır. Örneğin 15.29.59’daki işlem için 15.30 bülteni kullanılamaz. 15.30.00’daki işlem için kullanılabilir. Yayından önceki işlemlerde boş referans kur tek başına toplama hatası göstermez.
