## 21 Aralık 2026 · Ajan 2 paneli · #81

Windows üzerinde 98 test geçti. Chromium ile kayıtlı analizler, aynı koşuların Ajan 3 raporlarıyla karşılaştırıldı. Tüm sayfalardaki işlem kimlikleri analiz sırasıyla eşleşti. Her iki raporda da eksik veya fazla kimlik yoktu.

| İşlem | Uyumlu | İnceleme gerekli | Yetersiz veri |
| ---: | ---: | ---: | ---: |
| 500 | 433 | 67 | 0 |
| 505 | 437 | 68 | 0 |

[1440 piksel](../docs/ajan2/ajan2-1440.png) ve [390 piksel](../docs/ajan2/ajan2-390.png) ekranlarda yatay taşma görülmedi. Arama, döviz ve karar filtrelerinin birlikte kullanımı, açılır gerekçe, boş sonuç, hatalı veri ve tur değişimi sınandı. Görüntüler kayıtlı ön kontrolden üretildi. #75 için ayrıca canlı ACP oturumu gerekiyor.

Tarayıcı testi için paneli başlatın. Projenin Playwright ve Chromium kurulumunu kullanarak aşağıdaki komutu kendi adresiniz ve aynı koşuya ait dosyalarla çalıştırın. Test ayrı tarayıcı sekmesinde kayıtlı veri kullanır ve yeni ACP oturumu başlatmaz.

    python tests/ajan2_panel_kontrol.py http://127.0.0.1:8766/ <analiz.json> <rapor.json> --ekran docs/ajan2

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.

## 21 Aralık 2026 · PR #77 ve #78 birlikte

Windows üzerinde 98 test geçti. Varsayılan çevrimdışı zincirde 500 SAML-D işlemi, değişen eşikler ve ek USD satırıyla 501 işlem denetlendi. Chromium’da inceleme filtresi, ikinci sayfa ve 390 / 1440 piksel ekran genişlikleri doğrulandı.

[TCMB ile bağımsız kontrol](../reports/duyuru-14-ajan2/21-aralik/kontrol.json) · 21 Aralık bülteni Ajan 1 betiğiyle alındı. Ajan 2, 500 benzersiz kimliği ve 500 referans kuru eşleştirdi. 433 işlem piyasayla uyumlu, 67 işlem inceleme gerektiriyor. Ajan 3 tam CSV ve hesaplama denetimini onayladı. Tek bültenden önceki kur değişimi hesaplanamaz. Üretim zamanı çıkarılan kopya kod 2 ile reddedildi. Bu doğrudan Python koşusu, #75 için gerekli birleşim sonrası canlı ACP kaydından ayrıdır.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.

## 21 Aralık 2026 · Ajan 2 · #71–#74

Windows, Python 3.13.7. İlk sürümde (5431b0a) 96 test geçti. Çevrimdışı ACP testinde iki kurdan 12 işlem ve iki farklı analiz sonucu üretildi. Ek USD işlemi ve değiştirilmiş üç eşikle 13 satırın tamamı Ajan 3 denetiminden geçti. Ayrıca kuruş yuvarlaması, girişsiz panel açılışı, durdurma, anahtar temizliği ve sessiz adaptörün zaman aşımı sınandı.

Bu koşu sahte ACP adaptörü kullanır. #75 için birleşim sonrası temiz klonda gerçek Web GUI oturumu gereklidir.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python unittest ile ürettim.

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
| 2026-12-16 | PM14-01 · Regresyon | Tüm testler geçer | 84/84 | Başarılı | 32c8407 ve yerel PM düzeltmeleri, Windows Python 3.13.7, `python -B -m unittest discover -s tests` |
| 2026-12-16 | PM14-02 · [Prova](../reports/duyuru-14-ajan2/demo.md) | Bozuk girdi reddedilir, örnek analiz eksiksizdir | Kod 2 ve eksik üretim zamanı, sonra kod 0 ve 500 benzersiz işlem | Başarılı | 500 tutarda kaynak ve zaman mevcut |
| 2026-12-16 | PM14-03 · Arşiv | Üç oturumun çıktıları eşleşir | 12/12 SHA-256 | Başarılı | Git arşivindeki dosya baytları kullanıldı |
| 2026-12-16 | PM14-04 · BOM | Dosya başlangıçlarında BOM bulunmaz | Adayda bir UTF-16 BOM bulundu | Başarısız | src/.gitkeep boş satır içeriyordu |
| 2026-12-16 | PM14-05 · Tekrar | BOM kalmaz | 188 dosyada sıfır eşleşme | Başarılı | Boş yer tutucu sıfır bayta indirildi |
| 2026-12-16 | PM14-06 · Ayarlar | İki yapılandırmada üç profil okunur | 6/6 | Başarılı | ayarlari_oku ile kontrol edildi |

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python ve Git ile ürettim.

## 17 Aralık 2026 · Yerel ACP kurulumu

| Tarih | Test | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|---|
| 2026-12-17 | ACP-KUR-01 | Windows'ta Node.js ve Codex proje içinde kurulur | Node.js 22.24.0, Codex ACP 2.13.0 ve Codex CLI 0.172.0 kuruldu | Başarılı |
| 2026-12-17 | ACP-KUR-02 | Tekrar çalıştırmada gerçek adaptör ACP başlangıç yanıtı verir | `--setup-only` kurulu araçları kullandı ve ACP protokol sürümü 1 yanıtını doğruladı | Başarılı |
| 2026-12-17 | ACP-KUR-03 | Var olan akışlar ve platform eşlemesi geçer | Yerel Windows koşusunda 86 birim ve entegrasyon testi geçti | Başarılı |
| 2026-12-21 | #71 SAML-D | 250 USD ve 250 EUR işlemi, iki karar türü ve tam denetim | Sabit EUR 40 ve USD 35,1234 kurlarıyla 161 müşteri, 456 uyumlu ve 44 inceleme gerektiren işlem. Ajan 3 tümünü doğruladı. | Başarılı |
| 2026-12-21 | #71 Kuruş | 100 × 55,053 ve 1 × 1,005 kuruşa yuvarlanır | CSV biçiminde 5505.30 ve 1.01 | Başarılı |
| 2026-12-21 | #71 ACP | Geçici proje kopyasıyla zincir çalışır | İlk çalıştırmada üç testte örneklem dosyası eksikti. Test kurulumuna eklendikten sonra 91 test geçti. | Başarılı |

## 22 Aralık 2026 · Duyuru 14 canlı panel adayı

Windows üzerinde yerel entegrasyon dalında Web GUI ile Codex ACP çalıştırıldı. Her komut tarayıcıdaki tek kullanımlık izin ekranından onaylandı. İki koşuda da 21 Aralık TCMB bülteni, 500 SAML-D işlemi ve aynı müşterinin beş ek işlemi kullanıldı. Tutar eşiği 500.000 TL, medyan çarpanı 3 ve kur değişim eşiği %2 idi. Önceki kur bulunmadığından yüzde değişim ölçülemedi.

| Deneme | Sonuç |
|---|---|
| [Normal oturum](../runs/20261222T115708672728Z-ab485538/oturum.jsonl) ve [rapor](../runs/20261222T115708672728Z-ab485538/rapor-t0.json) | Tur 0 onay. 437 uyumlu, 68 inceleme. |
| [Kontrollü oturum](../runs/20261222T120328853737Z-538c07ea/oturum.jsonl) ve [rapor](../runs/20261222T120328853737Z-538c07ea/rapor-t1.json) | Ajan 3 ilk işlemin analiz sonucunu reddetti. Ajan 2 yeniden çalıştı. Tur 1 onay. JSON ve JSONL indirmeleri kaynaklarıyla eşleşti. |
| Hesaplama kanıtı | Her iki oturumda `tam_hesaplama_denetimi=true`. Her raporda 505 benzersiz işlem, 505 hesaplama denetimi ve boş sınırlamalar listesi. Ara dosyaların araç kimlikleri ve SHA-256 özetleri doğrulandı. |
| Mistral Vibe | Yerel hesap anahtarı bulunmadığından session/new aşamasında durdu. Bu sürüm için ikinci araç başarısı sayılmadı. |
| Windows kurulumu | Aday ZIP boş klasöre açıldı. `python baslat.py --sadece-kur` başarılı. 98 test geçti. Panel açıldı ve Durdur işlemi kontrol edildi. |
| Tarayıcı | `tests/canli_panel_kontrol.py` ile gerçek koşunun dosyaları, 390 ve 1440 piksel ekranlar, eksik denetim, yeni tur temizliği, eşik karşılaştırması ve rapor indirme doğrulandı. TCMB tarayıcı testi geçti. |

Bu denemeler birleşim öncesidir. #75 için birleşim sonrası temiz klon, canlı çalıştırma, güncel CI ve final sürümü gerekiyor. #76 için dört kişilik prova bekleniyor.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Codex ACP, Python ve Playwright ile ürettim.

## 22 Aralık · Yönetim merkezi

| Tarih | Test | Beklenen | Gözlenen | Durum |
|---|---|---|---|---|
| 2026-12-22 | Windows, Python 3.13.7 | İzole kurulum ve birim testleri | `python baslat.py --sadece-kur` tamamlandı. 106 test geçti. | Başarılı |
| 2026-12-22 | Web ve mobil panel | Yatay taşma olmadan veri, filtre ve rapor | Chromium'da 390, 768, 1024, 1280, 1440 px. Kimlik ve beceri filtresi, EK-4 ve EK-5 eşikleri, JSON indirme, eksik raporu gizleme ve tur temizliği geçti. | Başarılı |
| 2026-12-22 | Gerçek normal ACP | Üç ajan, 505 işlem | Önceki iki deneme zaman aşımında durdu. İzin beklemesini ayıran düzeltmeden sonra Codex tur 0 onayı ve 9 beceri izi doğrulandı. | Tekrarda başarılı |
| 2026-12-22 | Kontrollü geri gönderme | Hatalı sınıfın reddi | Ajan 3 ilk kararı reddetti, Ajan 2 düzeltti. Tur 1'de 505 satır onaylandı. | Başarılı |
| 2026-12-22 | Claude Code ve Vibe | İkinci sağlayıcıda uçtan uca onay | Yerel kimlik doğrulaması eksik. [Ayrıntılar](../docs/coklu-arac-testi.md) | Başarısız |
| 2026-12-22 | Üç işletim sistemi CI | Aynı commit'te üç başarılı iş | Yerel aday için GitHub Actions sonucu yok. | Doğrulanmadı |

### Başka ekip üyesinin temiz klasör provası

Durum **bekliyor**. Çekirdek geliştiricisi dışındaki kişi bu tabloyu gerçek koşu sonunda doldurur.

| Tarih ve katılımcı | İşletim sistemi ve Python | Commit veya etiket | Kurulum ve test sonucu | ACP aracı | Oturum ve rapor yolu | Red ve son karar | Sorunlar |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

#75 için birleşimden sonra yeni bir temiz klon ve canlı kayıt gerekir. #76 için dört kişinin katılımı ayrıca doğrulanmalıdır.

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest, Playwright ve Codex ACP ile ürettim.

### İzin zaman aşımı düzeltmesi

22 Aralık 2026 Windows tekrarında mevcut izole ortam kullanıldı. 107 test 21,534 saniyede geçti. Tarayıcı kontrolü başarılı oldu. İzin süresi dolunca `cancelled` yanıtı verildiği, komutun onaylanmadığı ve `izin_zaman_asimi` olayı yazıldığı birim testiyle doğrulandı. Test süreci için 75, panel kontrolü için 35 saniye sınırı uygulandı. Bu tekrar yeni bir sağlayıcı koşusu değildir.

### 22 Aralık 2026 — Windows yerel aday kontrolü

110 birim testi ve Chromium panel kontrolü geçti. İlk Codex giriş akışı taklit edilmiş alt süreçle sınandı. İki kayıtlı Codex raporunun her birinde 505 işlem CSV ile eşleşti. Son canlı deneme 20261222T203521591222Z-7b4bd759 Ajan 2 izin zaman aşımıyla durdu. Bu kontrol temiz klon, ikinci sağlayıcı veya üç işletim sistemi CI kanıtı değildir.

## 23 Aralık 2026 · #74 yerel simülasyon

| Tarih | ID | Beklenen | Gerçekleşen | Durum | Not |
|---|---|---|---|---|---|
| 2026-12-23 | ACP74-01 | Yedi değişken temizlenir | Yedisi de çıkarıldı | Başarılı | Örnek değerler |
| 2026-12-23 | ACP74-02 | Alt süreç anahtar almaz | Ortam ve dosya filtrelendi, süre 12 kaldı | Başarılı | Gerçek Python alt süreci |
| 2026-12-23 | ACP74-03 | Adaptör kapanır ve olay yazılır | acp_zaman_asimi, session/prompt, 0,2 saniye doğrulandı | Başarılı | Sessiz adaptör |

Windows üzerinde 111 test geçti. Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ile ürettim.

## 23 Aralık 2026 · Duyuru 14 yerel aday

[PM raporu, canlı oturum ve çıktı bağlantıları](../reports/duyuru-14-ajan2/23-aralik/teslim.md)

| Tarih | Test | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|---|
| 2026-12-23 | #81 Ajan 2 | Boş, sayısal ve tekrarlı kimlik tabloda sayılmasın | Uyarı gösterildi, rapor gizlendi, geçerli kimlikte geri geldi | Geçti |
| 2026-12-23 | #81 panel | JSON ve tüm sayfalarda kimlik, TL tutarı ve sayılar eşleşsin | Kayıtlı girdide 500 satırda 433/67, 505 satırda 437/68 uyumlu/inceleme. Yetersiz veri 0 | Geçti |
| 2026-12-23 | #81 tek tek eşikler | 500 işlemde değişiklikler iki ajana ulaşsın | 300.000 TL ile 376/124, 2× ile 415/85, %1 ile 433/67. Tek bültenle kur değişimi hesaplanamadı | Geçti |
| 2026-12-23 | #75 yerel Web GUI | Gerçek ACP ve 505 tam denetim | 4f1cb9c ile 9 beceri, 3 tek seferlik onay, 505/505 yeniden hesaplama. Tur 0 onay, sınırlamalar boş. JSONL ve rapor indirildi | Geçti |
| 2026-12-23 | PM kanıt kontrolü | Dosya değişikliği ve kapalı denetim reddedilsin | İki olumsuz test ve tam rapor testi geçti. Yeni canlı kayıtta da karar ve dosya doğrulandı | Geçti |
| 2026-12-23 | Windows yerel klon | Testlerin tamamı geçsin | 4f1cb9c üzerinde 111 test, ek testler ile c699325 üzerinde 114 test geçti | Geçti |

Canlı koşu yerel çalışma dizininde, izole kurulum ve testler ayrı yerel klonda yapıldı. Main birleşimi sonrası #75 koşusu ile #76 dört kişilik prova açık.

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ve Playwright ile ürettim.

## 23 Aralık 2026 · Kurulum sonrası son kontrol

| Tarih | Test | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|---|
| 2026-12-23 | İlk kurulum | Node.js indirilsin | Okuma zaman aşımı yaşandı. Tekrar çalıştırınca kuruldu | İlk deneme başarısız, tekrar başarılı |
| 2026-12-23 | NodeIndirmeTest | Yarım dosya baştan yazılsın ve deneme sınırlı olsun | İki zaman aşımı senaryosu geçti | Geçti |
| 2026-12-23 | 8b01057 yerel klon | Kurulum ve testler | Codex CLI 0.172.0, ACP initialize, 116 test (21,857 sn), Chromium ve kayıt doğrulaması geçti | Geçti |
| 2026-12-23 | #76 kura aracı | Kendi rolü çıkmasın | Dokuz dağılımın tamamı doğrulandı. Ekip provası bekliyor | Araç geçti |

## 23 Aralık 2026 · #81 ve #72 birleşik panel kontrolü

#77 (f81e1bb, #84 dahil) ve #83 (2d1ddc5) birleşimi 8d2b263. Windows, Python 3.13, Playwright Chromium. 21 Aralık kayıtlı TCMB alış kurları USD 51,3481 ve EUR 54,9010. #75 ve #76 ayrıca bekliyor.

| Senaryo | Uyumlu | İnceleme | Yetersiz veri |
|---|---:|---:|---:|
| 500 işlem | 433 | 67 | 0 |
| 505 işlem | 437 | 68 | 0 |
| Yalnız tutar eşiği 300.000 TL | 376 | 124 | 0 |
| Yalnız medyan çarpanı 2 | 415 | 85 | 0 |
| Yalnız kur değişimi %1 | 433 | 67 | 0 |

Tek günlük girdide önceki bülten yoktur. Son satır kur değişiminin sınır değer davranışını kanıtlamaz.

- python -m unittest discover -s tests ile 98 test geçti. Windows sandbox içinde durdurma testi alt süreci kapatamadı. Tam koşu sandbox dışında geçti.
- python tests/tcmb_tarayici.py geçti. `python -m tests.pm_panel <ajan1.json>` güncel iki kurlu bir dosyayla analiz ve denetimi çalıştırıp tarayıcıya test verisi aktarır. Farklı bültenlerde sonuçlar değişebilir.
- Kart sayıları, grafik toplamı, tüm sayfalarda kimlik ve TL tutarları, arama, döviz ve karar filtreleri, gerekçe, tur değişimi ve Ajan 3 kimlik eşleşmesi geçti. 390 ve 1440 pikselde yatay taşma yoktu.
- data/ajan2-bozuk-girdi.json için çıkış kodu 2. Ajan 1’e dönen eksik alan `$.kurlar[0].alis_kuru_try.uretim_zamani`.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.

## 23 Aralık 2026 · Sunum dalı incelemesi

| Tarih | Test | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|---|
| 2026-12-23 | #81 GitHub klonu e6da8f4 | Birim ve entegrasyon testleri | Windows, mevcut izole ortam, 116 test geçti | Başarılı |
| 2026-12-23 | #81 Chromium | Özel eşikler, filtreler, kimlikler ve TL tutarları | Beş senaryo ve panel kontrolü geçti, 390 ve 1440 pikselde taşma yok | Başarılı |
| 2026-12-23 | #75 kayıt kontrolü | 505 satır, tutarlı dosyalar ve kararlar | 437 uyumlu, 68 inceleme, 0 yetersiz veri | Kayıt doğrulandı |
| 2026-12-23 | Ayrı 500 işlem denemesi | Zincir onayı | Ajan 2 sonuçları 433/67, Ajan 3 izin süresi doldu | Tamamlanmadı |

[İnceleme kanıtları](../reports/duyuru-14-ajan2/23-aralik/inceleme.md)
## 23 Aralık 2026 — #81 ve #86 birleşim kontrolü

#86, 8403a21 ile #85 dalına katıldı. Windows ve Python 3.13 ile kısıtlı ortamda iki kez görülen test_durdur hatası için her koşuya ayrı Windows Job eklendi. Grup oluşturulamıyorsa taskkill /T kullanılmaya devam ediyor. Yeni test, alt sürecin çıkışını ve aynı panelde ikinci koşuyu doğruluyor.

| Kontrol | Sonuç |
| --- | --- |
| python -m unittest discover -s tests | Kısıtlı Windows ortamında 117/117 |
| tests/canli_panel_kontrol.py | Eksik rapor ve indirme bağlantısı gizlendi. Tam rapor yeniden açıldı. |
| python -m tests.pm_panel runs/20261223T105327944926Z-0f3d4cf6/ajan1-t0.json | Chromium, 390 ve 1440 px. Uyumlu / inceleme sayıları 500 işlemde 433 / 67, 505 işlemde 437 / 68. |
| Eşikler ayrı ayrı değiştirildi | 300.000 TL için 376 / 124, medyan çarpanı 2 için 415 / 85, kur değişimi %1 için 433 / 67 |
| Ajan 2 doğrulama ve analiz | Çıkışlar 0 ve 0. Yeniden üretilen JSON [kayıtlı analizle](../runs/20261223T105327944926Z-0f3d4cf6/ajan2-t0.json) aynı. CSV ile 505 benzersiz kimlik eşleşti. Tutar ve kur kaynakları ile zamanları dolu. |
| Bozuk girdi | Çıkış 2. Eksik $.kurlar[0].alis_kuru_try.uretim_zamani için [gerekçeli red](../reports/duyuru-14-ajan2/23-aralik/red.json) doğrulandı. |
| python -m tests.teslim_kontrol runs/20261223T105327944926Z-0f3d4cf6 | Kayıtlı oturumun dosya özetleri, kararları ve tam denetimi doğrulandı. |

Bu sonuçlar 23 Aralık kaydının tekrar kontrolüdür. #75 için birleşim sonrası temiz main klonu ve yeni canlı ACP oturumu, #76 için dört kişinin katılımı gerekiyor.

## 2026-12-23 — #74 Çekirdek ve panel

Windows, Python sanal ortamı. #85 tabanı 3460b2d7ebc80748c392c94d9db1467f50e615d9 ve yerel değişiklikler. Alt kümeler genel toplama dahildir. 74-01 ile 74-08 yerel testlerdir. 74-09 ile 74-11 gerçek Codex ACP koşularıdır.

| Tarih | Test | Beklenen | Gerçekleşen | Durum | Not |
|---|---|---|---|---|---|
| 2026-12-23 | 74-01 İlk süreç | Anahtar yok, çalışma ayarları korunur | İlk denemede test değeri görev metniyle çakıştı ve süreç başlamadı | Başarısız | Test verisi değiştirildi |
| 2026-12-23 | 74-02 İlk süreç tekrarı | 9 sentetik anahtar filtrelenir | Çocuk süreçte 0/9, panel işareti ve süre ayarı korundu | Başarılı | #85 ortak filtresi |
| 2026-12-23 | 74-03 İzin bekleme | 1,5 sn ACP sınırı 60 sn izin sınırından önce işler | İptal, zaman aşımı, adaptör kapanışı ve çıkış 1 doğrulandı | Başarılı | Yerel JSON-RPC |
| 2026-12-23 | 74-04 Geç karar | Eski onay yeni istekte geçersiz | Aynı sıra numarasıyla yalnız yeni oturumun reddi kaydedildi | Başarılı | Panel ve çekirdek alt süreci |
| 2026-12-23 | 74-05 Genel | Tüm testler geçer | 119/119 | Başarılı | python -m unittest discover -s tests -v |
| 2026-12-23 | 74-06 Güvenlik ve panel | Seçili testler geçer | 16/16 | Başarılı | test_panel_durum, test_web_demo, test_senaryo içinden anahtarlar, alt süreç anahtarları ve sessiz adaptör |
| 2026-12-23 | 74-07 Windows Durdur | Alt süreçler kapanır ve yeniden başlatılabilir | 2/2 | Başarılı | test_senaryo içindeki iki Durdur testi |
| 2026-12-23 | 74-08 Yerel zincir | Geri gönderme üst sınırı dahil tüm senaryolar geçer | 5/5 | Başarılı | test_acp_uctan_uca, sahte adaptör |
| 2026-12-23 | 74-09 Gerçek Codex ACP | Kısa sınırda adaptör kapanır | initialize 0,01 sn, acp_zaman_asimi ve adaptor_kapandi, çıkış 1 | Başarılı | initialize, izin bekleme testi yerel 74-03 |
| 2026-12-23 | 74-10 Windows panel | Durdur ve yeniden başlat | session/prompt aşamasında iptal, aynı panelde temiz oturum | Başarılı | Yeni oturum temiz başladı |
| 2026-12-23 | 74-11 Gerçek Codex ve Playwright | Üç ayrı manuel izin ve nihai rapor | 433 uyumlu, 67 inceleme, 500 denetim, onay, çıkış 0, indirilen JSON eşit | Başarılı | ACP ve izin sınırları 600 sn |

[Filtrelenmiş oturum kayıtları ve test özeti](../reports/cekirdek-74/)

Kanıt: skills/dq-test/SKILL.md becerisini kullanarak Python unittest ile ürettim.

## 24 Aralık 2026 · #75 güncel main temiz klonunda canlı ACP zinciri

Temiz klon: `d5594377c2110908872d06c91459ac6d846c09be`. Codex CLI 0.174.0 ve Codex ACP 2.15.0 kullanıldı. Gerçek ACP oturumu `runs/20261223T222119276120Z-578e1de4/oturum.jsonl` içinde `mod=acp` ve `tam_hesaplama_denetimi=true` olarak kaydedildi. Üç ajan komutu da tek seferlik izinle çalıştı; tur 0’da Ajan 3 onay verdi.

| Kontrol | Sonuç |
|---|---|
| Ajan 1 canlı TCMB | 23.12.2026 bülteni; USD 51,3992 TL, EUR 54,9107 TL; ikisi de 15.30 TSİ. Çıktı resmi XML ile ve depo normalleştiricisiyle eşleşti. |
| Sentetik demo banka CSV’si | Aynı oturumda üretildi; 500 işlem, 15.30 TSİ ve sonrası işlemler kurla eşleşti. |
| Ajan 2 | 500 benzersiz işlem; 433 piyasa ile uyumlu, 67 inceleme gerekli. Çıkış kodu 0. |
| Ajan 3 | Tam CSV ve hesaplama denetimi onaylandı; 500 işlem raporlandı, `hesaplama_sinirlari` boş. Çıkış kodu 0. |
| `python -m tests.teslim_kontrol runs/20261223T222119276120Z-578e1de4` | Oturum başlangıç ayarları, izinler, dosya özetleri, analiz ve nihai rapor doğrulandı. |

Oturum, Ajan 1/2/3 çıktıları, sentetik CSV ve nihai rapor aynı `runs/20261223T222119276120Z-578e1de4/` klasöründedir. Bu teknik kanıt #75’i karşılar. #76’daki dört kişilik prova ve ekip teyidi hâlâ bekleniyor; #65 bu nedenle açık kalır.

Kanıt: skills/ajan2-teslim/SKILL.md ve skills/pm-rapor/SKILL.md becerilerini kullanarak Codex ACP, Python ve `tests.teslim_kontrol` ile ürettim.
