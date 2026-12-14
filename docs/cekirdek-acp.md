# Çekirdek ve Arayüz

Çekirdek, tek bir Zed ACP ajanını alt süreç olarak başlatır. Standart girdi ve çıktıdan satır başına bir JSON-RPC 2.0 mesajı gönderilir. Varsayılan araç Codex ACP adaptörüdür.

## Kurulum

Depo kökünde Python 3.10 veya üstüyle başlat. Sistemde komut `python3` olarak kayıtlıysa örneklerde `python` yerine onu kullan.

```console
python baslat.py --sadece-kur
python baslat.py
```

İlk komut bağımlılıkları ve Playwright Chromium’u `.venv/` altında kurar ve doğrular. İkinci komut aynı kurulumu kullanır, terminalde araç seçimini açar ve üç ajanlı zincir için iş metnini ister. İlk kurulum için internet erişimi gerekir. Linux'ta Chromium’un ihtiyaç duyduğu sistem kütüphaneleri dağıtımda hazır olmalı.

Claude Code ve Codex profilleri için Node.js ve `npx`, Mistral Vibe için `vibe-acp` erişilebilir olmalı. Windows'ta Çekirdek `npx.cmd` kullanır. Seçilen aracın kendi kimlik doğrulamasını tamamla. Codex oturumu `codex login status` ile kontrol edilebilir. Ayar dosyasına API anahtarı veya şifre ekleme.

Vibe’da gerçek ACP izin isteklerini operatöre ileten `ask` politikası ve boş kabuk izin listeleri için [Windows ve POSIX koşu örneklerini](coklu-arac-testi.md#mistral-vibe-izin-ayarları) kullan.

## Terminal demosu

Depo kökünde şu komutu çalıştır:

```powershell
python src/cekirdek.py
```

İstemci sırasıyla `initialize`, `session/new` ve `session/prompt` mesajlarını gönderir. Varsayılan görev, `data/ornek-ajan1.json` dosyasını terminal komutuyla okuyup veri türünü, döviz kodlarını ve piyasa olaylarının sayısını özetlemektir. Beklenen özet örnek veri, USD ve EUR, bir piyasa olayıdır.

İzin istendiğinde ekrandaki araç başlığını ve komutu incele. `e` bir kez izin verir, `h` veya Enter reddeder. Adaptör uygun tek seferlik seçeneği sunmazsa istek iptal edilir. Hangi işlemlerde izin sorulacağını adaptörün oturum modu belirler. Codex için varsayılan mod `workspace-write` olarak ayarlanmıştır.

`python baslat.py --arac codex --izin-demosu` tek seferlik ACP izni ister. Demo, Windows PowerShell’de `Get-Content`, macOS ve Linux’ta `cat` ile aynı örnek dosyayı okur. Onay ve red yollarını görmek için iki ayrı çalıştırma yap.

Yanıt terminale parça parça gelir. `logs/yerel-*.jsonl` dosyasında UTC zaman damgaları, protokol adımları, araç başlıkları, izin kararları ve bitiş nedeni bulunur. Her satır bir JSON nesnesidir. Varsayılan yerel kayıtlar Git tarafından yoksayılır. Paylaşılacak bir çalıştırma için yeni bir yol seçilebilir. Kaydı paylaşmadan önce araç başlıklarının özel bilgi içermediğini kontrol et.

```powershell
python src/cekirdek.py --kayit logs/benim-demom.jsonl
```

## Araç değiştirme

`--arac vibe`, `--arac claude` veya `--arac codex` ile hazır profil seç. Seçim verilmediğinde doğrudan Çekirdek komutu varsayılan Codex profilini kullanır. `--arac-sec` seçim menüsünü açar.

```console
python baslat.py --arac claude --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

`--ayar dosya.json` ile alternatif ayar kullanabilirsin. `config.example.json` hazır profil biçimini gösterir. Önceki tek araç biçimindeki `komut`, `argumanlar` ve isteğe bağlı `ortam` alanları da `--ayar` ile kullanılabilir.

## Testler

```console
python baslat.py --sadece-kur
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

macOS ve Linux:

```sh
./.venv/bin/python -B -m unittest discover -s tests -v
```

Test paketi yerel ACP alt süreciyle standart akışlar üzerinden JSON-RPC konuşur. Yerel XML bülteni, Ajan 1’in mevcut dönüştürücüsüyle işlenir. Ajan 2 ve Ajan 3 kendi betikleriyle çalışır. Normal onay, izin reddi, kontrollü yeniden analiz ve üçüncü redde çıkış kodu 2 test edilir. Bu senaryolar için ACP hesabı, API anahtarı veya canlı TCMB erişimi gerekmez.

[Çapraz OS iş akışı](../.github/workflows/capraz-os-test.yml) PR ve `main` push olaylarında Windows, macOS ve Linux üzerinde temiz kurulum ve tüm testleri çalıştırır. Gerçek adaptör karşılaştırması için [çoklu araç koşu belgesini](coklu-arac-testi.md) kullan.

### Temiz klasör provası

Çekirdek dışındaki bir ekip üyesi aynı sürümü boş bir klasöre alır. Python sürümünü kaydeder, `python baslat.py --sadece-kur` komutunu iki kez çalıştırır ve ikinci çalıştırmada kurulumun tekrarlanmadığını kontrol eder. Yukarıdaki izole test komutuyla normal zincir, geri gönderme ve tur sınırını doğrular. Kullanabildiği gerçek ACP aracı varsa `python baslat.py` ile araç menüsünü açar ve görevi başlatır. İşletim sistemi, Python sürümü, komutlar ve sonuçlar prova kanıtına eklenir.

## Gerçek oturum kayıtları

Windows'ta Codex ACP 2.13.0 ve yerel ChatGPT oturumu ile iki doğrulama yapıldı.

- [İzin verilen oturum](../logs/acp-hafta1-onay.jsonl) komutu tamamladı. Ajan terminalde örnek veri, USD ve EUR, bir piyasa olayı sonucunu verdi. ACP bitiş nedeni `end_turn`.
- [İzin reddedilen oturum](../logs/acp-hafta1-red.jsonl) dosya okuma çağrısını durdurdu. ACP bitiş nedeni `cancelled`.

Adaptör 2.13.0, başarılı oturumun sonucundan sonra arka plandaki komut listesini yayımlarken kapanış uyarısı verebilir. Düzeltilmiş yerel adaptörü derlemek ve Çekirdek'ten seçmek için [Issue #48 adaptör düzeltmesi](cekirdek-acp-issue-48.md#adaptör-düzeltmesi) adımlarını izleyin. Doğrulama için terminaldeki oturum sonucuna ve JSONL kaydına bakın.

## İnşa Haftası 2 — üç ajanlı zincir

Depo kökünde başlatıcıyı kullan. Ajan 1, başlatıcının kurduğu Playwright Chromium ile çalışır.

```powershell
python baslat.py --arac-sec --zincir
```

İş metnini terminalde gir. Tek komutla iş ve alternatif ACP ayar dosyası da seçilebilir.

```powershell
python baslat.py --zincir --ayar config.json --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

Her rol yeni bir ACP oturumunda çalışır. Terminal ACP aracını, rolü, geri gönderme turunu ve canlı ajan yanıtını gösterir. İzin isteğinde komutu kontrol et. **e** bir kez onaylar, **h** veya Enter reddeder. Adaptörün rol betiği için ACP izin isteği göndermesi ve istekte komutu tanımlaması gerekir. Bu izin kaydı yoksa zincir adımı kabul etmez. Adaptörün kendi izin isteme davranışı oturum moduna bağlıdır. Bir araç izni reddedildiğinde zincir durur.

Çekirdek Ajan 1'i `--kaynak tcmb` ile başlatır ve her çağrıya o oturumun ve turun çıktı yolunu verir. Ajan 1'e geri gönderildiğinde komuta red zarfının yolu da eklenir.

Çekirdek, Ajan 1'in aynı koşuda ürettiği canlı kur kayıtlarından `sentetik-demo-banka-t<N>.csv` dosyasını oluşturur. Her bülten kaydı bir sentetik işlem üretir. Tarih, döviz kodu ve işlem saati bülten kaydından gelir. Sentetik TRY tutarı, 100 birim dövizin bültendeki alış kuru üzerinden hesaplanır. Dosya oturum dizinindedir. Orijinal banka CSV'si bu akışta kullanılmaz.

Ajan 2, `analiz --canli-zorunlu` ile çalışır. Çekirdek, analizdeki her referans kur için Ajan 1 kaydının içeriğini, İstanbul takvimindeki işlem gününü, döviz kodunu ve yayım zamanını doğrular. En az bir eşleşme gerekir. Ajan 2 ile Ajan 3'e aynı CSV yolu verilir. Çekirdek, her çağrıdan önce ve sonra CSV'nin ve önceki ajandan gelen JSON girdisinin SHA-256 özetini karşılaştırır. Ajan 3 onayında nihai rapor gösterilir.

Kabul edilen red zarfı, hedef ajanına gerekçesi ve sorunlu alanlarıyla iletilir. Sıra hedef ajandan yeniden başlar. Ajan 1 yeniden bülten toplarsa Çekirdek o turun bülteninden yeni CSV üretir. Ajan 2 yeniden analiz yaparsa o bültene ait aynı CSV ile çalışır. Üçüncü red, iki geri gönderme kullanıldığı için zinciri kontrollü durdurur.

### Ajan 3 ile kontrollü red provası

```powershell
python baslat.py --zincir --denetim-red-demosu --gorev "Canlı TCMB kurlarıyla Ajan 3 red ve yeniden analiz provasını çalıştır"
```

Gürol ile birlikte Ajan 3'e verilen ilk komutta `kontrollu-denetim-girdisi-t<N>.json` yolunu ve sentetik CSV yolunu inceleyin. Bu kopya, aynı koşudaki Ajan 2 çıktısından türetilir. Çekirdek, referans kuru bulunan bir işlemin yalnızca `analiz_sonucu` alanını `yetersiz_veri` yapar ve değişikliği dosya özetleriyle kaydeder. Beklenen gerçek Ajan 3 yanıtı `ajan2` hedefli, `analiz_sonucu` alanını gösteren gerekçeli reddir. Sonraki Ajan 2 çalıştırması canlı piyasa girdisini ve aynı CSV'yi kullanır. Ajan 3 bu kez yeni, doğrudan analiz çıktısını denetler.

Çıkış kodları onayda 0, dosya/protokol/izin hatasında 1, geri gönderme sınırında 2 ve kullanıcı kesmesinde 130'dur. Ajan 2 ve Ajan 3'ün varsayılan kaynak yaş sınırı yedi gündür. TCMB bülteni bu sınırı aşarsa Ajan 2 red döndürebilir. Tekrar toplama aynı bülteni bulabilir. Operatörün uydurma yayın tarihi, örnek veri veya değiştirilmiş eşikle koşuyu onaylatması teslim kanıtı sayılmaz.

Her çalıştırmanın olay kaydı `runs/<oturum-id>/oturum.jsonl` dosyasındadır. Rol çıktıları `ajan1-t0.json`, `ajan2-t0.json`, `ajan3-t0.json` ve `rapor-t0.json` biçiminde aynı dizine yazılır. Sayı geri gönderme turudur. Olay kaydı zaman, rol, ACP aracı, adaptörün bildirdiği çağrı ayrıntıları ve izin kararı ile dosya yolları ve SHA-256 özetleri içerir. Piyasa kaynağının URL'leri çıktıdan ayrıca kaydedilir. Bir rol betiğinin kendi tarayıcı alt çağrıları ACP adaptörünün bildirdiği ayrıntılarla sınırlıdır. Oturumlar varsayılan olarak Git dışında tutulur.

Araç olaylarında `tur` geri gönderme numarasıdır, `arac_turu` ise adaptörün bildirdiği türdür. Çağrı, izin ve sonuç aynı `arac_id` ile kaydedilir. Ara dosya ve red kaydı, çıktı yolu tek bir izinli rol komutuyla eşleştiğinde aynı kimliği taşır. `arac_cikis_kodu` yalnızca adaptör sayısal değer bildirdiğinde yazılır. PowerShell sarmalayıcısının bildirdiği değer Python betiğinin ham kodundan farklı olabilir.

`adaptor_stderr` ve `adaptor_kapandi` kayıtları ACP tur sonucundan ayrı yazılır. Stderr için `asama`, istemcinin stdin’i kapattığı anda alınan dosya konumuna göre `calisma` veya `kapanis` olarak kaydedilir. `adaptor_kapandi`, süreç çıkış kodunu, zaman aşımı bilgisini ve ACP bitiş nedenini taşır. `end_turn` alındıysa ve adaptör zaman aşımı olmadan `0` ile kapandıysa `normal_kapanis` doğrudur.

Yeni JSONL kayıtları yazılırken depo kökü göreli hale getirilir. Harici mutlak yollar, e-posta adresleri, bilinen anahtar biçimleri ve hassas ortam değerleri maskelenir. URL kullanıcı bilgisi, sorgusu ve parçası atılır. Bu işlem rol doğrulamasında kullanılan verileri veya JSONL dışındaki ajan çıktı dosyalarını etkilemez. Paylaşmadan önce komutları, stderr’i ve eklenecek çıktı dosyalarını gözden geçir.

### Tarihsel kayıt ve BOM temizliği planı

1. Takip edilen eski JSONL kayıtlarıyla BOM içeren metinlerin yol, bulgu türü ve SHA-256 envanterini çıkar. Özet rapora kişisel yol veya hassas değer yazma. Kayıtları işleyen araç ve bağlantıları listele.
2. Tarihsel JSONL için özgün kaydı ve özetini koru. Paylaşılabilir bir sürüm gerekiyorsa ayrı dizinde, kaynağını ve kendi SHA-256 özetini taşıyan maskelenmiş bir kopya öner. Kopyanın ayrıştırıldığını ve izin, çıktı özeti ve kapanış ilişkilerini koruduğunu doğrula. Eski commit’lerde yayımlanmış yollar bu kopyayla temizlenmiş sayılmaz.
3. BOM için metinleri tüketen uygulamaları kontrol et. Özellikle CSV’nin Excel veya başka bir tüketicide UTF-8 BOM’a ihtiyaç duyup duymadığını belgeleyerek kapsamı belirle. Onaylanmış dosyalarda yalnızca baştaki üç BOM baytının kaldırılmasını ve Türkçe karakterlerin, satır sonlarının, CSV başlıklarının ve testlerin korunmasını doğrula.
4. Envanteri ve önerilen dosya listesini ekip onayına sun. Özgün kayıtları değiştirme, silme veya Git geçmişini yeniden yazma için ayrı onay gerekir. Bu teslimde tarihsel kayıt ve BOM temizliği plan aşamasında kalır.

[#48](https://github.com/MAKU-VBA-GBT-II/group-c/issues/48) için mevcut hafta 2 kaydında üç ajan da `end_turn` döndürdü. Her üç `AppServerUnavailableError` iletisi kapanış aşamasında kaydedildi ve her adaptör süreci kod 0 ile kapandı. İstemci, yanıt öncesi bağlantı kaybını ve `end_turn` sonrası sıfır dışı çıkışı veya zaman aşımını hata olarak işler. Adaptör uyarısının kendisi açık takip konusudur.

### PowerShell testleri

```powershell
python -B -m unittest discover -s tests -p 'test_cekirdek*.py' -v
python -B -m unittest discover -s tests -v
```

7 Aralık 2026'da 44 otomatik test geçti. Entegrasyon testi Ajan 2 ve Ajan 3'ün gerçek Python betiklerini geçici dizinde çalıştırdı. Kontrollü bültenle Ajan 3 önce kod 2 ve gerekçeli red verdi. Ajan 2 yeniden analiz yaptı ve Ajan 3 kod 0 ile onay verdi. Canlı ACP doğrulamasında yukarıdaki iki ayrı komut ve operatörün araç izinleri gerekir. [Otomatik test kaydı](../tests/test-log.md)
