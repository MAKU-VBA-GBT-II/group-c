# Duyuru 14 · Ajan 2 birleşim provası

15 Aralık 2026 · Windows · Python 3.13.7

[`219dda3` sürümünde tekrar çalıştırılan 80 testin sonuçları](testler-80.txt) · 80 başarılı, 0 atlandı. Bu dal yalnızca birleşim provasını belgeler. Final teslimi için ana daldaki koşuyu esas alın.

Yerel prova sırası `main@2dc7486` → #60 `aa2b00f` → #55 `1e2dceb` → #58 `4382b2e` → #59 `d67dd5e` → #56 `94844c7`. #56 eklenirken yalnızca [test günlüğü](../../tests/test-log.md) çakıştı. Ajan 2 temiz klon kaydı ve #56 tablosu birlikte korundu. Bu sıra kullanılırsa son birleştirmede iki kaydı da saklayın.

- `python -B -m unittest discover -s tests -v` ile 80/80 test geçti. Kuruş sınırı, tam %2 artış ve düşüş, geri gönderme ve tam CSV denetimi kapsamda.
- [Örnek girdi kabulü](kabul14.json) ve [analiz](analiz-prova.json) çıkış kodu 0 verdi. CSV ile aynı 500 benzersiz kimlik ve sayısal alanların kaynak ve üretim zamanları doğrulandı. 256 işlem inceleme gerektirdi, 191 işlemde veri yetersizdi, 53 işlem piyasayla uyumluydu. Örnek girdide 4 işlem referans kurla eşleşti.
- [Ajan 3 tam CSV onayı](onay.json) çıkış kodu 0 verdi. [Bozuk girdi](../../data/ajan2-bozuk-girdi.json) için [red](red-prova.json) kodu 2 ve alan `$.kurlar[0].alis_kuru_try.uretim_zamani`. Analiz, red ve denetim yanıtı mevcut kanıtlarla JSON düzeyinde aynı çıktı.
- [Codex](../../evidence/duyuru-14/codex) ve [Vibe](../../evidence/duyuru-14/vibe) kayıtları kendi CSV dosyalarıyla `--canli-zorunlu` kullanılarak yeniden işlendi. Dört işlemde kaynak klasörü dışında içerik eşleşti. İki `--tam-csv` denetimi de onaylandı. Yeni canlı oturum açılmadı.
- Çalışma ağacında UTF-8 BOM görülmedi. İzlenen JSON ve JSONL dosyalarında taranan kullanıcı dizini ve sk- anahtar kalıpları eşleşmedi.

## Teslim takibi

[#60](https://github.com/MAKU-VBA-GBT-II/group-c/pull/60) ve [#58](https://github.com/MAKU-VBA-GBT-II/group-c/pull/58) için çapraz inceleme, [#55](https://github.com/MAKU-VBA-GBT-II/group-c/pull/55) için yeniden değerlendirme bekleniyor. [#54](https://github.com/MAKU-VBA-GBT-II/group-c/issues/54) kapanışını #58 birleşince doğrulayın. Final main üzerinde üç sistemin test sonuçları ayrıca kontrol edilmeli.

[Alma](../../skills/ajan2-alma/SKILL.md) · [İşleme](../../skills/ajan2-isleme/SKILL.md) · [Teslim](../../skills/ajan2-teslim/SKILL.md)

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve Git ile ürettim.
