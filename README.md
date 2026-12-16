# VBA BANKACILIK— Grup C

VBA II (Veri Bilimi ve Analitik) dersi kapsamındaki **veri şirketi simülasyonu** çalışma deposu.

Ajan 1 TCMB piyasa verisini toplar. Ajan 2 bu veriyi sentetik banka işlemleriyle eşleştirir. Ajan 3 analizi denetler ve nihai rapor ya da gerekçeli red üretir. [Gerçek koşu örnekleri](docs/coklu-arac-testi.md)

## Şirket

| Alan | Değer |
|---|---|
| şirketin adı | VBA BANKACILIK |
| Sektör | Bankacılık |
| Teknoloji kararı | Python, pandas, numpy, matplotlib, seaborn, scikit-learn| 

> Teknoloji serbesttir; karar Hafta 1'de şirketçe verilip buraya yazılır.

## Üyeler

Kendi satırınızı başlangıç rolünüzle ekleyin. Lider `PM`'dir; diğer üç üye PM'nin işe alımıyla başlangıç rollerine yerleştirilir. Roller Görev 1–3 boyunca dönem planı §1.3'e göre döner:

- Rüveyda Başboğa  — PM (lider)
- Hiranur Doğan — BE (başlangıç rolü)
- Melih Yavuk — FE (başlangıç rolü)
- Gürol Pekmezci — DQ (başlangıç rolü, veri analisti ve kalite)

## Kurulum

Python 3.10 veya üzeriyle depo kökünde `python baslat.py` çalıştır. Başlatıcı izole Python ortamını ve Chromium'u hazırlar, ardından ACP araç seçimini ve zincir görevini terminalde açar. Yalnızca kurulum için `python baslat.py --sadece-kur` kullan. [ACP kurulum ve kullanım kılavuzu](docs/cekirdek-acp.md)

Depoyu klonla veya ZIP’i aç, ardından bu komutu depo kökünden çalıştır. Seçtiğin ACP aracında yerel oturumun hazır olmalı. Codex ve Claude profilleri Node.js ve `npx`, Vibe profili `vibe-acp` gerektirir. [Anahtarsız örnek yapılandırma](config.example.json)

Hazır profiller **Mistral Vibe**, **Claude Code** ve **Codex**. Anahtarsız yerel zincir testleri ve ekip üyesinin temiz klasör provası için [test ve prova adımlarına](docs/cekirdek-acp.md#testler), gerçek adaptör koşuları için [karşılaştırma belgesine](docs/coklu-arac-testi.md) bak.

Linux’ta `python3 baslat.py --sadece-kur` Chromium için eksik sistem paketleri bulunursa kurulum onayı ister. Onaydan sonra Playwright gerekli paketleri kurar ve Chromium’u yeniden açarak doğrular. macOS ve Windows aynı başlatıcıyla tarayıcı kurulumunu tamamlar.

## Klasör Yapısı

| Yol | Amaç |
|---|---|
| `src/` | Kod: simülasyon, analiz ve görselleştirme betikleri |
| `data/` | Üretilen veri dosyaları (`.csv`, `.json`) |
| `visuals/` | Dışa aktarılmış grafikler (`.png`) |
| `docs/` | `veri-sozlugu.md`, [ACP](docs/cekirdek-acp.md), [ACP testleri](docs/coklu-arac-testi.md) |
| `tests/` | `test-cases.md`, `test-log.md` |
| `reports/` | Haftalık sprint raporları (`report-wXX.md`) |
| `exchange/` | Görev 3 veri değişimi (`output.csv`) |
