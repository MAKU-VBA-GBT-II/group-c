# Ajan 2 · Beş bültenle döviz teslimi

28 Aralık 2026 · Windows · [#97](https://github.com/MAKU-VBA-GBT-II/group-c/pull/97) yerel sürümü `af62d6b` ile [#98](https://github.com/MAKU-VBA-GBT-II/group-c/pull/98) sürümü `45375f4` geçici bir çalışma dizininde çakışmasız birleştirildi. 142 test geçti.

## Sonuç

Ajan 1’in [21–25 Aralık tarihli kayıtlı 10 kuru](https://github.com/MAKU-VBA-GBT-II/group-c/blob/45375f4/reports/ajan1-93/ajan1.json) ve [500 özgün işlem](../data/saml-d-500.csv) kullanıldı. Deneme işlem saatleri son bültenin yayınından başlayarak birer saniye arayla üretildi. Tutarlar çevrilmedi.

| Para birimi | 24 Aralık | 25 Aralık | Mutlak değişim | Uyumlu | İnceleme |
|---|---:|---:|---:|---:|---:|
| USD | 51,4146 | 51,4565 | %0,08149 | 241 | 9 |
| EUR | 54,9335 | 55,0730 | %0,25394 | 244 | 6 |

İki değişim de %2 eşiğinin altında kaldı. Ajan 2 ve Ajan 3 komutları ayrı süreçlerde çalıştı. Ajan 3 tam CSV denetimi 500 işlemde onay verdi. Her satırda önceki kur ve değişim oranı mevcut, `hesaplama_sinirlari` boş. Eski TL alanını arayan denetimdeki hata düzeltildi. Yanlış döviz, tutarsız karar ve ek TL alanı olumsuz testlerde reddedildi.

## Tekrar

Birleşik dosyalarla depo kökünden çalıştırın.

```powershell
python tests/ajan2_bulten_kontrol.py reports/ajan1-93/ajan1.json
python -m unittest discover -s tests
```

Kontrol betiği geçici CSV kullanır. Sonuçları yeniden üretmek için güncel beş bültenle yolu değiştirin. Aynı arşivle tarihsel karşılaştırma gerekiyorsa yalnız yerel tekrarda `--azami-yas-gun` parametresini arşivin gerçek yaşına uygun verin. 21 Aralık kaydı 28 Aralık’ta yedi günlük sınırdadır. 29 Aralık’ta aynı kayıt varsayılan ayarda reddedilir. Uzun tatillerde otomatik süre uzatma yapılmaz.

## Entegrasyon sınırı

Doğrudan Python testi yeni bir ACP veya web paneli koşusu değildir. Mevcut Çekirdek eski tek eşik seçeneğiyle TL uyumluluk yolunu kullanıyor. Yeni akış için Çekirdek ve panelin `doviz_tutari`, `doviz_cinsi`, `gecmis_medyan`, `islem_esigi` alanlarına geçmesi gerekiyor. İki ajana aynı döviz eşiklerini ve aynı yaş sınırını iletin. Güncel ana dalda onaylı canlı koşu ve ekip provası ayrıca doğrulanmalı.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve unittest ile ürettim.
