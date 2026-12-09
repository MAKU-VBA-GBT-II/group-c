# Çekirdek ve Arayüz — İnşa Haftası 1

Çekirdek, tek bir Zed ACP ajanını alt süreç olarak başlatır. Standart girdi ve çıktıdan satır başına bir JSON-RPC 2.0 mesajı gönderilir. Varsayılan araç Codex ACP adaptörüdür.

## Kurulum

Python 3.10 veya üstü, Node.js ve npm gerekir. Çekirdek Python standart kütüphanesini kullanır.

```powershell
python --version
node --version
npm.cmd install -g @agentclientprotocol/codex-acp@2.13.0
codex-acp --version
```

Windows'ta `codex-acp` komutu bulunamazsa npm'in global kurulum dizinini PATH'e ekle ve yeni terminal aç. PowerShell betik kısıtlamasında sürümü `codex-acp.cmd --version` ile kontrol edebilirsin.

Yerel Codex oturumunu `codex login status` ile kontrol et. Giriş gerekiyorsa Codex CLI'da `codex login` ile tarayıcıdan ChatGPT hesabına giriş yap. Demo bağlantısını başlatan program `codex-acp` adaptörüdür. Ayar dosyasına API anahtarı ya da şifre ekleme.

## Terminal demosu

Depo kökünde şu komutu çalıştır:

```powershell
python src/cekirdek.py
```

İstemci sırasıyla `initialize`, `session/new` ve `session/prompt` mesajlarını gönderir. Varsayılan görev, `data/ornek-ajan1.json` dosyasını terminal komutuyla okuyup veri türünü, döviz kodlarını ve piyasa olaylarının sayısını özetlemektir. Beklenen özet örnek veri, USD ve EUR, bir piyasa olayıdır.

İzin istendiğinde ekrandaki araç başlığını ve komutu incele. `e` bir kez izin verir, `h` veya Enter reddeder. Adaptör uygun tek seferlik seçeneği sunmazsa istek iptal edilir. Hangi işlemlerde izin sorulacağını adaptörün oturum modu belirler. Codex için varsayılan mod `workspace-write` olarak ayarlanmıştır.

Windows'ta Codex izin ekranını göstermek için `python src/cekirdek.py --izin-demosu` çalıştır. Bu görev, aynı dosyayı okuyan PowerShell komutu için açıkça tek seferlik izin ister. Onay ve red yollarını görmek için iki ayrı çalıştırma yap.

Yanıt terminale parça parça gelir. `logs/yerel-*.jsonl` dosyasında UTC zaman damgaları, protokol adımları, araç başlıkları, izin kararları ve bitiş nedeni bulunur. Her satır bir JSON nesnesidir. Varsayılan yerel kayıtlar Git tarafından yoksayılır. Paylaşılacak bir çalıştırma için yeni bir yol seçilebilir. Kaydı paylaşmadan önce araç başlıklarının özel bilgi içermediğini kontrol et.

```powershell
python src/cekirdek.py --kayit logs/benim-demom.jsonl
```

## Araç değiştirme

`config.json` içinde `komut` çalıştırılabilir ACP programını, `argumanlar` programın argümanlarını ve isteğe bağlı `ortam` adaptör ayarlarını belirler. Örneğin Mistral Vibe için `komut` değerini `vibe-acp`, `argumanlar` değerini `[]` ve `ortam` değerini `{}` yap. Alternatif dosya kullanmak için `--ayar dosya.json`, farklı görev vermek için `--gorev "Görev metni"` kullan. Bu haftanın demosu Codex ACP kullanır.

## Testler

```powershell
python -m unittest discover -s tests
```

Çekirdek testleri ayar okuma, ACP mesaj akışı, canlı metin çıktısı ve tek seferlik izin kararlarını çevrimdışı kontrol eder. Canlı doğrulama için terminal demosunu ayrıca çalıştır.

## Gerçek oturum kayıtları

Windows'ta Codex ACP 2.13.0 ve yerel ChatGPT oturumu ile iki doğrulama yapıldı.

- [İzin verilen oturum](../logs/acp-hafta1-onay.jsonl) komutu tamamladı. Ajan terminalde örnek veri, USD ve EUR, bir piyasa olayı sonucunu verdi. ACP bitiş nedeni `end_turn`.
- [İzin reddedilen oturum](../logs/acp-hafta1-red.jsonl) dosya okuma çağrısını durdurdu. ACP bitiş nedeni `cancelled`.

Adaptör 2.13.0, başarılı oturumun sonucundan sonra arka plandaki komut listesini yayımlarken kapanış uyarısı verebilir. Düzeltilmiş yerel adaptörü derlemek ve Çekirdek'ten seçmek için [Issue #48 adaptör düzeltmesi](cekirdek-acp-issue-48.md#adaptör-düzeltmesi) adımlarını izleyin. Doğrulama için terminaldeki oturum sonucuna ve JSONL kaydına bakın.

## İnşa Haftası 2 — üç ajanlı zincir

Depo kökünde Python'u ve ACP adaptörünü denetle. Ajan 1 için aynı Python ortamında Playwright ve tzdata, Windows'ta Edge gerekir.

```powershell
Get-Command python, codex-acp.cmd
codex login status
python -m pip install playwright tzdata
python src/cekirdek.py --zincir
```

İş metnini terminalde gir. Tek komutla iş ve alternatif ACP ayar dosyası da seçilebilir.

```powershell
python src/cekirdek.py --zincir --ayar config.json --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

Her rol yeni bir ACP oturumunda çalışır. Terminal ACP aracını, rolü, geri gönderme turunu ve canlı ajan yanıtını gösterir. İzin isteğinde komutu kontrol et. **e** bir kez onaylar, **h** veya Enter reddeder. Adaptörün rol betiği için ACP izin isteği göndermesi ve istekte komutu tanımlaması gerekir. Bu izin kaydı yoksa zincir adımı kabul etmez. Adaptörün kendi izin isteme davranışı oturum moduna bağlıdır. Bir araç izni reddedildiğinde zincir durur.

Bu zincir Ajan 1'in [TCMB desteğini içeren sürümünü](https://github.com/MAKU-VBA-GBT-II/group-c/pull/45) gerektirir. Çekirdek Ajan 1'i `--kaynak tcmb --tarayici msedge` ile başlatır ve her çağrıya o oturumun ve turun çıktı yolunu verir. Ajan 1'e geri gönderildiğinde komuta red zarfının yolu da eklenir.

Çekirdek, Ajan 1'in aynı koşuda ürettiği canlı kur kayıtlarından `sentetik-demo-banka-t<N>.csv` dosyasını oluşturur. Her bülten kaydı bir sentetik işlem üretir. Tarih, döviz kodu ve işlem saati bülten kaydından gelir. Sentetik TRY tutarı, 100 birim dövizin bültendeki alış kuru üzerinden hesaplanır. Dosya oturum dizinindedir. Orijinal banka CSV'si bu akışta kullanılmaz.

Ajan 2, `analiz --canli-zorunlu` ile çalışır. Çekirdek, analizdeki her referans kur için Ajan 1 kaydının içeriğini, İstanbul takvimindeki işlem gününü, döviz kodunu ve yayım zamanını doğrular. En az bir eşleşme gerekir. Ajan 2 ile Ajan 3'e aynı CSV yolu verilir. Çekirdek, her çağrıdan önce ve sonra CSV'nin ve önceki ajandan gelen JSON girdisinin SHA-256 özetini karşılaştırır. Ajan 3 onayında nihai rapor gösterilir.

Kabul edilen red zarfı, hedef ajanına gerekçesi ve sorunlu alanlarıyla iletilir. Sıra hedef ajandan yeniden başlar. Ajan 1 yeniden bülten toplarsa Çekirdek o turun bülteninden yeni CSV üretir. Ajan 2 yeniden analiz yaparsa o bültene ait aynı CSV ile çalışır. Üçüncü red, iki geri gönderme kullanıldığı için zinciri kontrollü durdurur.

### Ajan 3 ile kontrollü red provası

```powershell
python src/cekirdek.py --zincir --denetim-red-demosu --gorev "Canlı TCMB kurlarıyla Ajan 3 red ve yeniden analiz provasını çalıştır"
```

Gürol ile birlikte Ajan 3'e verilen ilk komutta `kontrollu-denetim-girdisi-t<N>.json` yolunu ve sentetik CSV yolunu inceleyin. Bu kopya, aynı koşudaki Ajan 2 çıktısından türetilir. Çekirdek, referans kuru bulunan bir işlemin yalnızca `analiz_sonucu` alanını `yetersiz_veri` yapar ve değişikliği dosya özetleriyle kaydeder. Beklenen gerçek Ajan 3 yanıtı `ajan2` hedefli, `analiz_sonucu` alanını gösteren gerekçeli reddir. Sonraki Ajan 2 çalıştırması canlı piyasa girdisini ve aynı CSV'yi kullanır. Ajan 3 bu kez yeni, doğrudan analiz çıktısını denetler.

Çıkış kodları onayda 0, dosya/protokol/izin hatasında 1, geri gönderme sınırında 2 ve kullanıcı kesmesinde 130'dur. Ajan 2 ve Ajan 3'ün varsayılan kaynak yaş sınırı yedi gündür. TCMB bülteni bu sınırı aşarsa Ajan 2 red döndürebilir. Tekrar toplama aynı bülteni bulabilir. Operatörün uydurma yayın tarihi, örnek veri veya değiştirilmiş eşikle koşuyu onaylatması teslim kanıtı sayılmaz.

Her çalıştırmanın olay kaydı `runs/<oturum-id>/oturum.jsonl` dosyasındadır. Rol çıktıları `ajan1-t0.json`, `ajan2-t0.json`, `ajan3-t0.json` ve `rapor-t0.json` biçiminde aynı dizine yazılır. Sayı geri gönderme turudur. Olay kaydı zaman, rol, ACP aracı, adaptörün bildirdiği çağrı ayrıntıları ve izin kararı ile dosya yolları ve SHA-256 özetleri içerir. Piyasa kaynağının URL'leri çıktıdan ayrıca kaydedilir. Bir rol betiğinin kendi tarayıcı alt çağrıları ACP adaptörünün bildirdiği ayrıntılarla sınırlıdır. Oturumlar varsayılan olarak Git dışında tutulur.

Araç olaylarında `tur` geri gönderme numarasıdır, `arac_turu` ise adaptörün bildirdiği türdür. Çağrı, izin ve sonuç aynı `arac_id` ile kaydedilir. Ara dosya ve red kaydı, çıktı yolu tek bir izinli rol komutuyla eşleştiğinde aynı kimliği taşır. `arac_cikis_kodu` yalnızca adaptör sayısal değer bildirdiğinde yazılır. PowerShell sarmalayıcısının bildirdiği değer Python betiğinin ham kodundan farklı olabilir.

`adaptor_stderr` ve `adaptor_kapandi` kayıtları ACP tur sonucundan ayrı yazılır. Stderr için `asama`, istemcinin stdin’i kapattığı anda alınan dosya konumuna göre `calisma` veya `kapanis` olarak kaydedilir. `adaptor_kapandi`, süreç çıkış kodunu, zaman aşımı bilgisini ve ACP bitiş nedenini taşır. `end_turn` alındıysa ve adaptör zaman aşımı olmadan `0` ile kapandıysa `normal_kapanis` doğrudur. Paylaşmadan önce yeni oturum kayıtlarındaki komutları ve stderr’i gözden geçir.

[#48](https://github.com/MAKU-VBA-GBT-II/group-c/issues/48) için mevcut hafta 2 kaydında üç ajan da `end_turn` döndürdü. Her üç `AppServerUnavailableError` iletisi kapanış aşamasında kaydedildi ve her adaptör süreci kod 0 ile kapandı. İstemci, yanıt öncesi bağlantı kaybını ve `end_turn` sonrası sıfır dışı çıkışı veya zaman aşımını hata olarak işler. Adaptör uyarısının kendisi açık takip konusudur.

### PowerShell testleri

```powershell
python -B -m unittest discover -s tests -p 'test_cekirdek*.py' -v
python -B -m unittest discover -s tests -v
```

7 Aralık 2026'da 44 otomatik test geçti. Entegrasyon testi Ajan 2 ve Ajan 3'ün gerçek Python betiklerini geçici dizinde çalıştırdı. Kontrollü bültenle Ajan 3 önce kod 2 ve gerekçeli red verdi. Ajan 2 yeniden analiz yaptı ve Ajan 3 kod 0 ile onay verdi. Canlı ACP doğrulamasında yukarıdaki iki ayrı komut ve operatörün araç izinleri gerekir. [Otomatik test kaydı](../tests/test-log.md)
