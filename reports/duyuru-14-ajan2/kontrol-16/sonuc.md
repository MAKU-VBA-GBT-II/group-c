# Ajan 2 teslim kontrolü · 16 Aralık 2026

Birleşik aday 1e859bb üzerinde beş Ajan 2 testi geçti. Çalışma dizini .worktrees/pm14. Ajan 3 tam CSV denetiminde eşikler 500.000 TL, medyanın üç katı ve %2 olarak verildi.

| Girdi | İşlem | Kur eşleşmesi | Tam denetim |
|---|---:|---:|---|
| [Örnek analiz](data/analiz.json) | 500 | 4 | [Onay](data/onay.json) |
| [Codex](codex/analiz.json) | 2 | 2 | [Onay](codex/onay.json) |
| [Vibe](vibe/analiz.json) | 2 | 2 | [Onay](vibe/onay.json) |
| [Ajan 3 Codex](20261215T175411626435Z-77b08563/analiz.json) | 2 | 2 | [Onay](20261215T175411626435Z-77b08563/onay.json) |

Her girdide CSV kimlikleri eksiksiz ve benzersiz. Tutarların ve eşleşen kurların kaynağı ve saat dilimli üretim zamanı doğrulandı. Üç kayıtlı oturum canlı veri zorunluluğuyla yeniden işlendi. Yeni TCMB sorgusu yapılmadı.

[Red zarfı](red.json) eksik üretim zamanını Ajan 1’e bildiriyor. Çıkış kodu 2. [#58](https://github.com/MAKU-VBA-GBT-II/group-c/pull/58) için istenen alan düzeltmesi Ajan 3 teslim yönergesinin 5–7. adımlarında mevcut.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve PowerShell ile ürettim.
