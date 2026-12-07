# Çekirdek ve Arayüz test kaydı

| Tarih | Test ID / Adı | Beklenen sonuç | Gerçekleşen sonuç | Durum | Notlar |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | ACP-01 — Referans kur | Yanlış gün ve farklı döviz reddedilir, doğru İstanbul günü ve döviz kabul edilir. | Üç regresyon testi geçti. | Başarılı | Gün sınırı UTC ve İstanbul saatleriyle sınandı. |
| 2026-12-07 | ACP-02 — Demo veri aktarımı | Ajan 2 canlı bayrakla çalışır, iki ajan aynı CSV ve SHA-256 değerini kullanır, değişen CSV ve sıfır eşleşme reddedilir. | Zincir testlerinde tüm koşullar doğrulandı. | Başarılı | Geçici oturum dosyaları kullanıldı. |
| 2026-12-07 | ACP-03 — Red akışı | Hedef ajan yeniden çalışır ve en fazla iki geri gönderme yapılır. | Her iki hedef, tur sınırı ve gerçek Ajan 2/Ajan 3 betikleriyle kod 2 → yeniden analiz → kod 0 akışı geçti. | Başarılı | Betik testinde kontrollü bülten kullanıldı. |
| 2026-12-07 | ACP-04 — İzin ve kapanış | Bir defalık ACP kararı işlenir. Normal kapanış ile süreç hatası ayrı kaydedilir. | İzin, red, zamanlama ve süreç çıkış kodu testleri geçti. | Başarılı | Çevrimdışı ACP iletişim testleri. |
| 2026-12-07 | ACP-05 — Tüm otomatik testler | Test keşfindeki tüm testler geçer. | 44/44 geçti. | Başarılı | `python -B -m unittest discover -s tests -v` |

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ile ürettim.
