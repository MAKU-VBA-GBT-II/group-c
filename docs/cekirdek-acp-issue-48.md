# Issue #48 — ACP adaptörünün kapanış uyarısı

Araştırma 7 Aralık 2026'da Windows PowerShell'de, `cekirdek/issue-48-kapanis-analizi` dalında ve başlangıç commit'i `8359c1f` üzerinde yapıldı. Python 3.14.0, Codex CLI 0.173.0 ve kurulu `@agentclientprotocol/codex-acp` 2.13.0 kullanıldı. Her iki istemci ACP v1 ile aynı npm başlatıcısını çalıştırdı. Adaptörün birlikte gelen Codex sürümü yerine ölçülen CLI'ı kullanması için `CODEX_PATH` 0.173.0 yürütülebilir dosyasını gösterdi. Oturumlar mevcut ChatGPT girişi ve `workspace-write` modu ile açıldı. [Issue #48](https://github.com/MAKU-VBA-GBT-II/group-c/issues/48) · [Adaptör sürümü](https://github.com/agentclientprotocol/codex-acp/releases/tag/v2.13.0)

## Çekirdek'in kapanış sırası

1. İstemci JSON-RPC isteğini stdin'e yazıp flush eder. Stdout'u aynı thread'de satır satır okur, bildirimleri ve istemciye gelen istekleri işler. Eşleşen istek kimliğiyle yanıt dönünce okumadan çıkar. Yanıttan önce EOF hata sayılır. [`cekirdek.py:112–127`](../src/cekirdek.py#L112-L127)
2. `initialize` ve `session/new` sonrasında `session/prompt` çağrısı beklenir. Çekirdek `end_turn` değerini ayrı bir bildirimden değil, prompt yanıtının `result.stopReason` alanından alır. Değeri `oturum_bitti` olarak kaydeder ve üst çağrıya döner. [`cekirdek.py:193–212`](../src/cekirdek.py#L193-L212)
3. `finally` içinde stderr geçici dosyasının mevcut boyutu alınır ve stdin kapatılır. `BrokenPipeError` yakalanır. Normal yolda ACP kapatma isteği veya işletim sistemi sinyali gönderilmez. Adaptör 2.13.0 stdin kapanışını yakalayıp kendi app-server gözetmenini kapatır. [`cekirdek.py:215–235`](../src/cekirdek.py#L215-L235) · [Adaptör giriş noktası](https://github.com/agentclientprotocol/codex-acp/blob/v2.13.0/src/index.ts#L61-L78)
4. Çekirdek alt süreci beş saniyeye kadar bekler. Süre aşılırsa `kill()` çağırır ve yeniden bekler. Ayrı bir `terminate()` adımı bulunmaz. Bu süre yalnızca kapanış beklemesine uygulanır. Prompt yanıtı için Çekirdek'te ayrı bir zaman aşımı yoktur. Adaptörün app-server alt süreci için kendi EOF ve yaklaşık iki saniyelik sonlandırma yolu ayrıdır. Ölçülen bekleme süresi tek başına adaptörün sinyal gönderdiğini göstermez. [`cekirdek.py:236–242`](../src/cekirdek.py#L236-L242) · [Adaptör giriş noktası](https://github.com/agentclientprotocol/codex-acp/blob/v2.13.0/src/index.ts#L73-L76)
5. Süreç beklemesinden sonra stderr dosyası okunur. Kapanış öncesi alınan bayt konumu `calisma` ve `kapanis` bölümlerini belirler. Kayıt zamanı stderr'in üretildiği anı değil, istemcinin dosyayı okuduğu anı gösterir. Çıkış kodu, ACP bitiş nedeni ve zaman aşımı ayrı alanlara yazılır. `end_turn` ardından sıfır dışı çıkış veya zaman aşımı hatadır. [`cekirdek.py:244–259`](../src/cekirdek.py#L244-L259)
6. Çekirdek'te birleştirilecek okuyucu thread yoktur. Stderr doğrudan dosyaya yazılır. Stdout, eşleşen yanıtın ardından EOF'a kadar boşaltılmaz. İçteki `Popen` bağlamı süreç beklemesinden sonra stdout'u, dıştaki dosya bağlamı stderr dosyasını kapatır. Bu tasarımda yoğun prompt sonrası stdout teorik olarak dolabilir. Ölçülen karşılaştırmada bağımsız istemci stdout'u EOF'a kadar boşalttığı halde uyarı oluştu ve Çekirdek'in beş saniyelik zaman aşımı tetiklenmedi. [`cekirdek.py:119–127`](../src/cekirdek.py#L119-L127) · [`cekirdek.py:215–259`](../src/cekirdek.py#L215-L259)

Zincir her rol için aynı `acp_calistir` yolunu kullanır ve çağrı döndüğünde `end_turn`, izin kararı ve onaylanan rol komutunu kontrol eder. [`cekirdek.py:285–302`](../src/cekirdek.py#L285-L302) · [`cekirdek_zincir.py:247–275`](../src/cekirdek_zincir.py#L247-L275)

## Canlı karşılaştırma

Her kısa koşuda aynı istem kullanıldı: `Do not use tools. Reply with only ACP-OK.` Her iki istemci de eşleşen prompt yanıtını aldıktan sonra stdin'i kapattı. Bağımsız istemcinin iki okuyucu thread'i stdout ve stderr'i ayrı ayrı EOF'a kadar boşalttı. Ek koşuda yalnızca prompt yanıtı ile stdin kapanışı arasına üç saniye kondu.

| Koşu | ACP sonucu | İzlenen süreç çıkışı | Uyarı |
| --- | --- | --- | --- |
| Çekirdek | `end_turn`, yanıt `ACP-OK` | 0, zaman aşımı yok | Var |
| Çekirdek, Python satır izi ile tekrar | `end_turn`, yanıt `ACP-OK` | 0, zaman aşımı yok | Var |
| Bağımsız, gecikmesiz ilk koşu | `end_turn` | 0, zaman aşımı yok | Var |
| Bağımsız, üç saniye bekleme | `end_turn` | 0, zaman aşımı yok | Yok |
| Bağımsız, gecikmesiz tekrar | `end_turn` | 0, zaman aşımı yok | Yok |

Çekirdek ilk koşuda `end_turn` olayını 19:55:49.886354 UTC'de yazdı. Kapanış stderr'ini ve kod 0'ı yaklaşık 2,116 saniye sonra kaydetti. Bağımsız ilk koşuda stdin kapatma çağrısı prompt sonucu kaydedildikten yaklaşık 0,5 ms sonra tamamlandı. Uyarı yaklaşık 111 ms sonra stderr'de okundu. Stdout EOF, stderr EOF ve `wait()` dönüşü kapatmadan yaklaşık 2,054 saniye sonra gözlendi. Ardından okuyucular birleştirildi ve akışlar kapandı. Bu zamanlar istemcinin okuma ve bekleme gözlemleridir. Windows'ta beklenen süreç npm `.cmd` başlatıcısıdır. App-server'ın kod 0 bilgisi ayrı olarak adaptörün hata metninden gelir.

Üretim dosyası değiştirilmeden `sys.settrace` ile ölçülen ikinci Çekirdek koşusunda UTC sırası şöyleydi. Ham `session/prompt` sonucu 19:58:45.627954, stdin kapanışı 19:58:45.633226–19:58:45.633451, `wait()` dönüşü ve stderr okumaya geçiş 19:58:47.701163, üç akışın kapalı olduğunun gözlenmesi 19:58:47.702056. Bu koşuda da aynı uyarı kapanış stderr'inde yer aldı.

Yerel kanıtlar `logs/yerel-*.jsonl` altında ve Git tarafından yoksayılıyor. Bağımsız istemci stdout mesajlarının türlerini ve prompt sonucunu, stderr satırlarının tamamını ve UTC zaman damgalarını kaydeder.

- [Çekirdek tek ajan](../logs/yerel-issue48-core-20261207T1955430642656Z.jsonl)
- [Çekirdek tekrarı](../logs/yerel-issue48-core-traced-20261207T1958389668889Z.jsonl) ve [satır izi](../logs/yerel-issue48-core-trace-20261207T1958389668889Z.jsonl)
- [Bağımsız ilk koşu](../logs/yerel-issue48-probe-0-20261207T1956388428679Z.jsonl)
- [Bağımsız üç saniye bekleme](../logs/yerel-issue48-probe-3-20261207T1956475636614Z.jsonl)
- [Bağımsız gecikmesiz tekrar](../logs/yerel-issue48-probe-0-20261207T1957001021427Z.jsonl)

Önceki yayımlanmış `22c4b61` kanıtında üç rolde de uyarı `kapanis` bölümünde yer alır. Üç rol `end_turn`, kod 0 ve zaman aşımı olmadan bitmiş, zincir `onay` vermiş ve `rapor-t0.json` üretilmiştir. [Önceki oturum kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/blob/22c4b61/runs/20261207T191017721083Z-8484ed9e/oturum.jsonl)

## Neden ve Issue kararı

Uyarı, Çekirdek devrede olmadan ve stdout tamamen okunurken tekrarlandı. Uyarılı koşuların stack izi, adaptörün `CodexCommands.publish → loadCommands → runWithProcessCheck` yolunda `AppServerUnavailableError` aldığını gösteriyor. Kurulu paketin `dist/index.js:49505–49543` bölümünde `loadCommands`, app-server'daki beceri listesini bekliyor ve `publish` bu beklemenin hatasını yazıyor. `dist/index.js:60279–60281` ve `48861–48867` bölümünde ACP stdin kapanışı gözetmeni kapatıyor. `48707–48708` kapanıştaki süreç çıkışını söz konusu hataya dönüştürüyor. [Komut yayımlama kaynağı](https://github.com/agentclientprotocol/codex-acp/blob/v2.13.0/src/CodexCommands.ts#L128-L174) · [Stdin kapanış işleyicisi](https://github.com/agentclientprotocol/codex-acp/blob/v2.13.0/src/index.ts#L71-L78)

Doğrulanan mekanizma, adaptörde devam eden komut listesi sorgusunun app-server kapanışıyla çakışmasıdır. İlk bağımsız koşuda prompt öncesinde bir `available_commands_update` zaten alınmıştı. Stack izi, kapanışta başarısız olan sorgunun hangi yeniden yayımlama tetikleyicisinden geldiğini göstermiyor. Gecikmesiz tekrarın da uyarısız tamamlanması, üç saniyelik beklemenin güvenilir bir çözüm olduğunu söylemeye izin vermiyor.

Çekirdek üretim kodu değişmedi. Mevcut 44 otomatik test `python -B -m unittest discover -s tests` ile geçti. Mevcut testler, stdin kapandıktan sonra yazılan stderr'in korunmasını, yanıt öncesi süreç hatasını ve `end_turn` sonrasında sıfır dışı çıkışı kapsıyor. Düzeltme yapılmadığından düzeltme sonrası iki canlı TCMB zinciri yeniden çalıştırılmadı. İzinli normal zincir ve kontrollü geri gönderme komutları kullanım belgesinde yer alıyor. Issue #48'in açık kalması önerilir. Desteklenen kapanışta adaptör uyarısı tekrarlandı ve bu sürümde giderildiğine dair kanıt yok. [Mevcut testler](../tests/test_cekirdek_zincir.py#L296-L350) · [Zincir komutları](cekirdek-acp.md#inşa-haftası-2--üç-ajanlı-zincir)

## Adaptör düzeltmesi

Yerel düzeltme, Codex ACP 2.13.0'da gözetmen kapanmaya başladığında oturumun arka plandaki komut listesi yayımını geçersiz sayar. Çalışma sırasında oluşan sorgu hataları kaydedilmeye devam eder. Yama, devam eden `skills/list` sorgusunun çalışma ve kapanış sırasında hata vermesini karşılaştıran bir regresyon testi içerir. [Adaptör yaması](issue48-codex-acp.patch)

PowerShell'de depo kökünden, ayrı bir adaptör kaynak kopyası oluşturup yamayı uygulayın:

```powershell
$repo = (Get-Location).Path
$adapter = Join-Path $repo '.worktrees/codex-acp-2.13.0-fixed'
git clone --depth 1 --branch v2.13.0 https://github.com/agentclientprotocol/codex-acp.git $adapter
if ($LASTEXITCODE) { throw 'Adaptör kaynak kodu alınamadı.' }
Push-Location $adapter
try {
    git apply (Join-Path $repo 'docs/issue48-codex-acp.patch')
    if ($LASTEXITCODE) { throw 'Adaptör yaması uygulanamadı.' }
    npm.cmd ci
    if ($LASTEXITCODE) { throw 'Adaptör bağımlılıkları kurulamadı.' }
    .\node_modules\.bin\vitest.cmd run src/__tests__/CodexACPAgent/skills-changed.test.ts
    if ($LASTEXITCODE) { throw 'Adaptör regresyon testi başarısız.' }
    npm.cmd run build
    if ($LASTEXITCODE) { throw 'Adaptör derlenemedi.' }
} finally {
    Pop-Location
}
$settings = (Get-Content -Raw config.json | ConvertFrom-Json).profiller.codex
$settings.komut = (Get-Command node.exe).Source
$settings.argumanlar = @((Join-Path $adapter 'dist/index.js'))
$settingsPath = Join-Path $adapter 'cekirdek-config.json'
[IO.File]::WriteAllText($settingsPath, ($settings | ConvertTo-Json -Depth 10))
python -B src/cekirdek.py --ayar $settingsPath --gorev 'Do not use tools. Reply with only ACP-OK.'
```

9 Aralık 2026 doğrulamasında hedefli adaptör testleri 5/5 ve Grup C testleri 44/44 geçti. Önceki bağımsız ACP karşılaştırmasında özgün adaptörün üç koşusunun ikisinde uyarı çıktı, aynı yamanın uygulandığı üç koşuda uyarı görülmedi. Düzeltilmiş kaynak derlemesi hem Codex CLI 0.175.0 hem de adaptörün paket bağımlılığıyla Çekirdek üzerinden `ACP-OK`, `end_turn`, süreç kodu 0 ve boş stderr ile kapandı. Yama yerel adaptör derlemesine uygulanır. 2.13.0 npm paketi bu yamayı içermez.

Canlı doğrulamalarda Windows, Node.js 26.13.1 ve Codex CLI 0.175.0 kullanıldı. Aynı kaynak yeniden derlendiğinde `dist/index.js` için `df52644d2a716dd50ce3c23d45c2ae0ed535aca3313ce9dbf04fb53488c78f0a` SHA-256 özeti tekrar elde edildi. Başarılı TCMB koşusu `20261209T113612068926Z-cb881c2b` iki referans kur eşleşmesiyle onaylandı ve `rapor-t0.json` üretti. Üç adaptörün tamamı `end_turn`, süreç kodu 0 ve zaman aşımı olmadan kapandı. Oturum kaydında adaptör stderr olayı bulunmadı.

Kontrollü red koşusu `20261209T113738544505Z-f49e1cbb` ilk Ajan 3 turunda Ajan 2'ye gerekçeli red gönderdi. Yeniden analiz aynı banka CSV'sini kullandı. İkinci denetim onaylandı ve `rapor-t1.json` üretildi. Beş adaptörün tamamı `end_turn`, süreç kodu 0 ve zaman aşımı olmadan kapandı. Oturum kaydında adaptör stderr olayı bulunmadı. İki zincirin tam kayıtları yerel `runs/` dizininde.

Adaptörün geniş `npm test` paketi aynı Windows ortamında özgün ve yamalı kaynakla çalıştırıldı. Her iki koşuda 98 test başarısız oldu ve 47 test atlandı. Özgün sürümde 2.780, yamalı sürümde 2.781 test geçti. Ek başarılı test kapanış regresyonudur. Tekrarlanan hatalar arasında Unix biçiminde yol bekleyen dosya bağlantısı testleri ve oturum aboneliği testleri yer aldı.

## PowerShell'de özgün sürümle tekrar

Depo kökünde, kurulu sürümler PATH üzerindeyken çalıştır:

```powershell
codex --version
codex-acp.cmd --version
codex login status
$env:CODEX_PATH = (Get-Command codex.exe).Source
New-Item -ItemType Directory -Path 'runs' -Force | Out-Null
$originalSettings = Join-Path (Resolve-Path 'runs').Path 'issue48-original-config.json'
$settings = (Get-Content -Raw config.json | ConvertFrom-Json).profiller.codex
$settings.komut = 'codex-acp'
$settings.argumanlar = @()
[IO.File]::WriteAllText($originalSettings, ($settings | ConvertTo-Json -Depth 10))
$stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffffffZ')
python -B src/cekirdek.py --ayar $originalSettings --kayit "logs/yerel-issue48-core-$stamp.jsonl" --gorev 'Do not use tools. Reply with only ACP-OK.'
foreach ($delay in 0, 3, 0) {
    $stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffffffZ')
    python -B docs/issue48-acp-probe.py --delay $delay --log "logs/yerel-issue48-probe-$delay-$stamp.jsonl"
}
```

Bağımsız istemci beklenmedik bir ACP istemci isteği alırsa koşuyu hata ile durdurur. Canlı zincirlerde rol komutu için izin istediğinde her komut operatör tarafından terminalde değerlendirilir.
