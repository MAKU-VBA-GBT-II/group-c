# Ajan 2 · 15 Aralık 2026

## Kur değişimi ve denetim

[#54](https://github.com/MAKU-VBA-GBT-II/group-c/issues/54) için düzeltme [#55](https://github.com/MAKU-VBA-GBT-II/group-c/pull/55) sürümü 1e2dceb üzerine hazırlandı. İki ajan da özgün kurlardan ayrı ayrı ondalık hesap yapar. Mutlak fark önceki kur × oran değerine eşit olduğunda sinyal vardır. Eski kayan nokta tanı alanları yeni rapordan kaldırıldı. Geçmiş koşular değiştirilmedi.

| Önceki kur | Eşik altı | Tam %2 | Eşik üstü |
|---|---|---|---|
| 40,02 artış | 40,8203 | 40,8204 | 40,8205 |
| 40,02 düşüş | 39,2197 | 39,2196 | 39,2195 |

Altı durumda da Ajan 2 gerekçesi ile Ajan 3 kararı eşleşti. Tam eşikte sinyali eksik olan gerekçe reddedildi. `python -m unittest discover -s tests` ile 59 test geçti.

## Örnek veri ve red

[Analiz](analiz-prova.json) çıkış kodu 0. 500 özgün işlem kimliği birer kez yer aldı. 256 işlem inceleme gerektirdi, 191 işlemde veri yetersizdi, 53 işlem piyasa ile uyumluydu. 504 sayısal kaydın kaynağı ve saat dilimli zamanı doğrulandı. [Ajan 3](onay.json) tam CSV denetiminde onay verdi.

[Red zarfı](red-prova.json) çıkış kodu 2. Ajan 1 girdisindeki `$.kurlar[0].alis_kuru_try.uretim_zamani` eksik.

```sh
python src/ajan2_analiz.py analiz --piyasa data/ornek-ajan1.json --banka data/banka-islemleri.csv --cikti analiz.json
python src/ajan2_analiz.py dogrula --piyasa data/ajan2-bozuk-girdi.json --cikti red.json
python src/ajan3_denetim.py --girdi analiz.json --banka data/banka-islemleri.csv --piyasa data/ornek-ajan1.json --tam-csv --tutar-esigi 500000 --medyan-carpani 3 --kur-degisim-orani 0.02 --yanit onay.json --rapor rapor.json
```

## Kayıtlı oturumların yeniden analizi

[#56 kanıtlarındaki](https://github.com/MAKU-VBA-GBT-II/group-c/tree/d4e2992ce1c2687b46b7409ef6cd945656ae455f/evidence/duyuru-14) Codex ve Vibe girdileri kendi CSV dosyalarıyla ve `--canli-zorunlu` seçeneğiyle yeniden işlendi. Her iki koşudaki ikişer işlemde kaynak klasörü dışında JSON içeriği bire bir eşleşti. İki tam denetim de onaylandı. Bu kontrol mevcut oturum verilerini kullanır.

[Alma](../../skills/ajan2-alma/SKILL.md) · [İşleme](../../skills/ajan2-isleme/SKILL.md) · [Teslim](../../skills/ajan2-teslim/SKILL.md)

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ile ürettim.
