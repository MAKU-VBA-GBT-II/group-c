# Soft Fintech AI Command Center

Windows'ta `Baslat.cmd` dosyasını açın. Diğer sistemlerde Playwright, Chromium ve tzdata bulunan Python ortamında `python -B server.py` çalıştırın. [Yerel paneli açın](http://127.0.0.1:8795/).

## Döviz simülasyonu

Ana sayfa #95 kapsamındaki iki onaylı koşunun kayıtlarını gösterir. Akışı oynat düğmesi üç aşamayı hızlandırılmış olarak gösterir. USD ve EUR eşiklerini değiştirip Hesapla düğmesine basın. Kararı değişenler filtresi denemeyi kayıtlı raporla karşılaştırır. Yeni bir ACP oturumu açılmaz.

Kayıtları yeniden üretmek için bu dizinde `python snapshot.py <493604d-çalışma-dizini>` çalıştırın. Önceki canlı panel ve geçmiş oturumlar [burada](http://127.0.0.1:8795/studio) açılır. Aşağıdaki bölüm önceki panel içindir.

## Sunum

**Sunum** düğmesi tam ekranı açar. Ağdaki hareketli noktalar, açık sekmede yeni alınan görev isteği ve çıktı olaylarına karşılık gelir. Geçmişe bakmak animasyon başlatmaz. Grafiklerde yeşil çalışma süresini, mavi yanıt süresini gösterir. **Teknik detaylar** gerçek terminal ve çekirdek kayıtlarını içerir.

**Kaynaklar** bölümünde aynı örneklemdeki döviz dağılımı ve ayrı TCMB arşivi bulunur. Kartta döviz koduna basarak histogramı USD ve EUR arasında değiştirin. Tarihsel kurlar güncel görev girdisi değildir. İnceleme kararı şüpheli işlem etiketi değildir.

Canlı koşu bittiğinde rapor kendiliğinden açılır. Her raporun kimliği o koşunun oturum kimliğidir. **Geçmiş** menüsünden önce bir rapor seçin, sonra yeniden **Geçmiş** menüsünden diğer kaydın karşılaştırma düğmesine basın. Kesintide kapanış zamanı yoksa son kayıt zamanı gösterilir.

1. **Profiller** bölümünde her rol için oturum açılmış bir ACP profili seçin. Codex, Mistral Vibe ve Claude Code projenin üç profilidir. Vibe, Mistral'in aracıdır. Her görev rolü ayrı ACP oturumu açar. Varsayılan Codex'tir. Bağlantı ilk araç veya izin isteğinden önce kesilirse seçili farklı yedek profil denenir.
2. **Demoyu başlat** ile yeni tam zinciri başlatın. Gerçek komutu kontrol edip her rol için bir kez izin verin. İzin reddi yedek geçişine neden olmaz. Eksik girdiye bağlı görevler sonuç üretmez.
3. Ajan 1 TCMB bültenini alır. Çekirdek Kaggle SAML-D örneklemini TL'ye dönüştürür. Ajan 2 analiz eder. Ajan 3 hesaplamaları denetler. Kartlardan profil, süre, görev metni ve gerçek çıktıyı inceleyin. Ajan ağı çekirdeğin görev isteklerini, girdi atamalarını, çıktılarını ve geri gönderme zarflarını sayar. Doğrudan sohbet varsayılmaz.
4. **Duraklat** devam eden işi kesmeden sonraki rolün ACP isteğini bekletir. **Devam et** bu engeli kaldırır. **Durdur** sadece bu panelin başlattığı demo süreç ağacını sonlandırır. **Yeniden başlat** yeni bir tam koşu oluşturur.
5. Kart detaylarındaki **Yalnız bu rolü çalıştır** yalnızca ilgili rolü başlatır. Ajan 1 yeni bülten alır. Ajan 2 ve 3 için Geçmiş üzerinden onaylı ve güncel bir kaynak seçin. Seçili oturumun doğrulanmış girdileri kopyalanır. Tekil testin kaynak kimliği gösterilir ve tekil sonuç tam zincir onayı olarak sayılmaz.
6. **Sonuç raporu** altında yanıt süreleri, olaylar, gerçek işlem tablosu, PDF ve Excel bulunur. Süreler izin beklemeyi kapsar. Yanıt süresi session/prompt ile oturum_bitti arasındadır. Sistem saati TSİ'dir. Gösterge bağlantısı gözlemciye erişimi, kart bağlantısı ilgili ACP oturumunu gösterir.

## Sınırlar ve dosyalar

- Kaynak proje bitişikteki `../canli-demo` dizinidir. `config.json`, kaynak dosyalar ve mevcut oturumlar salt okunur kullanılır. Eski panel çalışıyorsa 8780 portuna yalnızca GET yapılır. Oradaki komutlar eski panelden onaylanır.
- Yeni çalışmalarda `sessions/<kimlik>/runtime` altında mevcut betiklerin, rol belgelerinin ve SAML-D'nin birebir kopyaları ile ayrı bir runs dizini kullanılır. Kaynak yapılandırması kopyalanmaz. Girişler yerel sağlayıcı hesabı üzerinden yapılır. Çalıştırma için mevcut profillerin komutları PATH üzerinden erişilebilir olmalıdır.
- Tarayıcı etkin koşuda yaklaşık 1,25 saniye, boşta 6,5 saniye aralıkla güncellenir. Sonuç dosyaları çekirdeğin kaydettiği SHA-256 ile eşleştirilir. Oturumun bülten tarihi gösterilir. Arşivdeki bülten yeni sorgu olarak sunulmaz. Eski oturumlarda terminal metni bulunmayabilir.
- Oturumlar ve üretilen kontrol belgeleri yerel kalır. `check_studio.py` çalışan panelde gerçek onaylı 500 işlemli kaydı okur. `check_controls.py` ayrı geçici sunucuda gerçek ACP bağlantısı açar ve test oturumunu durdurur. Her iki testin çıktıları `checks/` altındadır.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Playwright ve ACP ile ürettim.
