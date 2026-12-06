---
name: ajan1-isleme
description: TCMB kurlarını veya ECB kararını Ajan 1 mesaj biçimine dönüştürür ve doğrular.
---

# Ajan 1 veri işleme

1. [Mesaj biçiminin Ajan 1 → Ajan 2 bölümünü](../../docs/mesaj-bicimi.md) oku.
2. [Teslim komutuyla](../ajan1-teslim/SKILL.md) `src/ajan1_topla.py` betiğini çalıştır. TCMB yolunda bülten tarihi, USD ve EUR alış kuru ve döviz birimi doğrulanır.
3. Her kurda bülten kaynağını ve İstanbul saatiyle üretim zamanını kontrol et. TCMB kurlarının belirlenme saati 15.30’dur. Bu kaynak için `piyasa_olaylari` boş dizidir. ECB modu gerçek karar tarihini ve Frankfurt yayın saatini kullanır.
