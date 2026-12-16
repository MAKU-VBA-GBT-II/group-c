# VBA Bankacılık · Grup C · Final

Grup C’nin üç ajanlı uygulaması, TCMB alış kurlarını sentetik banka işlemleriyle eşleştirir. Her işlem için karar gerekçesini ve kullanılan verinin kaynağını gösterir. Ajan 3 hesapları bağımsız olarak denetler. Hata bulursa ilgili alanı belirterek analizi geri gönderir.

## Başlangıç

Python 3.10 veya üstüyle depo kökünde `python baslat.py --sadece-kur` çalıştırın. Seçtiğiniz ACP aracında oturum açtıktan sonra `python baslat.py` komutuyla zinciri başlatın. Kurulum ve canlı TCMB sorgusu internet erişimi gerektirir.

## Bu sürümde

- Ajan 2 işlemden sonra yayımlanan kurları dışarıda bırakır. Müşteri geçmişi yeterliyse tutar eşiğini medyana göre ayarlar.
- İki ajan da tam %2 artış ve düşüşü ondalık hesapla aynı şekilde değerlendirir.
- Çekirdek en fazla iki geri göndermeye izin verir. Üçüncü redde zinciri durdurur.
- Codex, Mistral Vibe ve Claude Code profilleri hazırdır. Gerçek oturum karşılaştırması Codex ve Vibe’ı kapsar.

## Doğrulama

16 Aralık adayında 500 örnek işlem tam denetimden geçti. Dört işlemde referans kur eşleşti. Üç ayrı kayıtlı oturumun her birinde iki işlem yeniden analiz edilip onaylandı. İşaretlenen piyasa hareketleri inceleme ipucudur. Nedensellik göstermez.

[Kurulum](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/docs/cekirdek-acp.md) · [Araç karşılaştırması](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/docs/coklu-arac-testi.md) · [Test günlüğü](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/tests/test-log.md)
