# VBA BANKACILIK— Grup C

VBA II (Veri Bilimi ve Analitik) dersi kapsamındaki **veri şirketi simülasyonu** çalışma deposu.

Ajan 1 TCMB piyasa verisini toplar. Ajan 2 bu veriyi sentetik banka işlemleriyle eşleştirir. Ajan 3 analizi denetler ve nihai rapor ya da gerekçeli red üretir. [Canlı zincirin banka verisi](#kaggle-saml-d) · [Gerçek koşu örnekleri](docs/coklu-arac-testi.md)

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

### Derste canlı gösterim

1. ZIP'i bir klasöre çıkar. Windows'ta `python baslat.py` veya `Baslat-Windows.cmd`, macOS ve Linux'ta `python3 baslat.py` kullan. İlk kurulum ve canlı veri için internet gerekir. Açılan terminali açık tut.
2. Öğretim elemanının kendi hesabıyla kullanacağı ACP aracını seç. **+ 5 örnek işlem** ile aynı müşteriye beş işlem ekle. **Analiz eşikleri** bölümünde 500.000 TL, 3× ve %2 değerlerini kontrol et.
3. **Analizi başlat** ile çalıştır. Her izin ekranında ajanı, betiği, girdi ve çıktı yollarını doğrula. Beklenmeyen komuta izin verme. **Durdur** koşuyu sonlandırır.
4. Piyasa kartlarında TCMB tarihini ve kaynak bağlantılarını göster. **İşlem analizi** bölümünde `EK-` ara. Nihai raporda EK-4 ve EK-5'i seçerek tutarları eşikle ve iki ajanın gerekçeleriyle karşılaştır. Tek bültende önceki kur yoksa değişim oranı hesaplanamaz.
5. Onaylanan JSON raporunu ve JSONL oturumunu indir. **Kontrollü geri gönderme** ile ayrı bir koşu başlat. Ajan 3'ün gerekçeli reddini ve Ajan 2'nin yeni turunu koşu kaydında göster. Her koşunun kanıtı kendi `runs/` dizinindedir.

[Mobil görünüm](docs/web-demo-390.png) · [Gerçek koşunun 505 işlemi](docs/web-sonuc.png) · [İşlem karşılaştırması](docs/web-denetim.png) · [Duyuru 14](https://github.com/MAKU-VBA-GBT-II/ders/blob/HEAD/Duyuru-14_2026-12-10.md)

Panel hesap girişi istemeden açılır. Araç kurulumu koşu başlatıldığında yapılır. Görevi ve eşikleri düzenleyebilir, her satıra döviz kodu ve TL tutarı yazarak en çok 20 sentetik işlem ekleyebilirsin (örneğin USD 650000.50). Gerçek müşteri verisi girme. İki kurla 500 SAML-D işlemi üretilir. Ek tutarlar zaten TL cinsindedir. Her döviz için ayrı bir sentetik müşteri kullanılır. Aynı dövizden en az dört satır ekleyerek medyan eşiğini sınayabilirsin. Sonuçlarda **İnceleme** filtresi yalnızca takip gerektiren satırları gösterir. Her sayfada beş işlem yer alır. **Durdur** çalışan zinciri ve alt süreçlerini sonlandırır.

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

## Kaggle SAML-D

Canlı zincir [SAML-D](https://www.kaggle.com/datasets/berkanoztas/synthetic-transaction-monitoring-dataset-aml) sentetik banka işlemlerinden oluşturulan [500 kayıtlık örneklemi](data/saml-d-500.csv) kullanır. Çalıştırmak için Kaggle hesabı veya ek indirme gerekmez. Görev 1 verisi ayrı tutulur.

Kaynak CSV sırasıyla ilk 250 Euro ve ilk 250 US dollar ödemesi seçildi. `Payment_currency` kodları EUR ve USD olarak değiştirildi. `Amount` korundu. `Sender_account` değerleri ilk görülme sırasıyla 161 müşteri koduna eşlendi. İşlem kimliğindeki sayı başlıktan sonraki kaynak kayıt sırasıdır. Kaynak etiketleri kullanılmaz. Örneklem, genel işlem dağılımını temsil etmez.

Demo için tarihler ve saatler [TCMB bültenine uyarlanır](docs/cekirdek-acp.md). Ajan 2, TRY tutarını ve müşteri geçmişini değerlendirir. İnceleme kararı suç tespiti anlamına gelmez.

Örneklemi yeniden üretmek için Kaggle ZIP dosyasını indirip depo kökünde `python src/saml_ornekle.py "SAML-D.zip"` çalıştırın. Dosya adını indirdiğiniz arşive göre düzenleyin.

Kaynak ve uyarlanmış veri [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) kapsamındadır. B. Oztas, D. Cetinkaya, F. Adedoyin, M. Budka, H. Dogan ve G. Aksu, [Enhancing Anti-Money Laundering: Development of a Synthetic Transaction Monitoring Dataset](https://doi.org/10.1109/ICEBE59045.2023.00028), ICEBE 2023, s. 47–54.
