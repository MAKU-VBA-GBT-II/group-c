# 15 Aralık 2026 — Ajan 3 final provası

Windows 11 (26100), Python 3.13.7. Temiz `main` klonunda (`2dc7486`) başlatıcı ve matris yok. README kurulum adımları için ayrıca [#56](https://github.com/MAKU-VBA-GBT-II/group-c/pull/56) temiz klonu kullanıldı.

| Sürüm | Deneme | Gözlem |
|---|---|---|
| #55 `1e2dceb` | `python -B -m unittest discover -s tests -p test_ajan3_denetim.py` | 30/30 geçti. |
| #55 | Ajan 3 işleme becerisindeki tam CSV komutu, örnek piyasa, eşikler 500000 / 3 / 0.02 | Kod 0, 500 kayıt, 256 açıklanamayan işlem, 53 piyasa ile uyumlu, 191 yetersiz veri. `hesaplama_sinirlari` boş. |
| #55 | Alma becerisindeki bozuk girdi, ayrı boş çıktı yolları | Kod 2, hedef `ajan2`, eksik `$.islemler[0].tutar_try.uretim_zamani`, rapor oluşmadı. |
| #56 `94844c7` | İzole Python ile `python -B -m unittest discover -s tests -v` | 63/63 geçti. [CI](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49591591970) Windows, Ubuntu ve macOS için başarılı. Bu koşu final main kanıtı değildir. |
| Geçici kaynak kopyası | #56 üzerine #58 (`4382b2e`) Ajan 3 kodu ve testleri, kur eşiği testi ve işlevi ile #60 (`aa2b00f`) Ajan 2 medyan kodu ve testi birlikte çalıştırıldı. | Sistem Python’uyla 80/80 geçti. Yerel deneme, birleştirilmiş commit yok. |

Yerel `sahte-acp` ile iki pakette de normal zincir onaylandı. Kontrollü redde `$.islemler[0].analiz_sonucu` Ajan 2’ye döndü, aynı banka girdisiyle tur 1 raporu çıktı. Ayrı sınır testinde Ajan 2 üç kez Ajan 1’e red verdi, iki geri gönderme sonrası kod 2 ve raporsuz duruş doğrulandı. İzin reddinde çıkış 1 oldu.

## Ekip kanıtlarının kontrolü

#56 içindeki `evidence/duyuru-14` kayıtları 14 Aralık koşularına ait. Codex 17, Vibe 29 `tool_call` içeriyor. İkisinde de üç ajan, tur 0 onayı ve araç kimliği taşıyan dört çıktı var. Sekiz dosyanın SHA-256 özeti oturumla eşleşti. Codex kaydında dokuz becerinin adı geçiyor. Vibe’da Ajan 3 okuma yolları maskeli olduğundan üç beceri ayrı ayrı doğrulanamadı.

#55’te iki eski `oturum-paylasim.jsonl` içinde Windows’a özgü mutlak komut yolları bulundu. Özgün kanıtları değiştirmeden koruyun. Final ağacına almadan önce bu kopyaların kapsamını ekipçe çözün. #55’in 28 değişen dosyasında yaygın anahtar kalıpları, e-posta, kullanıcı dizini ve BOM taramasında ek bulgu çıkmadı. Desen taraması tüm kişisel verileri dışlamaz.

## Temiz Windows klonunda gerçek Codex ACP 2.16.0 (#56)

İlk iki kurulum denemesi çakıştı. Birinde pip, diğerinde Chromium indirmesi kod 1 verdi. Aynı klonda bağlantı zaman aşımını geçici olarak `PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT=120000` yapıp `python baslat.py --sadece-kur` komutunu yeniden çalıştırdım. Kurulum tamamlandı. Sonraki kontrolde yeniden kurulum olmadan “Kurulum hazır.” alındı.

```text
python baslat.py --arac codex --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

İlk koşuda (`20261215T175058466729Z-bf468f53`) TCMB bağlantısı sıfırlandı, Ajan 1 çıktısı oluşmadı, zincir kod 1 ile durdu. Aynı toplayıcının tekrar denemesi iki kur aldı. İkinci canlı zincir kod 0 ile bitti. [Özgün kayıt](../evidence/duyuru-14/ajan3-codex/oturumlar/20261215T175411626435Z-77b08563/oturum.jsonl) 11 araç çağrısı, üç izin kararı ve tur 0 onayı içeriyor. Üç adaptör kapanışında komut yayımlama uyarısı görüldü. Dört çıktının araç kimliği ve SHA-256 özeti doğrulandı. Altı dosya baytları korunarak kopyalandı. Oturum SHA-256 özeti `89e2ff7ed57e3caa4cf931366fb4e5c61c04684ab73dc6e25d7fc21cce18332b`.

#56 temel denetim yaptı. Aynı canlı dosyalarla ayrı #55 CLI kontrolünde farklı çalışma dizini göreli kaynak eşleşmesini bozdu ve `$.islemler[0].tutar_try.kaynak` için red alındı. Ajan 2’nin çalıştığı klon kökünde aynı eşikler ve `--tam-csv` ile kod 0, iki uyumlu işlem doğrulandı. Önceki kur ve müşteri geçmişi bulunmadığından oran ve medyan hesaplanamadı. Yeni canlı geri gönderme yapılmadı. Vibe ve Claude için kullanılabilir yerel oturum doğrulanamadı.

Kanıt: skills/ajan3-teslim/SKILL.md becerisini kullanarak Python unittest, PowerShell ve Codex ACP ile ürettim.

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

## Çekirdek final testleri

| Tarih | Test ID / Adı | Beklenen sonuç | Gerçekleşen sonuç | Durum | Notlar |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15 | ACP-14 — Bağımsız temiz klon | Ekip üyesi temiz klasörde kurulumu ve canlı zinciri tamamlar. | Hiranur’un Windows 11 ve Python 3.13.7 provasında 54/54 test ve gerçek Codex ACP zinciri geçti. | Başarılı | [PR #56 prova kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/pull/56#issuecomment-7728702584), commit `d4e2992`. |
| 2026-12-15 | ACP-14 — Üç işletim sistemi | Windows, macOS ve Linux işleri başarılı olur. | Üç iş de başarılı. | Başarılı | [GitHub Actions koşusu](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49360155035), commit `d4e2992`. Bu koşuda ayrı Linux sistem paketi adımı vardı. |
| 2026-12-15 | ACP-57 — Kurulum ve denetim regresyonları | Linux paket kurulumu izin denetiminden geçer, tam hesaplama özgün girdiyi ve ortak eşikleri kullanır. | Windows izole ortamında 62/62 otomatik test ve `baslat.py --sadece-kur` geçti. | Başarılı | Yeni Linux sistem paketi davranışı taklitli regresyonlarla sınandı. Güncellenen GitHub matrisi bekliyor. |
| 2026-12-15 | ACP-55 — Ayrı Ajan 3 sürümüyle entegrasyon | Normal zincir ve kontrollü red sonrası yeniden analiz tam denetim raporu üretir. | Geçici kopyada PR #55 Ajan 3 sürümüyle dört yerel ACP testi geçti. Tur 0 ve tur 1 raporlarında hesaplama denetimi doğrulandı. | Başarılı | Ajan 3 sürümü `1e2dceb`. Kaynak dalda ajan betiği değişmedi. |
| 2026-12-15 | ACP-57 — CSV kodlaması ve teslim taraması | Yeni CSV BOM’suz olmaya devam eder, tarihsel yollar teslim ağacında kalmaz ve özgün final kanıtları korunur. | Windows izole ortamında 63/63 test geçti. İki üreticinin 500 satırlık çıktıları önceki BOM dışında bayt düzeyinde eşleşti. Teslimdeki 12 kanıtın SHA-256 değerleri değişmedi. | Başarılı | 10 tarihsel JSONL doğrulanmış özel yedekleri alındıktan sonra güncel ağaçtan çıkarıldı. |

## Birleşik final provası

| Tarih | Test ID / Adı | Beklenen sonuç | Gerçekleşen sonuç | Durum | Notlar |
|---|---|---|---|---|---|
| 2026-12-16 | FINAL-01 · Yerel entegrasyon | Tüm testler geçer | 84/84 geçti | Başarılı | Windows, main e821544, #58 b757bd7, #61 f3d4f88 ve #56 94844c7 |
| 2026-12-16 | FINAL-02 · Kanıt bütünlüğü | Çekirdek kanıtları korunur | 12/12 SHA-256 özeti eşleşti | Başarılı | evidence/duyuru-14 altındaki Git dosyaları 94844c7 ile karşılaştırıldı. |
| 2026-12-16 | FINAL-03 · [İlk CI](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49646439219) | Üç sistemde tam CSV denetimi geçer | Ubuntu geçti. macOS ve Windows üç medyan örneğinde CSV kaynak yolunu eşleştiremedi. | Başarısız | Test artık CLI ile aynı şekilde dosya yolunu çözüyor. |

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python ve Git ile ürettim.

## 16 Aralık 2026 — Ajan 1 bağımsız final provası

Windows ve Python 3.13.7 üzerinde iki Git arşivini ayrı klasörlere açtım. Mevcut Playwright ortamını kullandım.
Her kopyada depo kökünden `python -m unittest discover -s tests -v` ve [ek eşik betiğini](../reports/ajan1-prova-1612/check.py) çalıştırdım.

| Tarih | Test | Beklenen | Gözlenen | Durum | Not |
|---|---|---|---|---|---|
| 2026-12-16 | A1-58 | Tüm dal testleri geçer | 63/63 | Geçti | #58 b757bd7 |
| 2026-12-16 | A1-63 | Tüm birleşim testleri geçer | 84/84 | Geçti | #63 32c8407, yerel ACP dahil |
| 2026-12-16 | A1-ESIK | İki ajan da mutlak %2 ve üstünde sinyal verir | İki sürümde ayrı ayrı 12/12 | Geçti | 40,02 ve 37,15 bazında iki yön, sınır ve ±0,0001 |
| 2026-12-16 | A1-KUR | USD ve EUR tekil, pozitif ve aynı bültenden | 51,1883 ve 54,885 TRY | Geçti | [Canlı çıktı](../reports/ajan1-prova-1612/ajan1-t0.json) |
| 2026-12-16 | A1-SAAT | 15.30 öncesinde kur kullanılmaz | 241 boş, 259 doğru değer, kaynak ve zaman | Geçti | 500 benzersiz işlem |
| 2026-12-16 | A1-CSV | Eşiklerle tam denetim rapor üretir | 500 kayıt, 269 inceleme, 180 uyumlu, 51 yetersiz veri | Geçti | [Onay](../reports/ajan1-prova-1612/yanit.json) |

#63 çekirdeği TCMB kaynağını ve aynı turun piyasa dosyasını iletiyor. #56 ve #61 ile karşılaştırıldığında 18 kanıt dosyasının Git içeriği değişmemiş. Canlı prova üç CLI ile yapıldı. Yeni gerçek ACP oturumu veya final main koşusu yapılmadı.

```sh
python src/ajan1_topla.py --kaynak tcmb --bekleme-sn 35 --cikti runs/1612/ajan1-t0.json
python src/banka_veri_uret.py --baslangic 2026-12-16 --bitis 2026-12-16 --doviz-listesi USD,EUR --kayit-sayisi 500 --tohum 42 --cikti runs/1612/banka.csv
python src/ajan2_analiz.py analiz --canli-zorunlu --piyasa runs/1612/ajan1-t0.json --banka runs/1612/banka.csv --cikti runs/1612/analiz.json
python src/ajan3_denetim.py --tam-csv --tutar-esigi 500000 --medyan-carpani 3 --kur-degisim-orani 0.02 --piyasa runs/1612/ajan1-t0.json --banka runs/1612/banka.csv --girdi runs/1612/analiz.json --yanit runs/1612/yanit.json --rapor runs/1612/rapor.json
```

Yeni canlı bültenle çalıştırırken CSV tarihlerini bülten tarihine göre değiştir.

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ve Playwright ile ürettim.

## Ajan 1 — Temiz kurulum ve red sonrası canlı prova

16 Aralık 2026, Windows, Python 3.13.7. Temiz klonda main e821544 sürümünde başlatıcı yoktu. Aynı klonda #63 sürümü 32c8407 seçildi. Hazır sanal ortam veya tarayıcı klasörü kopyalanmadı. Bu bir aday sürüm provasıdır.

| Tarih | Test | Beklenen | Gerçekleşen | Durum | Not |
|---|---|---|---|---|---|
| 2026-12-16 | K1 | İzole kurulum ve ikinci açılış | İki çalıştırmada da kurulum hazır | Geçti | İlk indirme için PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT=120000 |
| 2026-12-16 | K2 | Birim ve yerel ACP testleri | 84/84 | Geçti | python -m unittest discover -s tests -v |
| 2026-12-16 | K3 | Örnek veriyi reddet, canlı veri topla | Kod 2, $.veri_turu, yeni turda USD ve EUR | Geçti | [Red](../reports/ajan1-prova-1612/temiz-kurulum/red-t0.json) ve [canlı çıktı](../reports/ajan1-prova-1612/temiz-kurulum/ajan1-t1.json) |
| 2026-12-16 | K4 | 15.30 sınırında kur kullanılmaya başlanır | İki döviz için 15.29.59, 15.30.00, 15.30.01 doğru | Geçti | 6/6 |
| 2026-12-16 | K5 | Tam CSV denetimi | 500/500, 241 boş ve 259 eşleşme | Geçti | [Onay](../reports/ajan1-prova-1612/temiz-kurulum/ajan3-t1.json) |
| 2026-12-16 | K6 | Geçersiz yeniden toplama engellenir | Red dosyasının üzerine yazma ve onay zarfı kullanma kod 1 verdi | Geçti | Red dosyası korundu |

Canlı aşama üç CLI ile yürütüldü. [Prova betiği](../reports/ajan1-prova-1612/prova.py) K3–K5 adımlarını çalıştırır. Gerçek ACP profiliyle yeni oturum yapılmadı.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.
