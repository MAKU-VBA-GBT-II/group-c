## 17 Aralık 2026 — Ajan 1 bağımsız main doğrulaması

Windows, Python 3.13.7, main 7485f9953b50ddca537f5fea3461e1689d322d06. Temiz klonda python baslat.py --sadece-kur iki kez başarılı oldu. Playwright indirme zaman aşımı 120000 ms olarak ayarlandı. pip check bağımlılık sorunu bulmadı.

| Kontrol | Sonuç |
|---|---|
| Otomatik test ve yerel ACP | [84/84](testler.txt) |
| Ek eşik örnekleri | [12/12](esik.txt) |
| Kayıt bütünlüğü | [İki özgün kayıtla tam eşleşme, sekiz çıktı özeti doğrulandı](oturum-kontrol.json) |
| Örnek verinin reddi | [Ajan 1’e veri türü bildirildi](red-t0.json) |
| Canlı TCMB | [17 Aralık 12.07 Türkiye saatinde alınan 16 Aralık bülteni](ajan1-t1.json) |
| 15.29.59, 15.30.00 ve 15.30.01 | USD ve EUR için 6/6 |
| Tam CSV | [500 işlem için denetim onayı](ajan3-t1.json), 259 eşleşme ve 241 boş referans |

Koşu kimliği ajan1-20261217T090638837617Z. 04e1ec9 sürümündeki check.py ve prova.py klon dışından çalıştırıldı. Üç ajan komut satırıyla çalıştı. Yeni gerçek ACP oturumu açılmadı. Koşu sonunda final etiketi 72fab55 üzerindeydi. İki sürümün farkı yalnızca runs altındaki iki oturum kopyasıdır.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Python, Playwright ve Git ile ürettim.