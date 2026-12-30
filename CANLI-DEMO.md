# Canlı banka denetimi

Depo kökünde Playwright, Chromium ve tzdata bulunan Python ile `python canli.py` çalıştırın. Projenin kendi ortamı için önce `python baslat.py --sadece-kur`, sonra Windows'ta `.venv\Scripts\python.exe canli.py`, macOS/Linux'ta `.venv/bin/python canli.py` kullanın. Sunucu varsayılan olarak [yerel bilgisayarda](http://127.0.0.1:8791/) açılır. `--port` ve `--tarayici-acma` desteklenir.

Windows’ta `Canli-Demo.cmd` açık sunucuya bağlanır veya sunucuyu başlatır.

1. ACP profillerinden her rol için yerel hesabı açık bir araç seçin. Codex, Mistral Vibe ve Claude Code mevcut config.json profilleridir. Varsayılan üç ayrı Codex oturumudur. Vibe için Mistral hesabı ve vibe-acp gerekir. Anahtarları arayüze yazmayın.
2. **Canlı demoyu başlat** düğmesi yeni bir çekirdek koşusu açar. İzin ekranında yalnızca beklediğiniz komutlara bir defalık izin verin. İzin reddi veya durdurma yedek profili tetiklemez.
3. Ajan 1 TCMB bültenini tarayıcıyla alır. Çekirdek data/saml-d-500.csv içindeki Kaggle SAML-D sentetik örneklemini bülten kurlarıyla TL'ye çevirir. Ajan 2 CSV ve piyasa JSON'unu analiz eder. Ajan 3 kaynakları ve hesaplamaları tam CSV üzerinden denetler.
4. Çekirdek akışında session/new, görev, araç, izin, girdi ve çıktı kayıtlarını izleyin. İletişim dosya aktarımı ve geri gönderme zarflarıyla gerçekleşir. Terminal mevcut çekirdeğin yazdırdığı son 80 satırı gösterir. Süreler izin beklemeyi içerir.
5. Dosyalar yalnızca bu koşunun oturum kaydıyla SHA-256 eşleşmesi sonrası gösterilir. İndirilen JSON gizlilik filtresinden geçer. Orijinal dosyalar runs altındaki ilgili oturum dizinindedir. Önceki oturumlar yeniden oynatılmaz.

Bağlantı araç veya izin aşamasına ulaşmadan kesilirse farklı bir yedek seçilmişse aynı görev bir kez o profilde denenir. Girdi üretilemezse çekirdek bağımlı rolleri çalıştıramaz. Komutun iki kez çalışmasını önlemek için araç çağrısından sonra otomatik tekrar yapılmaz. Denetim reddinde çekirdeğin kendi geri gönderme kuralı geçerlidir.

## Oturum kontrolü

`python canli_kontrol.py runs/OTURUM_KIMLIGI` komutunda paneldeki oturum klasörünü kullanın. Bu araç ACP oturum kimliklerini, izin ve çıktı ilişkisini, veri özetlerini, tam raporu ve son onayı kontrol eder. Eksik koşu sıfır dışı kodla sonuçlanır. Kontrol paneli beslemez.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Playwright ve ACP ile ürettim.
