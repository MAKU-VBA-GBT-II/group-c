# Ortak mesaj biçimi

## Ajan 1 → Ajan 2

Dosya UTF-8 kodlu JSON nesnesidir. Aşağıdaki alanların tamamı zorunludur. [Örnek girdi](../data/ornek-ajan1.json) test için sentetik değerler içerir.

| Alan | Tip | Açıklama |
| --- | --- | --- |
| `veri_turu` | string | `ornek` test verisi, `canli` gerçek kaynaktan alınan veri. |
| `kurlar` | nesne dizisi | Günlük gösterge alış kurları. Kayıt yoksa boş dizi. |
| `piyasa_olaylari` | nesne dizisi | Yayımlanan piyasa olayları. Kayıt yoksa boş dizi. |

### Kur kaydı

| Alan | Tip | Açıklama |
| --- | --- | --- |
| `tarih` | string | Kur bülteninin tarihi, `YYYY-MM-DD`. |
| `doviz_cinsi` | string | ISO 4217 kodu. İlk sürüm USD ve EUR kullanır. |
| `alis_kuru_try` | nesne | Bir birim dövizin TRY karşılığı. `deger` sıfırdan büyük JSON sayısıdır. `kaynak` bültenin URL’si, `uretim_zamani` bültenin yayımlanma zamanıdır. |

`tarih` ve `doviz_cinsi` ikilisi dosyada benzersizdir. Ajan 2 bu iki alanı banka CSV’sindeki aynı adlı sütunlarla eşleştirir. Eşleşme yoksa o işlem için dış kur bilgisi eksik kabul edilir.

### Piyasa olayı

| Alan | Tip | Açıklama |
| --- | --- | --- |
| `olay_turu` | string | Örneğin `faiz_karari` veya `temettu`. |
| `yayin_zamani` | string | Olayın yayımlanma zamanı. |
| `aciklama` | string | Olayın kısa açıklaması. |
| `kaynak` | string | İlgili duyurunun URL’si. |

Zaman damgaları saat dilimi içeren ISO 8601 biçimindedir. Ajan 2, olay zamanını `Europe/Istanbul` saat diliminde banka CSV’sindeki `tarih` ve `islem_saati` ile karşılaştırır. Örnekteki piyasa olayı saat 12.00’de, aynı güne ait 1001 numaralı USD işlemi saat 12.42.31’de gerçekleşir.

Her sayısal veri, değerle birlikte kendi `kaynak` ve `uretim_zamani` alanlarını taşır. Örnek dosyadaki `example.invalid` bağlantıları test amaçlıdır. Canlı dosyalar ilgili bülten veya duyurunun gerçek URL’sini taşır.

## Ajan 2 → Ajan 3

UTF-8 JSON dosyası `veri_turu` (`ornek` veya `canli`, Ajan 1 girdisinden aktarılır) ve `islemler` (analiz kaydı dizisi) alanlarını içerir. [Örnek çıktı](../data/ornek-ajan2.json), banka CSV’sindeki 1237 numaralı işlemi kullanır.

| Alan | Tip | Açıklama |
| --- | --- | --- |
| `islem_id` | string | Banka işlem kimliği. Dosyada benzersizdir. |
| `islem_zamani` | string | Banka CSV’sindeki tarih ve saatin saat dilimi içeren ISO 8601 karşılığı. |
| `doviz_cinsi` | string | Banka işlemindeki ISO 4217 kodu. |
| `doviz_tutari` | nesne | #93 CSV’sindeki özgün USD veya EUR tutarı. `deger` JSON sayısı, `kaynak` banka dosyasının yolu, `uretim_zamani` işlem zamanıdır. |
| `referans_kur` | nesne veya null | Ajan 1’deki `alis_kuru_try` nesnesi. Uygun kur yoksa null. |
| `eslesen_olaylar` | nesne dizisi | Ajan 1 biçiminde, işlemden önce yayımlanmış ve analizde değerlendirilen aday olaylar. Aday yoksa boş dizi. |
| `analiz_sonucu` | string | `piyasa_ile_uyumlu`, `inceleme_gerekli` veya `yetersiz_veri`. |
| `gerekce` | string | Analiz sonucunu destekleyen gözlem. |

Eski TL oturumlarının `tutar_try` alanı yalnız eski şemaya aittir. Döviz şemasında eksik kur değişim sinyalini engeller, tutar kararını değiştirmez.

Tüm alanlar zorunludur. Çekirdek, referans kur nesnesinin Ajan 1 çıktısında yer almasını, bülten tarihinin işlemin İstanbul takvimindeki günüyle ve döviz kodunun işlemin döviz koduyla eşleşmesini doğrular. Kur işlem anında veya daha önce yayımlanmış olmalıdır. Olayın zamansal yakınlığı tek başına işlemle nedensel bağ kurmaz.

### Döviz denetiminde teslim (#93)

Ajan 3 özgün `doviz_tutari` nesnesini ve `doviz_cinsi` kodunu korur. Her satırın `hesaplama_denetimi` alanında `gecmis_medyan` ve `islem_esigi` aynı dövizdedir. Üç önceki işlem yoksa medyan null olur. Ajan 2 ve Ajan 3 aynı isteğe bağlı `--usd-esigi` ve `--eur-esigi` değerlerini alır. Varsayılan sınırlar ayrı hesaplanır. `mutlak_kur_degisim_orani` hesaplanamayan satır varsa sayısı `hesaplama_sinirlari` listesinde yer alır.

## Ortak onay ve red yanıtı

Ajan 2 ve Ajan 3, doğrulama sonucunu aynı UTF-8 JSON biçiminde bildirir.

| Alan | Tip | Açıklama |
| --- | --- | --- |
| `durum` | string | `onay` veya `red`. |
| `hedef_ajan` | string | Yanıtın gönderileceği girdi sahibi. Ajan 2 için `ajan1`, Ajan 3 için `ajan2`. |
| `gerekce` | string | Kararı açıklayan kısa metin. |
| `sorunlu_alanlar` | string dizisi | Hatalı veya eksik alanların JSON yolları. Onayda boş, redde en az bir yol bulunur. |

Tüm alanlar zorunludur. Eksik üretim zamanı için örnek red yanıtı:

```json
{
  "durum": "red",
  "hedef_ajan": "ajan1",
  "gerekce": "Kur kaydının üretim zamanı eksik.",
  "sorunlu_alanlar": ["$.kurlar[0].alis_kuru_try.uretim_zamani"]
}
```

## TCMB canlı çıktısı (#93)

Ajan 1, `kurlar` içinde en yeniden en eskiye beş farklı bülten tarihi verir. Her tarihte bir USD ve bir EUR kaydı bulunur. Son bülten en fazla yedi günlük olabilir. Önceki dört yayın için en fazla 21 takvim günü geriye gidilir. Arşiv tarihi XML ile uyuşmazsa veya beş bülten tamamlanamazsa yeni çıktı yayımlanmaz. ECB ve tarihsel arşiv modları bu sayıya tabi değildir.
