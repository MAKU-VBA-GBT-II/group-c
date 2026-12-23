# Duyuru 14 · Sunum dalı incelemesi

23 Aralık 2026 · Rüveyda Başboğa · Ajan 2 ve PM

## Doğrulanan sürüm

GitHub’dan alınan temiz e6da8f4 kopyasında mevcut izole Windows ortamıyla 116 test geçti. 7be7f05, #83’ü içeren #77 geçmişini sunum dalına aldı. Uygulama kodu aynı kaldı. [Test günlüğü](../../../tests/test-log.md) · [Canlı kayıt, analiz ve red kanıtı](teslim.md)

| Panel | Masaüstü | Mobil |
|---|---|---|
| Ajan süreleri, faaliyetler ve dakika başına işlem | [1440 px](../../../docs/ajan2/grafikler-1440.png) | [390 px](../../../docs/ajan2/grafikler-390.png) |
| Karar dağılımı ve işlem tablosu | [1440 px](../../../docs/ajan2/tablo-1440.png) | [390 px](../../../docs/ajan2/tablo-390.png) |
| Kontrollü geri gönderme | [1440 px](../../../docs/ajan2/geri-donus-1440.png) | [390 px](../../../docs/ajan2/geri-donus-390.png) |

23 Aralık’ta 4f1cb9c üzerinde alınan gerçek Codex ACP oturumu, güncel panelde yeniden görüntülendi. Sürelere izin bekleme dahildir. İşlem saatleri sentetik banka kayıtlarındandır. [Geri gönderme oturumu](../../../runs/20261222T123430931529Z-c309636d/oturum.jsonl) 22 Aralık tarihlidir. Görseller yeni bir canlı koşu kanıtı değildir.

## Ajan 2

Aynı iki kurlu 22 Aralık girdisiyle beş ayrı kontrol yapıldı. Her seferinde işlem kimlikleri, TL tutarları, grafik, filtreler, sayfalama ve gerekçeler kontrol edildi. İnceleme kararı ek değerlendirme gerektirir.

| Deneme | Uyumlu | İnceleme | Yetersiz veri |
|---|---:|---:|---:|
| 500 işlem | 433 | 67 | 0 |
| 505 işlem | 437 | 68 | 0 |
| Tutar 300.000 TL | 376 | 124 | 0 |
| Medyan 2× | 415 | 85 | 0 |
| Kur değişimi %1 | 433 | 67 | 0 |

Tek bültenle önceki kur değişimi ölçülemez. Sınır değerler ayrı birim testinde kontrol edildi. Ayrı bir canlı 500 işlem denemesinde Ajan 3 izni zaman aşımına uğradı. Bu deneme tam denetim kanıtı olarak kullanılmadı.

## Ekip teyitleri

Hiranur #80 için bülten ve kur aktarımını, Gürol #82 için kararları ve geri dönüşü, Melih #79 için araç seçimi ve süreç kontrolünü kendi sürüm ve sonuçlarıyla doğrulayacak. #75 için birleşmiş main üzerinde temiz kurulum ve yeni Web ACP koşusu gerekiyor. #76 dört kişilik prova ve #65 teslim teyidi bekliyor. [Kura aracı](kura.py) ve [katılım çizelgesi](teslim.md) hazır.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.
Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak Git ve PowerShell ile ürettim.
