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

Python 3.10 veya üzeriyle depo kökünde `python baslat.py` çalıştır. Başlatıcı izole Python ortamını ve Chromium'u hazırlar, ardından canlı ders demosunu tarayıcıda açar. Yalnızca kurulum için `python baslat.py --sadece-kur`, terminal arayüzü için `python baslat.py --terminal` kullan. [ACP kurulum ve kullanım kılavuzu](docs/cekirdek-acp.md)

Depoyu klonla veya ZIP’i aç, ardından bu komutu depo kökünden çalıştır. Başlatıcı x64 ve ARM64 sistemlerde seçilen ACP aracını hazırlar. Codex ve Claude için Node.js ve ilgili paketler proje içindeki `.venv/acp/` dizinine kurulur. Vibe sistemde bulunamazsa ayrı bir Python ortamına kurulur. İlk Codex kullanımında tarayıcıda kendi hesabınla giriş yap. `--sadece-kur` varsayılan Codex aracını da kurar ve hesap girişi istemeden çıkar. [Anahtarsız örnek yapılandırma](config.example.json)

![Canlı işlem denetimi paneli](docs/web-demo.png)

Panel hesap girişi istemeden açılır. Araç kurulumu koşu başlatıldığında yapılır. Görevi ve eşikleri düzenleyebilir, her satıra döviz kodu ve TL tutarı yazarak en çok 20 sentetik işlem ekleyebilirsin (örneğin USD 650000.50). Gerçek müşteri verisi girme. Varsayılan 12 işlemde her döviz için üç ticari işlemden sonra medyan eşiği 600.000 TL olur. 550.000 TL bu eşiğin altında kalır, 850.000 TL incelemeye girer. **Durdur** çalışan zinciri ve alt süreçlerini sonlandırır.

GRUP_C_ACP_TIMEOUT her ACP isteği için yanıt bekleme süresini saniye olarak belirler (varsayılan 300). Süre aşılırsa çekirdek adaptörü kapatır ve oturuma acp_zaman_asimi yazar.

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
