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
