# Repository Skill Envanteri (AGENTS.md)

Bu dosya, projedeki yapay zekâ ajanlarının (skills) envanterini ve kullanım talimatlarını içerir.

## Kullanım ve Teslim Kuralı

Rolüne uygun `skills/<rol>-<iş>/SKILL.md` dosyasını çalışmaya başlamadan önce oku. Her beceri amaç, adım adım talimat, kullanılan dosyalar ve çalıştırma yöntemini içermelidir. Teslim yorumuna gerçekten kullanılan beceri ve araç için tek satır kanıt ekle: `Kanıt: skills/<rol>-<iş>/SKILL.md becerisini kullanarak <araç> ile ürettim.`

## Mevcut Skill'ler

### 1. PM Raporlama Skill'i
- **Konum:** `skills/pm-rapor/SKILL.md`
- **Sorumlu:** PM (Rüveyda Başboğa)
- **Açıklama:** Haftalık sprint raporlarını derler ve `reports/` klasörüne kaydeder.

### 2. BE Veri Üretim Skill'i
- **Konum:** `skills/be-veri/SKILL.md`
- **Sorumlu:** BE (Backend)
- **Açıklama:** Bankacılık sentetik verisini üretir ve veri sözlüğünü hazırlar.

### 3. DQ Analiz Skill'i
- **Konum:** `skills/dq-analiz/SKILL.md`
- **Sorumlu:** DQ (Analist)
- **Açıklama:** Bankacılık verisini analiz eder ve metrik dokümanı oluşturur.

### 4. FE Görselleştirme Skill'i
- **Konum:** `skills/fe-gorsel/SKILL.md`
- **Sorumlu:** FE (Görselleştirici)
- **Açıklama:** Analiz sonuçlarından grafikler (PNG) üretir.

### 5. DQ Test Skill'i
- **Konum:** `skills/dq-test/SKILL.md`
- **Sorumlu:** DQ (Kalite/Test)
- **Açıklama:** Veri ve kod kalitesi için test senaryolarını hazırlar.

### 6. Ajan 1 Skill'leri

- [Alma](skills/ajan1-alma/SKILL.md) TCMB kur bülteni veya ECB karar listesini tarayıcıyla okur.
- [İşleme](skills/ajan1-isleme/SKILL.md) piyasa olayını mesaj biçimine dönüştürür.
- [Teslim](skills/ajan1-teslim/SKILL.md) canlı JSON çıktısını ve oturum kanıtını kontrol eder.

### 7. Ajan 2 Skill'leri
- **Sorumlu:** Ajan 2 (Rüveyda Başboğa)
- **Alma:** [ajan2-alma](skills/ajan2-alma/SKILL.md) çok günlük kur verisini doğrular, hatalı kaydı alan yoluyla Ajan 1’e bildirir.
- **İşleme:** [ajan2-isleme](skills/ajan2-isleme/SKILL.md) USD ve EUR eşiklerini ayrı uygular. Müşteri geçmişini döviz bazında tutar. Kur yalnız değişim sinyalinde kullanılır.
- **Teslim:** [ajan2-teslim](skills/ajan2-teslim/SKILL.md) özgün tutarı, döviz kodunu, kaynak ve zaman bilgilerini kontrol eder. Gerekçeli kararları Ajan 3’e iletir.
- [Duyuru 14 görevleri, testler ve sunum hazırlığı](docs/ajan2/duyuru14-92-94.md)

### 8. Ajan 3 Skill'leri
- **Sorumlu:** Ajan 3 (Gürol Pekmezci)
- **Alma:** [ajan3-alma](skills/ajan3-alma/SKILL.md) Ajan 2 çıktısını ve banka CSV'sini alır, tutarlılığı ve kaynakları doğrular.
- **İşleme:** [ajan3-isleme](skills/ajan3-isleme/SKILL.md) açıklanamayan işlemleri etiketler ve kararları gerekçeleriyle raporlar.
- **Teslim:** [ajan3-teslim](skills/ajan3-teslim/SKILL.md) onay ve red zarflarıyla nihai raporu kontrol eder.

## Çekirdek ve Arayüz

`python baslat.py` ile ACP araç seçimini ve üç ajanlı web panelini aç. Terminal için `python baslat.py --terminal` kullan.
`python baslat.py --sadece-kur` ile izole kurulumu doğrulayabilirsin.
Tek ajan demosu, izin yönetimi ve oturum kaydı için [Çekirdek kullanım belgesini](docs/cekirdek-acp.md) izle.

Çekirdek değişikliklerinde izole ortamda tüm testleri, yerel JSON-RPC zincirini ve geri gönderme sınırını doğrula. Gerçek ACP kanıtı için aynı görevi iki araçla çalıştır ve [çoklu araç belgesine](docs/coklu-arac-testi.md) kaydet. Yeni kayıtları paylaşmadan önce incele ve tarihsel oturum kayıtlarını koru.

Linux kurulumunu başlatıcı üzerinden doğrula. Sistem paketleri eksikse kullanıcı onayı veya onaylı CI ortamı gerekir. Ajan 3 tam hesaplama denetimi desteklendiğinde aynı turun özgün piyasa JSON’unu ve Ajan 2’nin etkin eşiklerini Çekirdek aktarır.
