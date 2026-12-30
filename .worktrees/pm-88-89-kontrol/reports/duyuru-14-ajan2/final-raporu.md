# Grup C · Duyuru 14 teslim raporu

16 Aralık 2026 · PM ve Ajan 2 · Rüveyda Başboğa

## Birleşim durumu

16 Aralık 2026’da kaynak PR’lar main’e alındı. Son teslimde #64 sonrasındaki main koşusunu esas alın.

| İş | Doğrulanan sonuç |
|---|---|
| [#58](https://github.com/MAKU-VBA-GBT-II/group-c/pull/58) | Gürol’un onayından sonra a3012e4 ile birleşti. [#54](https://github.com/MAKU-VBA-GBT-II/group-c/issues/54) kapandı. |
| [#61](https://github.com/MAKU-VBA-GBT-II/group-c/pull/61) | İki onayla 48fb2b4 üzerinden main’e alındı. |
| [#56](https://github.com/MAKU-VBA-GBT-II/group-c/pull/56) ve [#63](https://github.com/MAKU-VBA-GBT-II/group-c/pull/63) | Test günlüğünün iki tarafı korundu. d493f39, #56’nın onaylı 94844c7 sürümünü içeriyor. Dosyalar [üç sistemde 84/84 geçen](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49647162141) 32c8407 ile aynı. |
| [#64](https://github.com/MAKU-VBA-GBT-II/group-c/pull/64) | Hedef main olarak güncellendi. [f80b704 kontrolü](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49861873462) üç sistemde geçti. |

[Ajan 2 doğrulaması](kontrol-16/sonuc.md) · [Release metni](release.md) · [Görevler ve prova](prova.md) · [Süreli çalışma](calisma.html)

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
