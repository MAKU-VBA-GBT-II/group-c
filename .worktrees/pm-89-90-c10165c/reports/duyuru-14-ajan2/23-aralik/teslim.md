# Grup C · 23 Aralık 2026 · Ajan 2 ve PM kontrolü

**Yerel aday** · Canlı koşu 4f1cb9c ile yapıldı. Sonraki c699325 doğrulama araçlarını, 9c6e2f9 kanıtları ve 8b01057 Node.js indirme tekrarını içeriyor. 8b01057 ile ayrı Windows yerel klonunda kurulum, 116 test, Chromium ve canlı kayıt doğrulaması başarılı. Bu son aşamada yeni bir canlı oturum açılmadı. Bu kayıt yayımlanmış final sürümünün teslim onayı değildir.

## Canlı prova

Windows üzerinde Web GUI, Chromium ve gerçek Codex ACP ile 23 Aralık’ta çalıştırıldı. Kullanıcının önceden verdiği sınırlı izinle Playwright üç rolün komutlarını kontrol edip her komut için bir kez onay verdi. Dokuz beceri okundu. İlk tur onaylandı. Dört kişilik rol provası ayrıca yapılacak.

- [Oturum](../../../runs/20261223T105327944926Z-0f3d4cf6/oturum.jsonl) · [Piyasa](../../../runs/20261223T105327944926Z-0f3d4cf6/ajan1-t0.json) · [Banka CSV](../../../runs/20261223T105327944926Z-0f3d4cf6/sentetik-demo-banka-t0.csv)
- [Analiz](../../../runs/20261223T105327944926Z-0f3d4cf6/ajan2-t0.json) · [Ajan 3 yanıtı](../../../runs/20261223T105327944926Z-0f3d4cf6/ajan3-t0.json) · [Nihai rapor](../../../runs/20261223T105327944926Z-0f3d4cf6/rapor-t0.json)
- Ajan 2 bağımsız alma kontrolü [onay](onay.json) döndürdü. Ayrı bozuk girdi testi [red](red.json) ve kod 2 verdi. Eksik alan `$.kurlar[0].alis_kuru_try.uretim_zamani`.
- [Masaüstü](../../../docs/ajan2/23-aralik-1440.png) · [Mobil](../../../docs/ajan2/23-aralik-390.png)

[22 Aralık TCMB bülteni](https://www.tcmb.gov.tr/kurlar/202612/22122026.xml) saat 15.30 TSİ için USD 51,3744 ve EUR 54,9634 alış değerlerini sağladı. Önceki bülten bulunmadığından canlı koşuda kur değişimi hesaplanmadı. %2 sınırı iki yönlü birim testinde ayrıca denendi.

500 SAML-D satırına 180.000, 200.000, 220.000, 550.000 ve 850.000 TL tutarlı beş USD işlemi eklendi. Eşikler 500.000 TL, 3× ve %2. 437 uyumlu, 68 inceleme, 0 yetersiz veri. İnceleme ek kontrol gerektirir ve suç tespiti anlamına gelmez. Ajan 3, 505 işlemin tümünü yeniden hesapladı. Hesaplama sınırlamaları listesi boş. İndirilen JSONL dosyası bayt düzeyinde, rapor ise JSON içeriği olarak oturumla eşleşti.

## Yeniden doğrulama

Depo kökünde kurulumdan sonra izole ortamın Python yorumlayıcısını kullanın.

```text
python -m unittest discover -s tests
python tests/canli_panel_kontrol.py
python -m tests.teslim_kontrol runs/20261223T105327944926Z-0f3d4cf6
```

Son komut normal ilk tur için dosya özetlerini, ACP izinlerini, kimlikleri, kararları, gerekçeleri, tutarları ve tam denetimi sınar. Yeni koşu üretmez. Beş eşik ve veri senaryosunu tekrarlamak için güncel iki kurlu girdiyle `python -m tests.pm_panel <ajan1.json>` çalıştırın. Playwright için PLAYWRIGHT_BROWSERS_PATH değerini .venv/playwright-browsers dizininin mutlak yoluna ayarlayın.

## PM takibi

| Kayıt | Sorumlu | Kalan doğrulama |
|---|---|---|
| #71–74, #77, #79 | Rüveyda ve Melih | #71 kapalı. Yerel panel çalıştı. Melih diğer araç, izin reddi ve durdurma sonuçlarını sürümle birlikte bildirecek. #77 açık. |
| #80 | Hiranur | Kaynak, eksik kur ve tur yenileme teyidi |
| #81 | Rüveyda | Yerel kontrol tamamlandı. #83, #77 dalına birleşti. Üye teyitleri ve ortak main sürümü bekleniyor. |
| #82 | Gürol | Karar karşılaştırması ve kontrollü geri gönderme için bağımsız teyit |
| #75 | Rüveyda, Hiranur, Gürol | Main birleşiminden sonra yeni temiz klon, kurulum, test ve gerçek Web ACP kaydı gerekiyor. Yerel canlı oturum mevcut çalışma dizininde alındı. |
| #76, #65 | Dört üye ve PM | Ortak saat, kura, katılım teyidi, son CI, release ve teslim bağlantıları |

### #76 prova kartı

İlk 5 dakikada depo kökünde `python reports/duyuru-14-ajan2/23-aralik/kura.py` çalıştırın. Araç, kimsenin kendi rolünü çekmediği dokuz dağılımdan birini seçer ve her rol için bir soru gösterir. Panelde +5 örnek işlemle bir normal koşu başlatın. Her üye çektiği rolü açıklayıp bir soru yanıtlasın. Son 5 dakikada aşağıdaki kaydı doldurun.

| Katılımcı | Çekilen rol | Soru ve yanıt | Katılım teyidi |
|---|---|---|---|
| Rüveyda | | | |
| Hiranur | | | |
| Melih | | | |
| Gürol | | | |

#65’e eklenecek not için tarih, TSİ saat aralığı, test edilen commit ve oturum yolunu dört teyitle birlikte kaydedin. Ekip teyidi gelmeden kutuyu işaretlemeyin.

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak Git ve PowerShell ile ürettim.
Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python, Playwright ve Codex ACP ile ürettim.
