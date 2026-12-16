# Grup C · Duyuru 14 teslim raporu

16 Aralık 2026 · PM ve Ajan 2 · Rüveyda Başboğa

**Karar:** Birleşik aday testleri geçti. Final etiketi için önce incelemeler ve main doğrulaması tamamlanmalı. Kapsam, ekibin teslim kontrol listesi ve GitHub kayıtları üzerinden belirlendi.

## Son doğrulanan birleşim durumu

16 Aralık akşamı GitHub bağlantısı kesildiği için bu tablo son başarılı kontrolleri gösteriyor. Birleştirmeden önce güncel onayları kontrol edin.

[Ajan 2 doğrulaması](kontrol-16/sonuc.md) · [Release metni](release.md) · [Görevler ve prova](prova.md) · [Süreli çalışma](calisma.html)

| İş | İnceleme sonucu | Sonraki adım |
|---|---|---|
| [#61](https://github.com/MAKU-VBA-GBT-II/group-c/pull/61#pullrequestreview-6375322625) | Hedef main olarak değiştirildi. f3d4f88 için iki onay korundu. On dosyalık farkta çakışma görülmedi. | #58 sonrasında beceri yönergelerini ve test günlüğünü karşılaştırın. |
| [#64](https://github.com/MAKU-VBA-GBT-II/group-c/pull/64) | #63 dalını hedefleyen PM taslağı. 1e859bb için [üç sistem geçti](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49849989785). | Yeni belgeler bu koşudan sonra eklendi. #63 sonuçlanınca main farkını ve son testleri kontrol edin. |
| [#56](https://github.com/MAKU-VBA-GBT-II/group-c/pull/56) | 94844c7 için önceki değişiklik talebinden sonra onay var. [Üç sistemde 63 test](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49591591970) geçti. Başlatıcı, profil seçimi, kayıt maskeleme ve tam denetimde piyasa dosyası ile eşik aktarımı kontrol edildi. | Güncel main üzerinde tam CSV ve geri gönderme testlerini yeniden doğrulayın. |
| [#58](https://github.com/MAKU-VBA-GBT-II/group-c/pull/58) | b757bd7 tam %2 sınırını iki yönde kapsıyor. Önceki inceleme değişiklik istemişti. | Yeniden onay alın ve birleşince #54 kapanışını kontrol edin. |
| [#63](https://github.com/MAKU-VBA-GBT-II/group-c/pull/63) | main e821544 ile üç PR’ın birleşik adayı 32c8407. [Windows, macOS ve Ubuntu](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49647162141) ayrı ayrı 84/84. Windows’ta yerel tekrar da 84/84. | Taslak doğrulama dalı. Kaynak PR’lar birleşirken medyan testindeki yol düzeltmesini koruyun. |

## Kanıtların kapsamı

[AGENTS.md](../../AGENTS.md) dokuz dosyanın tamamını listeliyor. Aşağıdaki sayılar JSONL satırlarıdır. Her hücrede sırasıyla alma, işleme ve teslim çağrılarının başlangıcı ile tamamlanması gösterilir.

| Rol | [Codex](../../evidence/duyuru-14/codex/oturum.jsonl) | [Vibe](../../evidence/duyuru-14/vibe/oturum.jsonl) |
|---|---|---|
| Ajan 1 | 9→161, 6→147, 7→91 | 16→19, 17→20, 18→21 |
| Ajan 2 | Üç dosya aynı çağrıda 290→596 | 50→53, 51→54, 52→55 |
| Ajan 3 | 641→691, 693→785, 690→738 | Yollar maskeli. Üç dosya tek tek doğrulanamadı. |

Bu kayıtlar o tarihte dosyaların okunduğunu gösterir. Sonraki revizyonların kullanıldığını kanıtlamaz. İki ana oturum ve ek Ajan 3 Codex oturumu onayla bitti. Git arşivindeki dört çıktı her oturumun kendi SHA-256 kayıtlarıyla eşleşti (12/12). [Araç karşılaştırması](../../docs/coklu-arac-testi.md)

Örnek analizde CSV ile aynı 500 benzersiz kimlik ve 500 kaynaklı, zaman damgalı tutar bulundu. Eksik üretim zamanı kod 2 ile Ajan 1’e yönlendirildi. [Analiz ve red kanıtları](teslim.md)

## Kurulum ve gizlilik

- İki ayar dosyası aynı. Çekirdek her ikisinden Codex, Vibe ve Claude profillerini okudu. Canlı karşılaştırma Codex ve Vibe ile sınırlı. Windows üzerinde izole kurulum ve Chromium açılış kontrolü başarıyla tamamlandı. README’de bulunmayan iki belge yerine mevcut kılavuzlar bağlandı.
- Adayın 185 dosyasında BOM ve yaygın anahtar kalıpları tarandı. Tek BOM, boş satır içeren UTF-16 `src/.gitkeep` dosyasındaydı. Yerel düzeltmede dosya sıfır bayt. Metinlerde gerçek anahtar veya kişisel makine yolu saptanmadı. Test örnekleri, sayaçlar, özetler ve Actions numaraları ayıklandı.
- İki PDF’nin çıkarılabilir metni de incelendi. Hiranur’un PDF’sindeki uzun sayılar DOI içinde. Rüveyda’nın PDF’sinin 10. sayfasındaki örnek telefon numarası paylaşım kopyasında maskelendi. 11 sayfanın diğer metinleri korundu. Önceki Git sürümlerinde özgün belge bulunuyor.
- Ekip isimleri ve GitHub kullanıcı adları görünür. Tarama Git geçmişini, PNG içeriğini ve PDF içindeki görselleri kapsamaz.

## Teslim sırası

1. Açık incelemeleri sonuçlandırın ve maskeli PDF’nin teslim sürümünde olduğunu kontrol edin. Birleşmiş sürümde [test günlüğünü](../../tests/test-log.md) ve üç sistemin kurulum sonuçlarını doğrulayın.
2. [Prova çizelgesini](demo.md) dört kişiyle tamamlayın. Yeni canlı koşuda Ajan 3 becerilerinin açık dosya izlerini kontrol edin.
3. Test edilen main commit’ini final olarak etiketleyip Release yayımlayın. [Yorum taslağında](ogretim-elemani-taslak.md) commit ve koşu numarasını doldurun. Bağlantıları kontrol edip öğretim elemanına iletin.

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak GitHub API, Git, PowerShell ve Python ile ürettim.
