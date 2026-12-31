# Aynı zincir görevinin iki ACP aracıyla doğrulanması

Gerçek Codex ve Mistral Vibe koşuları 14 Aralık 2026’da aynı TCMB bülteniyle onaylandı. Vibe’ın ilk denemesi Ajan 1’de durdu. `ask` politikasıyla yeniden denenen koşu üç rolü tamamladı.

## Önkoşullar

Depo kökünde `python baslat.py --sadece-kur` çalıştır. Node.js ve `npx` terminalin PATH’inde olmalı. Windows PowerShell’de `node --version` ve `npx.cmd --version`, macOS/Linux’ta `node --version` ve `npx --version` ile kontrol et.

- **Codex** için yerel oturumu `codex login status` ile kontrol et. Gerekirse kullanıcı olarak `codex login` çalıştır.
- **Mistral Vibe** için `vibe-acp` terminalin PATH’inde ve Vibe hesabı doğrulanmış olmalı. Bu prova Free planla yapılır. API ve Vibe pay-as-you-go kapalı kalır. [Vibe kurulum kılavuzu](https://docs.mistral.ai/vibe/code/cli/install-setup)

## Koşular

Aynı commit ve TCMB bülteniyle, aynı görev metnini kullan. Her rol betiğinin komutunu incele ve uygun olduğunda `e` ile bir defalık izin ver.

```console
python baslat.py --arac codex --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

### Mistral Vibe izin ayarları

Vibe 3.2.3 koşusunda `ask` politikası ve boş kabuk izin listeleri kullanıldı. Aşağıdaki örnekler ayarları geçici bir alt kabukta uygular. Her ACP isteğinde komutu incele ve uygun olduğunda yalnızca bir kez izin ver. Free planı kullan ve API ile Vibe pay-as-you-go seçeneklerini kapalı tut. [Vibe izin politikaları](https://docs.mistral.ai/vibe/code/safety-approvals-permissions)

Windows PowerShell 5.1:

```powershell
powershell.exe -NoProfile -Command {
    $env:VIBE_DEFAULT_APPROVAL_POLICY = 'ask'
    $env:VIBE_TOOLS = '{"bash":{"permission":"ask","allowlist":[],"allowlist_extra":[]},"windows_shell":{"permission":"ask","allowlist":[],"allowlist_extra":[]}}'
    python baslat.py --arac vibe --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
    exit $LASTEXITCODE
}
```

macOS ve Linux:

```sh
(
  export VIBE_DEFAULT_APPROVAL_POLICY=ask
  export VIBE_TOOLS='{"bash":{"permission":"ask","allowlist":[],"allowlist_extra":[]},"windows_shell":{"permission":"ask","allowlist":[],"allowlist_extra":[]}}'
  python3 baslat.py --arac vibe --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
)
```

Her çağrının terminalde gösterdiği `runs/<oturum>/oturum.jsonl` ve nihai rapor yolunu kaydet. Adaptör izin isteği veya rol komutunu bildirmezse zincir durur. Böyle bir koşuda durma nedenini kaydet. İki koşu arasında yeni bülten yayımlanırsa girdi farkını belgeye işle.

| Ölçüt | Codex | Mistral Vibe |
| --- | --- | --- |
| Adaptör sürümü ve işletim sistemi | Windows, `@agentclientprotocol/codex-acp` 2.13.0 | Windows, `@mistralai/mistral-vibe` 3.2.3 |
| TCMB kaynağı ve Ajan 1 SHA-256 | [14 Aralık 2026 bülteni](https://www.tcmb.gov.tr/kurlar/202612/14122026.xml), `03b429dedfa2df17a6803633d409ee748227551a36388172a8f41374709ccdf5` | Aynı bülten ve aynı SHA-256 |
| Rol bazında izin ve ACP bitişi | Ajan 1, 2 ve 3 için operatör birer kez izin verdi. Üçü de `end_turn` döndü. | Üç ayrı rol komutu ve sekiz yardımcı komut için tek seferlik ACP onayı. Üç rol de `end_turn` döndü. |
| Çıkış kodu, zaman aşımı ve kapanış stderr’i | Zincir, üç rol betiği ve üç adaptör süreci kod 0. Zaman aşımı yok. Üç adaptörde kapanış aşamasında `AppServerUnavailableError` kaydedildi. | Zincir ve üç adaptör süreci kod 0. Zaman aşımı yok. Üç adaptör Sentry’nin kapanışta iki bekleyen olayı göndermeye çalıştığını bildirdi. |
| Geri gönderme ve son durum | 0 geri gönderme, tur 0’da `onay` | 0 geri gönderme, tur 0’da `onay` |
| Kur eşleşmesi ve kanıt | 2 eşleşme, [nihai rapor](../evidence/duyuru-14/codex/rapor-t0.json), [oturum kaydı](../evidence/duyuru-14/codex/oturum.jsonl) | 2 eşleşme, [nihai rapor](../evidence/duyuru-14/vibe/rapor-t0.json), [oturum kaydı](../evidence/duyuru-14/vibe/oturum.jsonl) |

## Codex koşu kanıtı

- Başlangıç `2026-12-14 19:56:31.836 +03:00`, bitiş `2026-12-14 20:04:18.886 +03:00`. Toplam **467,047 saniye**. Ölçüme başlatıcının kurulum doğrulaması ve operatör izin beklemeleri dahil.
- Ajan 1, saat 15.30 TCMB bülteninden USD için **51,1383 TL**, EUR için **55,0530 TL** alış kuru üretti. [Ajan 1 JSON](../evidence/duyuru-14/codex/ajan1-t0.json)
- Ajan 2, aynı oturumdaki piyasa JSON’u ve iki satırlık sentetik banka CSV’sini kullandı. İki işlemi referans kurla eşleştirdi ve ikisini de `piyasa_ile_uyumlu` olarak sınıflandırdı. [Sentetik banka CSV](../evidence/duyuru-14/codex/sentetik-demo-banka-t0.csv) · [Ajan 2 analizi](../evidence/duyuru-14/codex/ajan2-t0.json)
- Ajan 3, aynı banka CSV’siyle iki işlemi denetledi. Sorunlu alan içermeyen bir onay zarfı ve iki uyumlu işlem içeren rapor üretti. [Ajan 3 onay zarfı](../evidence/duyuru-14/codex/ajan3-t0.json) · [Nihai rapor](../evidence/duyuru-14/codex/rapor-t0.json)

| Rol | Tek seferlik izin (TSİ) | ACP araç kimliği | Betik çıkış kodu |
| --- | --- | --- | --- |
| Ajan 1 | 19:59:24.234 | `exec-8850e11a-f4d9-4397-8d83-8de3cf963dea` | 0 |
| Ajan 2 | 20:02:17.460 | `exec-6238161b-c47e-4966-9d3b-12dc6f90e3ee` | 0 |
| Ajan 3 | 20:04:02.388 | `exec-b892d123-8abe-4314-bc1e-be35f394e185` | 0 |

Üç izin kararı ilgili araç çağrısı ve çıktı dosyasıyla eşleşti. Ajan JSON’ları, sentetik banka CSV’si ve nihai raporun SHA-256 özetleri oturum kaydıyla karşılaştırıldı. Oturumun 905 satırının tamamı BOM’suz UTF-8 JSONL olarak ayrıştırıldı. Makineye özel yol, e-posta, bilinen anahtar biçimi ve hassas ortam değeri taramalarında eşleşme görülmedi. Oturum kaydının SHA-256 özeti `310dedd1d680da0621e4a0eb6e1978f0446166415ac215fd218d542819360c8a`. İki başarılı koşunun altışar dosyası `evidence/duyuru-14/` altında özgün baytlarıyla teslim edilir. Dosyaların içindeki `runs/` yolları, çalıştırma anındaki konumları gösterir.

Kayıtları paylaşmadan önce JSONL ve ilgili çıktı dosyalarını gözden geçir. Yerel test adaptörünün çıktıları yalnız CI doğrulamasına aittir.

## Mistral Vibe ilk denemesi

14 Aralık 2026, 20:38:00.383–20:38:42.481 TSİ. Toplam 42,094 saniye. Ajan 1, komutu sohbet metninde gösterip onay istedi ve `end_turn` döndü. Adaptör `session/request_permission` göndermedi. Çekirdek tur 0’da durdu ve çıkış kodu 1 verdi. Rol betiği çalışmadı, ajan çıktısı veya geri gönderme oluşmadı, Ajan 2 ve Ajan 3 başlamadı. Adaptör kod 0 ile zaman aşımı olmadan kapandı. Oturumda bir kapanış stderr kaydı var. İlk denemenin 17 satırlık kaydı yerel `runs/20261214T173805877151Z-96e8bc28/oturum.jsonl` dosyasında saklanıyor.

## Mistral Vibe onaylanan koşu

14 Aralık 2026, **20:44:27.211–21:06:40.466 TSİ**. Toplam **1.333,252 saniye**, operatör izin beklemeleri dahil. Terminal ortamında `ask` kullanıldı ve kabuk komutları için otomatik izin listeleri boş bırakıldı. [Vibe izin politikaları](https://docs.mistral.ai/vibe/code/safety-approvals-permissions)

| Rol | Rol komutu izni (TSİ) | ACP araç kimliği | Çıktı |
| --- | --- | --- | --- |
| Ajan 1 | 20:50:36.343 | `effect-06683dd5-01a6-5e5c-b55c-34b261603e14` | [Canlı USD ve EUR alış kurları](../evidence/duyuru-14/vibe/ajan1-t0.json) |
| Ajan 2 | 20:59:34.227 | `effect-8b48102d-a110-5b3b-81f7-303fa9aa46a2` | [İki referans kur eşleşmesi](../evidence/duyuru-14/vibe/ajan2-t0.json) |
| Ajan 3 | 21:06:30.258 | `effect-7ce561bb-24ab-5949-9433-43c287fba261` | [Onay zarfı](../evidence/duyuru-14/vibe/ajan3-t0.json) · [İki uyumlu işlem içeren rapor](../evidence/duyuru-14/vibe/rapor-t0.json) |

Rol betikleri terminalde kod 0 bildirdi. Vibe’ın yapılandırılmış araç olaylarında rol betiği çıkış kodu alanı bulunmadı. Üç adaptör sürecinin kod 0 ile kapandığı, 11 gerçek izin isteğinin her birinin tek seferlik onayla eşleştiği ve rol çıktılarının SHA-256 özetleri JSONL üzerinden doğrulandı. Codex ile Ajan 1 JSON’u bayt düzeyinde aynı. Analiz ve raporda [oturuma özgü sentetik CSV](../evidence/duyuru-14/vibe/sentetik-demo-banka-t0.csv) yolu farklı. İki koşuda kur değerleri ve iki işlemin denetim sonucu aynı.

Oturumun **105 satırı** BOM’suz UTF-8 JSONL olarak ayrıştırıldı. Makineye özel yol, e-posta, bilinen anahtar biçimi ve hassas ortam değeri taramalarında eşleşme görülmedi. Oturum SHA-256 özeti `121b6540e129ad3f963d10505bf6f50d6e52dde09bc42a1ebdd830cea9de1be1`.

## 22 Aralık · Yönetim merkezi

Aynı web göreviyle TCMB USD ve EUR alış kurları, 500 SAML-D işlemi ve aynı müşteri için 5 ek işlem seçildi. Eşikler 500.000 TL, 3× ve %2 idi. Süreler ilk ve son JSONL zaman damgalarının farkıdır. İzin beklemeleri dahildir.

| Araç | Süre | Gözlenen gerçek davranış | Sonuç |
|---|---:|---|---|
| [Codex](../runs/20261222T200813406161Z-72d5b1ab/oturum.jsonl) | 255,53 sn | Üç ajan, üç araç çağrısı, üç tek seferlik izin ve dokuz farklı beceri okuma izi | 505 işlem onaylandı |
| [Codex kontrollü geri gönderme](../runs/20261222T123430931529Z-c309636d/oturum.jsonl) | 211,85 sn | Beş araç çağrısı ve beş izin. Ajan 3 hatalı etiketi reddetti. Ajan 2 tekrar çalıştı. | Tur 1 onaylandı |
| [Claude Code](../runs/20261222T123352436786Z-7e3a7ab5/oturum.jsonl) | 3,76 sn | Oturum açıldı. İlk görevde kimlik doğrulaması istendi. Araç çağrısı olmadı. | Tamamlanmadı |
| [Mistral Vibe](../runs/20261222T123411726662Z-26e8fdf2/oturum.jsonl) | 8,40 sn | Oturum oluşturma sırasında sağlayıcının hesap anahtarı bulunamadı. Araç çağrısı olmadı. | Tamamlanmadı |

Önceki iki normal denemede Ajan 2 yanıt süresi doldu. Kullanıcı izin beklemesi, adaptörün yanıt süresinden ayrıldı. Düzeltme sonrasında normal Codex koşusu tamamlandı. Bu sürümde yalnızca bir gerçek sağlayıcı uçtan uca doğrulandı. 14 Aralık tarihli Vibe ve Codex kayıtları eski sürüme aittir.

## #95 — Döviz eşikleriyle tam CSV denetimi

Vibe koşusunu 29 Aralık 2026’da `main` dalının `9a75929` sürümünde çalıştırdık. 28 Aralık Codex kaydıyla karşılaştırdık. İki koşuda da USD eşiği 20.981,53, EUR eşiği 22.103,20, medyan çarpanı 3, kur değişimi eşiği %2 ve azami yaş 7 gündü.

| Araç ve oturum kaydı | Süre | Tek seferlik izin | Sonuç ve rapor |
|---|---:|---:|---|
| [Codex · 28 Aralık](../runs/20261228T123205815993Z-5db9e358/oturum.jsonl) | 146,98 sn | 3 | [Tur 0’da onay](../runs/20261228T123205815993Z-5db9e358/rapor-t0.json) |
| [Mistral Vibe · 29 Aralık](../runs/20261229T093911789279Z-3c97d257/oturum.jsonl) | 278,12 sn | 12 | [Tur 0’da onay](../runs/20261229T093911789279Z-3c97d257/rapor-t0.json) |

Süreler zincirin başlangıcından bitişine kadar geçen zamanı ve izin beklemelerini içerir. Vibe üç rol komutuna ek olarak dosya ve hesap kontrolleri için dokuz yardımcı komuta izin istedi.

Beş TCMB bülteninden alınan 10 kuru içeren JSON ve 500 işlemli sentetik banka CSV’si iki koşuda da bayt düzeyinde aynıydı. Dosya yollarındaki oturum kimliklerini eşitlediğimizde üç ajan çıktısı ve nihai rapor birebir eşleşti. İki araç da 485 işlemi piyasa ile uyumlu, 15 işlemi açıklanamayan işlem olarak etiketledi. Tam CSV denetiminde atlanan hesaplama yoktu.

### 30 Aralık 2026 · Mistral Vibe ACP koşusu

Aynı USD/EUR görev zinciri `test/95-vibe` dalındaki `493604d` kod tabanında Vibe ACP ile çalıştırıldı. Ajan 1 Edge üzerinden canlı TCMB’den beş bülten ve on kur aldı. Ajan 2, 500 sentetik SAML-D işlemini analiz etti ve 500 referans kur eşleşmesi bildirdi. Ajan 3 tam CSV’yi denetleyip tur 0’da onay zarfı ve nihai rapor üretti. Üç rol komutunun çıkış kodu da 0’dı.

Koşu 19:28:22–19:34:21 UTC arasında sürdü (358,76 saniye, izin beklemeleri dahil). JSONL kaydında 14 tek seferlik izin kararı `izin` olarak kaydedildi. Nihai raporda 485 işlem `piyasa_ile_uyumlu`, 15 işlem `aciklanamayan_islem` etiketli; `hesaplama_sinirlari` boş. Açıklanamayan 15 işlem insan incelemesi gerektirir.

| Kanıt | Dosya |
|---|---|
| Oturum kaydı (makineye özgü yolları maskelenmiş) | [oturum.jsonl](../runs/20261230T192822444082Z-62fd7a35/oturum.jsonl) |
| Ajan 1 canlı piyasa JSON’u | [ajan1-t0.json](../runs/20261230T192822444082Z-62fd7a35/ajan1-t0.json) |
| Ajan 2 analizi | [ajan2-t0.json](../runs/20261230T192822444082Z-62fd7a35/ajan2-t0.json) |
| Ajan 3 onay zarfı | [ajan3-t0.json](../runs/20261230T192822444082Z-62fd7a35/ajan3-t0.json) |
| 500 satırlı sentetik banka girdisi | [sentetik-demo-banka-t0.csv](../runs/20261230T192822444082Z-62fd7a35/sentetik-demo-banka-t0.csv) |
| Nihai denetim raporu | [rapor-t0.json](../runs/20261230T192822444082Z-62fd7a35/rapor-t0.json) |
| Dosya SHA-256 envanteri | [sha256.json](../runs/20261230T192822444082Z-62fd7a35/sha256.json) |

Kanıt: `skills/ajan1-alma/SKILL.md`, `skills/ajan1-isleme/SKILL.md`, `skills/ajan1-teslim/SKILL.md`, `skills/ajan2-alma/SKILL.md`, `skills/ajan2-isleme/SKILL.md`, `skills/ajan2-teslim/SKILL.md`, `skills/ajan3-alma/SKILL.md`, `skills/ajan3-isleme/SKILL.md` ve `skills/ajan3-teslim/SKILL.md` becerilerini kullanarak Vibe ACP ile çalıştırıp doğruladım.
