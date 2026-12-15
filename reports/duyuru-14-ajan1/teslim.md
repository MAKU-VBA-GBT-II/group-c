# Duyuru 14 — Ajan 1 teslim kontrolü

15 Aralık 2026 · Windows · Python 3.13.7 · Playwright Chromium

## Canlı TCMB provası

İlk denemede ağ izni engellendi. İzinli tekrar 21.37’de tamamlandı.
[Özgün JSON](ajan1-t0.json) içinde [15 Aralık TCMB bülteninden](https://www.tcmb.gov.tr/kurlar/202612/15122026.xml)
USD için 51,1632 TRY ve EUR için 54,9301 TRY alış kuru var. İki kaydın da yayın saati 15.30 (+03.00).
Olay dizisi boş. Bayt karşılaştırmasında yalnız satır sonları değişti. SHA-256 özetleri aşağıda.

- Windows (CRLF) `02173c46f6a29015e904fc2e7af39c89c7da2b484dd0c904a89897461697ad68`
- Git (LF) `ac90e5236c774dc3cc6e5d8aff73ac0518449f82a89ed6d254d411bf9a10d948`

Komut satırından yürütülen provada 500 sentetik işlemin her biri için referans kurun varlığını işlem saatiyle karşılaştırdım.
15.30 öncesindeki 241 işlemde referans boştu. 15.30 ve sonrasındaki 259 işlemde kur vardı.
Ajan 2, 269 işlemi incelemeye ayırdı, 180 işlemi piyasayla uyumlu buldu ve 51 işlemde veriyi yetersiz buldu.
[Ajan 3 tam CSV denetimi](yanit.json) analiz çıktısını onayladı. Bu onay, inceleme etiketlerini kaldırmaz.

## Çalıştırma

Geçici kopyada #56 (`94844c7`) üzerine #55 (`1891fba`) denetim kodu ve testleri ile #60 (`aa2b00f`) analiz kodu ve medyan testleri alındı.
#58 (`8fd58d4`) eşik değişiklikleri `1e2dceb` ortak tabanıyla üç yönlü birleştirildi ve eşik testleri eklendi.
Bu kopyada 84 test geçti. Kuruş sınırı, boş müşteri kimliği ve geri gönderme testleri buna dahil.
Sonuç yalnızca bu yerel birleşim için geçerlidir. Final main ve üç işletim sistemi kontrolü ayrıca yapılmalı.

Depo kökünde Playwright Chromium’a erişebilen sanal ortamı kullan. Yeni bültenle denersen tarihleri güncelle.

```sh
python -m unittest discover -s tests -v
python src/ajan1_topla.py --kaynak tcmb --cikti runs/hira/ajan1-t0.json --bekleme-sn 30
python src/banka_veri_uret.py --baslangic 2026-12-15 --bitis 2026-12-15 --doviz-listesi USD,EUR --kayit-sayisi 500 --tohum 42 --cikti runs/hira/banka.csv
python src/ajan2_analiz.py analiz --canli-zorunlu --piyasa runs/hira/ajan1-t0.json --banka runs/hira/banka.csv --cikti runs/hira/analiz.json
python src/ajan3_denetim.py --tam-csv --piyasa runs/hira/ajan1-t0.json --banka runs/hira/banka.csv --girdi runs/hira/analiz.json --yanit runs/hira/yanit.json --rapor runs/hira/rapor.json
```

## Mevcut ACP kayıtlarının incelemesi

#56 içindeki [Codex](https://github.com/MAKU-VBA-GBT-II/group-c/blob/94844c7/evidence/duyuru-14/codex/oturum.jsonl) ve [Vibe](https://github.com/MAKU-VBA-GBT-II/group-c/blob/94844c7/evidence/duyuru-14/vibe/oturum.jsonl) kayıtlarının her ikisinde de Ajan 1 alma, işleme ve teslim dosyalarının yolları var.
#61 (`f3d4f88`) kanıtlarında 1178 JSONL satırı ve dört JSON dosyası okunabildi. Ajan 1 için yalnız teslim becerisinin yolu görüldü.
#61’in hedefi #55 olduğundan güncel #55 ile birleştirirken boş müşteri düzeltmesi ve eski kayıtların kaldırılması korunmalı.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.
