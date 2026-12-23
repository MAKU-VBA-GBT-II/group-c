# Duyuru 14 · Ajan 2 ve PM birleşim raporu

23 Aralık 2026 · Rüveyda Başboğa

## Tamamlanan işler

Gürol’un [Ajan 3 doğrulaması](https://github.com/MAKU-VBA-GBT-II/group-c/issues/82#issuecomment-8002577482) ve onayı sonrasında #85, #77 dalına birleşti. 3460b2d ile 61542fd aynı Git ağacını içeriyor. Windows üzerinde GitHub’dan boş klasöre alınan 61542fd kopyasında mevcut Python ortamıyla 117 test geçti. Chromium kontrollerinde mevcut Playwright kurulumu kullanıldı.

| Senaryo | Uyumlu | İnceleme gerekli | Yetersiz veri |
|---|---:|---:|---:|
| 500 işlem | 433 | 67 | 0 |
| 505 işlem | 437 | 68 | 0 |
| 300.000 TL | 376 | 124 | 0 |
| Medyan çarpanı 2 | 415 | 85 | 0 |
| Kur değişimi %1 | 433 | 67 | 0 |

[23 Aralık oturumunun](../../../runs/20261223T105327944926Z-0f3d4cf6/) Ajan 1 girdisi ve CSV’si ile üretilen analiz kayıtlı JSON ile eşleşti. 505 kimlik benzersiz. Referans kurların değer, kaynak ve üretim zamanı Ajan 1 ile aynı. Önceki bülten yokken kur eşiği değişikliğinin sonuçları değiştirmemesi beklenir. [Onay](onay.json) ve [red](red.json) tekrar doğrulandı. Bozuk girdide çıkış kodu 2 ve eksik alan `$.kurlar[0].alis_kuru_try.uretim_zamani` oldu.

[CI çalışması](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/51400993718) · [Kayıtlı prova](https://grup-c-ajanlar-3460b2d.genuinefir4.chatgpt.site)

## Kalan işler

| Sorumlu | Teslim |
|---|---|
| Melih | #79 kapsamında son sürümde gerçek ACP ile durdurma, yeniden başlatma, izin ve güvenlik kontrollerini kaydetmek |
| Hiranur | #80 kur ve kaynak teyidini paylaşmak, #77 değişiklik talebini yeniden değerlendirmek |
| Rüveyda | #81 çapraz kontrollerini toplamak, #77 incelemesini ve #72–74 kabul koşullarını takip etmek |
| Rüveyda, Hiranur ve Gürol | #75 için birleşmiş main üzerinde temiz kurulum, tüm testler, Web GUI üzerinden yeni tam denetimli ACP koşusu, kanıtlar, test günlüğü ve final Release |
| Dört üye | #76 için rastgele rol dağılımıyla birlikte prova ve katılım teyidi. Ardından PM #65 kaydını günceller. |

Kayıt tekrarı ve dal testleri #75 veya #76 teslimi yerine geçmez.

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak GitHub API, Git, Python ve Playwright ile ürettim.
