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

Adaptör 2.13.0, başarılı oturumun sonucundan sonra arka plandaki komut listesini yayımlarken kapanış uyarısı verebilir. Doğrulama için terminaldeki oturum sonucuna ve JSONL kaydına bak.
