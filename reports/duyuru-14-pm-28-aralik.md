# Duyuru 14 · 28 Aralık 2026 ilerleme raporu

**PM** Rüveyda Başboğa · **Teslim** 30 Aralık 2026, 23.59

## Tamamlanan işler

- [#92 yanıtı](https://github.com/MAKU-VBA-GBT-II/group-c/issues/92#issuecomment-8146867619) özgün TL grafiğine dayanıyor. Hiranur’un [grafik PR’ı](https://github.com/MAKU-VBA-GBT-II/group-c/pull/96) incelemede. [CI çalışması](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/52272132010) başarılı.
- [#93](https://github.com/MAKU-VBA-GBT-II/group-c/issues/93) için Ajan 2 dalında [döviz analizi](https://github.com/MAKU-VBA-GBT-II/group-c/commit/db17bd7) ve [teslim kontrolleri](https://github.com/MAKU-VBA-GBT-II/group-c/commit/19f7b9a) hazır. Arşiv tekrarında üç kur senaryosunda aynı 9 USD ve 6 EUR işlemi incelemeye ayrıldı. [Test kaydı ve yöntem](../docs/ajan2/duyuru14-92-94.md).
- [#94 Ajan 2 açıklaması](https://github.com/MAKU-VBA-GBT-II/group-c/issues/94#issuecomment-8146949933) yayımlandı. Kura ve katılım tablosu kaldırıldı.

## Ekip devirleri ve kapanış koşulları

| İş | Sorumlu | Doğrulanacak çıktı |
|---|---|---|
| #92 | Melih ve Gürol | Kalan kişisel yanıtlar ve özgün grafiğin depoya alınması |
| #93 | Hiranur | En az beş iş gününün bültenleri |
| #93 | Melih | CSV’de özgün tutarlar, panelde iki eşik ve doğru para birimleri |
| #93 | Rüveyda ve Gürol | Ajan 2 ve 3 kararları, önceki kur, değişim oranı, hesaplanamayan kayıt sayısı |
| #94 | Her üye ve sözcü Melih | Dört kişisel yanıt, ortak anlatım ve gerçekleşen prova tarihi |
| [#95](https://github.com/MAKU-VBA-GBT-II/group-c/issues/95) | Melih ve Hiranur | #93 sonrası güncel main üzerinde ikinci araçla onaylı koşu ve karşılaştırma |

## Prova ve teslim

1. Melih akışı başlatır. Hiranur bültenleri, Rüveyda aynı müşterinin iki ayrı medyanını, Gürol denetimi ve geri göndermeyi gösterir.
2. PM aynı oturumun girişlerini ve çıkışlarını karşılaştırır. Eski TL paneli ve arşiv tekrarları yeni canlı koşu sayılmaz.
3. PR onaylarını, birleşik sürümde üç işletim sisteminin test sonuçlarını, canlı kayıtları ve final etiketinin commit kimliğini doğrula. Kanıtlar tamamlandığında ilgili issue’lara bağlantıları ekle.

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak GitHub API ve Git ile ürettim.
