# Çekirdek ve Arayüz test kaydı

| Tarih | Test ID / Adı | Beklenen sonuç | Gerçekleşen sonuç | Durum | Notlar |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | ACP-01 — Referans kur | Yanlış gün ve farklı döviz reddedilir, doğru İstanbul günü ve döviz kabul edilir. | Üç regresyon testi geçti. | Başarılı | Gün sınırı UTC ve İstanbul saatleriyle sınandı. |
| 2026-12-07 | ACP-02 — Demo veri aktarımı | Ajan 2 canlı bayrakla çalışır, iki ajan aynı CSV ve SHA-256 değerini kullanır, değişen CSV ve sıfır eşleşme reddedilir. | Zincir testlerinde tüm koşullar doğrulandı. | Başarılı | Geçici oturum dosyaları kullanıldı. |
| 2026-12-07 | ACP-03 — Red akışı | Hedef ajan yeniden çalışır ve en fazla iki geri gönderme yapılır. | Her iki hedef, tur sınırı ve gerçek Ajan 2/Ajan 3 betikleriyle kod 2 → yeniden analiz → kod 0 akışı geçti. | Başarılı | Betik testinde kontrollü bülten kullanıldı. |
| 2026-12-07 | ACP-04 — İzin ve kapanış | Bir defalık ACP kararı işlenir. Normal kapanış ile süreç hatası ayrı kaydedilir. | İzin, red, zamanlama ve süreç çıkış kodu testleri geçti. | Başarılı | Çevrimdışı ACP iletişim testleri. |
| 2026-12-07 | ACP-05 — Tüm otomatik testler | Test keşfindeki tüm testler geçer. | 44/44 geçti. | Başarılı | `python -B -m unittest discover -s tests -v` |
| 2026-12-09 | ACP-48 — Kapanış regresyonu | Komut listesi sorgusunun çalışma sırasındaki hatası kaydedilir, kapanışta beklenen kesinti kaydedilmez. | Hedefli adaptör testleri 5/5, Grup C testleri 44/44 geçti. | Başarılı | `skills-changed.test.ts` ve Python unittest. |
| 2026-12-09 | ACP-48 — Normal canlı zincir | Nihai rapor ve üç uyarısız adaptör kapanışı. | Onay, iki kur eşleşmesi ve 3/3 normal kapanış. | Başarılı | `20261209T113612068926Z-cb881c2b` |
| 2026-12-09 | ACP-48 — Kontrollü red | Red sonrası yeniden analiz, onay ve beş uyarısız adaptör kapanışı. | Bir gerekçeli red, yeniden analiz, onay ve 5/5 normal kapanış. | Başarılı | `20261209T113738544505Z-f49e1cbb` |

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ile ürettim.

## 15 Aralık 2026 · Ajan 2 temiz klon provası

Windows 11 (26200), Python 3.13.7 ve Codex ACP 2.15.0 kullanıldı. [#56 sürümü d4e2992](https://github.com/MAKU-VBA-GBT-II/group-c/commit/d4e2992ce1c2687b46b7409ef6cd945656ae455f) boş klasöre klonlandı. Prova Ajan 2 çalışma ortamında Codex yardımıyla yapıldı.

1. README ve bağlantılı çekirdek kılavuzuyla `python baslat.py --sadece-kur` iki kez çalıştırıldı. İlkinde sanal ortam, bağımlılıklar ve Chromium kuruldu. İkincisinde tekrar kurulum yapılmadı.
2. Sanal ortamda `python -B -m unittest discover -s tests -v` ile 54/54 test geçti. Normal zincir, kontrollü geri gönderme ve tur sınırı başarılıydı.
3. `python baslat.py --arac codex --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"` çıkış kodu 0 verdi. Üç rol komutu tek tek onaylandı. 14 Aralık TCMB bültenindeki USD ve EUR ile iki sentetik işlem eşleşti. Ajan 3 tur 0'da onay verdi. Üç adaptör normal kapandı. Beş çıktı özeti SHA-256 ile doğrulandı.

[Özgün oturum](../runs/20261215T083641670214Z-a7564349/oturum.jsonl) · [Ajan 2 analizi](../runs/20261215T083641670214Z-a7564349/ajan2-t0.json) · [Nihai rapor](../runs/20261215T083641670214Z-a7564349/rapor-t0.json)

Ayrı bir klasörde d4e2992 ile #55 ve #54 düzeltmesini içeren 127b0c4 birleştirilerek 69/69 test geçti. Canlı prova d4e2992 üzerinde yapıldı. [Eşik ve 500 işlem denetimi](../reports/duyuru-14-ajan2/teslim.md)

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Codex ACP ve Python ile ürettim.

| Tarih | Test ID / Adı | Beklenen sonuç | Gerçekleşen sonuç | Durum | Notlar |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15 | ACP-14 — Bağımsız temiz klon | Ekip üyesi temiz klasörde kurulumu ve canlı zinciri tamamlar. | Hiranur’un Windows 11 ve Python 3.13.7 provasında 54/54 test ve gerçek Codex ACP zinciri geçti. | Başarılı | [PR #56 prova kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/pull/56#issuecomment-7728702584), commit `d4e2992`. |
| 2026-12-15 | ACP-14 — Üç işletim sistemi | Windows, macOS ve Linux işleri başarılı olur. | Üç iş de başarılı. | Başarılı | [GitHub Actions koşusu](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49360155035), commit `d4e2992`. Bu koşuda ayrı Linux sistem paketi adımı vardı. |
| 2026-12-15 | ACP-57 — Kurulum ve denetim regresyonları | Linux paket kurulumu izin denetiminden geçer, tam hesaplama özgün girdiyi ve ortak eşikleri kullanır. | Windows izole ortamında 62/62 otomatik test ve `baslat.py --sadece-kur` geçti. | Başarılı | Yeni Linux sistem paketi davranışı taklitli regresyonlarla sınandı. Güncellenen GitHub matrisi bekliyor. |
| 2026-12-15 | ACP-55 — Ayrı Ajan 3 sürümüyle entegrasyon | Normal zincir ve kontrollü red sonrası yeniden analiz tam denetim raporu üretir. | Geçici kopyada PR #55 Ajan 3 sürümüyle dört yerel ACP testi geçti. Tur 0 ve tur 1 raporlarında hesaplama denetimi doğrulandı. | Başarılı | Ajan 3 sürümü `1e2dceb`. Kaynak dalda ajan betiği değişmedi. |
| 2026-12-15 | ACP-57 — CSV kodlaması ve teslim taraması | Yeni CSV BOM’suz olmaya devam eder, tarihsel yollar teslim ağacında kalmaz ve özgün final kanıtları korunur. | Windows izole ortamında 63/63 test geçti. İki üreticinin 500 satırlık çıktıları önceki BOM dışında bayt düzeyinde eşleşti. Teslimdeki 12 kanıtın SHA-256 değerleri değişmedi. | Başarılı | 10 tarihsel JSONL doğrulanmış özel yedekleri alındıktan sonra güncel ağaçtan çıkarıldı. |
