# GROUP C | AI COMPANY

## Yeni VBA Bankacılık sunum paneli

`python baslat.py` artık koyu yeşil **Multi-Agent Banking Intelligence** panelini açar. Operasyon, İşlemler, Sonuç raporu, Geçmiş ve Teknik detaylar sekmeleri; filtre, sıralama, sayfalama, PDF/Excel indirme ve ACP izin kontrolleri bulunur.

Başlangıçta 30 Aralık sunum örneği gösterilir; gerçek ACP kanıtı değildir. Verilen USD/EUR kurları ve tarihsel TL eşik kuralı ile 500 SAML-D satırı yeniden hesaplanır. Yeni canlı koşular güncel döviz bazlı çekirdek kurallarını kullanır. Eski arayüz arşiv amacıyla `python baslat.py --eski-panel` üzerinden erişilebilir. Sunum örneği çevrimdışı olarak `python soft-fintech/server.py` ile de açılabilir; gerçek ACP çalıştırmak için normal başlatıcıyı kullanın.


**Çok Ajanlı Şirket Yönetim Merkezi · VBA Bankacılık**

[Ders demosu rehberi](docs/demo-rehberi.md) · [Ortak mesaj sözleşmesi](docs/mesaj-bicimi.md) · [Test günlüğü](tests/test-log.md)

VBA II (Veri Bilimi ve Analitik) dersi kapsamındaki **veri şirketi simülasyonu** çalışma deposu.

Ajan 1 TCMB piyasa verisini toplar. Ajan 2 bu veriyi sentetik banka işlemleriyle eşleştirir. Ajan 3 analizi denetler ve nihai rapor ya da gerekçeli red üretir. [Canlı zincirin banka verisi](#kaggle-saml-d) · [Gerçek koşu örnekleri](docs/coklu-arac-testi.md)

## Ajan 2 döviz analizi (#93)

[CSV şeması](docs/veri-sozlugu.md) ve [JSON sözleşmesi](docs/mesaj-bicimi.md) ile bağımsız analiz aşağıdaki komutla çalışır. Girdiler aynı oturuma ait olmalıdır.

```powershell
python src/ajan2_analiz.py analiz --piyasa ajan1-t0.json --banka banka.csv --cikti ajan2.json --canli-zorunlu
python -m unittest discover -s tests -p "test_ajan2*.py"
```

Sabit sınırlar SAML-D içindeki 250’şer gözlemin sıralı 238. tutarıdır. USD için 20.981,53 ve EUR için 22.103,20 kullanılır. İstenirse `--usd-esigi` ve `--eur-esigi` ayrı verilir. Aynı müşteri ve dövizde üç önceki işlemden itibaren eşik en az medyanın üç katıdır. Kur yalnız değişim sinyalinde kullanılır. Eski TL oturumları yalnız tarihsel kanıttır.

[Kutu grafiği ve açıklaması](docs/ajan2/duyuru14-92-94.md)

## Çekirdek mimarisi ve ortak mesaj sözleşmesi

Yerel tarayıcı paneli görev metnini ve eşikleri Çekirdek'e iletir. Çekirdek her rol için seçilen ACP adaptörünü çalıştırır, rolün üç beceri dosyasını okur, özetlerini kaydeder ve içeriklerini rol istemine ekler. Okuma izi dosyanın isteme eklendiğini gösterir. Ajanın ne yaptığını doğrulamak için araç kimliği ve çıktı kayıtlarını da kontrol edin.

1. **Ajan 1** TCMB bültenini tarayıcıyla alır, kurun kaynak adresini ve üretim zamanını ortak JSON'a yazar.
2. **Ajan 2** piyasa girdisini ve Çekirdek'in hazırladığı banka CSV'sini okur. Tutar, medyan ve kur değişim eşiği üzerinden gerekçeli işlem etiketi üretir.
3. **Ajan 3** CSV kapsamını ve hesapları kaynak verilerle yeniden denetler. Onay zarfı ile rapor ya da hedef ajan, gerekçe ve sorunlu alanları içeren red zarfı üretir.

Çekirdek dosyaları oturum kimliği ve tur numarasıyla ayırır. İş kuralı reddi önceki ajana gider. İkinci geri göndermeden sonra hata sürerse zincir durur. İzin reddi o koşuyu durdurur. Bu durumda otomatik izin veya yeniden deneme uygulanmaz.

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

## Sistem gereksinimleri ve kurulum

Python 3.10+, internet, yazılabilir bir klasör ve gerçek görev için seçilen araçta doğrulanmış hesap gerekir. Windows'ta `python baslat.py`, macOS ve Linux'ta `python3 baslat.py` kullanın. Codex ve Claude için Node.js, npm ve ACP paketlerini başlatıcı proje içinde hazırlar. Mistral Vibe kendi ACP çalıştırıcısını kullanır. Anahtarları görev metnine veya JSON dosyalarına koymayın. Araç profilleri `config.json` ve `config.example.json` içinde tanımlıdır. Hesap bilgileri sağlayıcının kendi uygulamasında kalır.

Python 3.10 veya üzeriyle depo kökünde `python baslat.py` çalıştır. Başlatıcı izole Python ortamını ve Chromium'u hazırlar, ardından canlı ders demosunu tarayıcıda açar. Yalnızca kurulum için `python baslat.py --sadece-kur`, terminal arayüzü için `python baslat.py --terminal` kullan. [ACP kurulum ve kullanım kılavuzu](docs/cekirdek-acp.md)

Depoyu klonla veya ZIP’i aç, ardından bu komutu depo kökünden çalıştır. Başlatıcı x64 ve ARM64 sistemlerde seçilen ACP aracını hazırlar. Codex ve Claude için Node.js ve ilgili paketler proje içindeki `.venv/acp/` dizinine kurulur. Vibe sistemde bulunamazsa ayrı bir Python ortamına kurulur. İlk Codex kullanımında tarayıcıda kendi hesabınla giriş yap. `--sadece-kur` varsayılan Codex aracını da kurar ve hesap girişi istemeden çıkar. [Anahtarsız örnek yapılandırma](config.example.json)

![Oturum süreleri, faaliyetler ve işlem zamanları](docs/ajan2/grafikler-1440.png)

[390 piksel grafikler](docs/ajan2/grafikler-390.png) · [İşlem tablosu](docs/ajan2/tablo-1440.png) · [Geri dönüş akışı](docs/ajan2/geri-donus-1440.png) · [PM inceleme notu](reports/duyuru-14-ajan2/23-aralik/inceleme.md)

Bu görsellerde 23 Aralık kayıtlı oturumunun verileri kullanıldı. Geri dönüş görseli 22 Aralık kontrollü denemesine aittir. [Panel başlangıç görünümü](docs/web-demo.png)

[23 Aralık yerel prova kaydı ve doğrulama adımları](reports/duyuru-14-ajan2/23-aralik/teslim.md) · [505 işlem, masaüstü](docs/ajan2/23-aralik-1440.png) · [Mobil](docs/ajan2/23-aralik-390.png)

Web panelinde Codex ACP ile 505 işlem yeniden hesaplandı. 437 işlem piyasa ile uyumluydu, 68 işlem ek incelemeye ayrıldı. Bu sonuçlar 22 Aralık bültenine aittir. Yeni bülten ve eşikler sonuçları değiştirebilir.

### Derste canlı gösterim

1. ZIP'i bir klasöre çıkar. Windows'ta `python baslat.py` veya `Baslat-Windows.cmd`, macOS ve Linux'ta `python3 baslat.py` kullan. İlk kurulum ve canlı veri için internet gerekir. Açılan terminali açık tut.
2. Öğretim elemanının kendi hesabıyla kullanacağı ACP aracını seç. **+ 5 örnek işlem** ile aynı müşteriye beş işlem ekle. **Analiz eşikleri** bölümünde 20.981,53 USD, 22.103,20 EUR, 3× ve %2 değerlerini kontrol et.
3. **Görevi Başlat** ile çalıştır. Her izin ekranında ajanı, betiği, girdi ve çıktı yollarını doğrula. Beklenmeyen komuta izin verme. **Durdur** koşuyu sonlandırır.
4. Piyasa kartlarında TCMB tarihini ve kaynak bağlantılarını göster. **İşlem analizi** bölümünde `EK-` ara. Nihai raporda EK-4 ve EK-5'i seçerek tutarları eşikle ve iki ajanın gerekçeleriyle karşılaştır. Tek bültende önceki kur yoksa değişim oranı hesaplanamaz.
5. Onaylanan JSON raporunu ve JSONL oturumunu indir. **Kontrollü geri gönderme** ile ayrı bir koşu başlat. Ajan 3'ün gerekçeli reddini ve Ajan 2'nin yeni turunu koşu kaydında göster. Her koşunun kanıtı kendi `runs/` dizinindedir.

[Mobil görünüm](docs/web-demo-390.png) · [Gerçek koşunun 505 işlemi](docs/web-sonuc.png) · [İşlem karşılaştırması](docs/web-denetim.png) · [Duyuru 14](https://github.com/MAKU-VBA-GBT-II/ders/blob/HEAD/Duyuru-14_2026-12-10.md)

Panel hesap girişi istemeden açılır. Araç kurulumu koşu başlatıldığında yapılır. Görevi ve eşikleri düzenleyebilir, her satıra döviz kodu ve o para birimindeki tutarı yazarak en çok 20 sentetik işlem ekleyebilirsin (örneğin USD 650000.50). Gerçek müşteri verisi girme. İki kurla 500 SAML-D işlemi üretilir. Ek tutarlar yazılan döviz cinsindedir. Her döviz için ayrı bir sentetik müşteri kullanılır. Aynı dövizden en az dört satır ekleyerek medyan eşiğini sınayabilirsin. Sonuçlarda **İnceleme** filtresi yalnızca takip gerektiren satırları gösterir. Her sayfada beş işlem yer alır. **Durdur** çalışan zinciri ve alt süreçlerini sonlandırır.

`GRUP_C_ACP_TIMEOUT` izin bekleme dahil her ACP isteğinin toplam süresini, `GRUP_C_IZIN_TIMEOUT` ise tek bir izin için üst sınırı saniye cinsinden belirler. İkisi de varsayılan olarak 300 saniyedir. İlk dolan sınırda oturum kapatılır, bekleyen izin iptal edilir ve `izin_zaman_asimi` kaydedilir. Adaptör yanıt vermezse Çekirdek onu kapatır ve `acp_zaman_asimi` yazar. Başlatıcıda kısa ortam kontrolleri için 90 saniye, bağımlılık ve Chromium kurulum adımları için 600 saniye sınırı vardır.

Hazır profiller **Mistral Vibe**, **Claude Code** ve **Codex**. Anahtarsız yerel zincir testleri ve ekip üyesinin temiz klasör provası için [test ve prova adımlarına](docs/cekirdek-acp.md#testler), gerçek adaptör koşuları için [karşılaştırma belgesine](docs/coklu-arac-testi.md) bak.

Linux’ta `python3 baslat.py --sadece-kur` Chromium için eksik sistem paketleri bulunursa kurulum onayı ister. Onaydan sonra Playwright gerekli paketleri kurar ve Chromium’u yeniden açarak doğrular. macOS ve Windows aynı başlatıcıyla tarayıcı kurulumunu tamamlar.

## Gerçek sonuçlar ve doğrulama

Eski TL koşusunda 22 Aralık bülteninde 505 işlemin 437'si uyumlu, 68'i inceleme gerektiren işlem olarak etiketlendi. EK-5 için 850.000 TL tutar, 630.000 TL eşiğini 220.000 TL aştı. Önceki kur bulunmadığı için kur değişim oranı hesaplanamadı.

[Normal Codex oturumu](runs/20261222T200813406161Z-72d5b1ab/oturum.jsonl) · [Rapor](runs/20261222T200813406161Z-72d5b1ab/rapor-t0.json) · [Geri gönderme oturumu](runs/20261222T123430931529Z-c309636d/oturum.jsonl) · [Denetim ekranı](docs/web-denetim.png)

Görev sayaçları yalnızca o panel sunucusu açıkken başlatılan görevleri kapsar. İptaller ayrı sayılır. Hazır durumu yerel çalıştırıcıyı, Bağlandı durumu gerçek ACP oturumunu gösterir. Kayıtlı testler geçmiş kanıtlardır. Her canlı görev kendi verisini üretir.

## Testler ve GitHub Actions

`python baslat.py --sadece-kur` sonrasında Windows'ta aşağıdaki komutları çalıştırın. Linux veya macOS'ta çalıştırıcı olarak `.venv/bin/python` kullanın.

```powershell
.venv/Scripts/python.exe -B -m unittest discover -s tests -v
.venv/Scripts/python.exe -B tests/canli_panel_kontrol.py
```

[Çapraz işletim sistemi iş akışı](.github/workflows/capraz-os-test.yml) PR ve main push olaylarında Windows, macOS ve Ubuntu üzerinde çalışır. Yerel test adaptörü gerçek sağlayıcı kullanmaz. Test kayıtları geçici klasördedir ve `mod=yerel_test` taşır. Tarayıcı testi gerçek kayıtları test bağlamında okur. Web panelindeki GitHub CI kontrolü sadece aynı commit'e ait çalışma sonuçlarını kabul eder. Yerel değişiklik, ağ hatası veya eşleşmeyen sürüm varsa doğrulanmamış olarak kalır.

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

Demo için tarihler ve saatler [TCMB bültenine uyarlanır](docs/cekirdek-acp.md). Ajan 2, özgün döviz tutarını ve müşteri geçmişini değerlendirir. İnceleme kararı suç tespiti anlamına gelmez.

Örneklemi yeniden üretmek için Kaggle ZIP dosyasını indirip depo kökünde `python src/saml_ornekle.py "SAML-D.zip"` çalıştırın. Dosya adını indirdiğiniz arşive göre düzenleyin.

Kaynak ve uyarlanmış veri [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) kapsamındadır. B. Oztas, D. Cetinkaya, F. Adedoyin, M. Budka, H. Dogan ve G. Aksu, [Enhancing Anti-Money Laundering: Development of a Synthetic Transaction Monitoring Dataset](https://doi.org/10.1109/ICEBE59045.2023.00028), ICEBE 2023, s. 47–54.

## Ajan 1 – Son beş TCMB bülteni

`python src/ajan1_topla.py --cikti runs/demo/ajan1.json` son beş yayın gününün USD ve EUR alış kurlarını toplar. Hafta sonları ve bülten bulunmayan günler atlanır. Her döviz için son iki yayın karşılaştırılabilir. [Canlı örnek ve doğrulama](reports/ajan1-93/README.md)
