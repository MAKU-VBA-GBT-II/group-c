# GROUP C | AI COMPANY

## 30 Aralık sunum paneli

Normal başlatıcı (`python baslat.py`) yeni VBA Bankacılık panelini açar. İlk görüntü, iletilen 30 Aralık kurları ve eski TL eşikleriyle tekrar hesaplanan **sunum örneğidir**; gerçek ACP oturum kaydı olarak sunulmaz. Yeni canlı koşular için Profiller ve Demoyu başlat düğmelerini kullanın. İzinleri ekrandan tek seferlik verin veya reddedin. Sonuç raporunda PDF ve Excel, Geçmişte önceki oturumlar, Teknik detaylarda gerçek koşunun kayıtları bulunur. Kur eksikse TL istatistiğine dahil edilmez. Güncel ACP çekirdeği döviz cinsine özgü eşikleri uygular; demo örneği tarihsel TL kuralını gösterir.

Aşağıdaki önceki arayüz adımları, arşiv paneli (`python baslat.py --eski-panel`) için geçerlidir.


## Dersten önce

[Final paketinin](https://github.com/MAKU-VBA-GBT-II/group-c/releases/tag/final) commit kimliğini [teslim kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/issues/65) ve üç işletim sisteminin CI sonucu ile karşılaştırın. Yerel aday çalışma, yayımlanmış finalden farklı olabilir. Etikete girmeyen bir değişikliği teslim edilmiş saymayın.

Öğretim elemanının bilgisayarında Python 3.10+, internet, yazılabilir bir klasör ve seçilen sağlayıcıda kendi oturumu gerekir. ZIP'i çıkartın. Terminali içinde `baslat.py` olan klasörde açın. Hesap, çerez, anahtar ve sanal ortam taşımayın.

## Ajan 2 sunumu · Duyuru 14

[Yeni görevler ve hesap örneği](ajan2/duyuru14-92-94.md) üzerinden USD ve EUR eşiklerini, ayrı müşteri geçmişlerini ve kur sinyalini anlatın. Örnek görev 8.000, 9.000, 10.000, 25.000 ve 35.000 USD tutarlarını kullanır.

## Canlı gösterim

1. Windows'ta `python baslat.py`, macOS veya Linux'ta `python3 baslat.py` çalıştırın. Windows'ta `Baslat-Windows.cmd` aynı paneli boş bir portta açar. İlk kurulumun bitmesini bekleyin. Tarayıcı açılmazsa terminaldeki yerel adresi kullanın. Port doluysa `--port 0` ekleyin.
2. **Genel Bakış** bölümünde sayaçların bu sunucu açılışından itibaren başlatılan görevleri gösterdiğini anlatın. **Test ve Sistem** bölümünde dokuz beceriyi, kurulum durumunu ve kayıtlı koşuları gösterin. **GitHub CI kontrolü** yalnızca eşleşen commit için sonuç getirir.
3. **ACP Araç Seçimi** bölümünden öğretim elemanının oturum açtığı Codex, Claude Code veya Mistral Vibe aracını seçin. Hazır olmak yerel kurulumun bulunduğunu gösterir. Bağlandı durumu ACP oturum yanıtından gelir. Giriş gerekiyorsa sağlayıcının kendi uygulamasında tamamlayıp tekrar deneyin.
4. **Örnek görev** ile beş sentetik işlem ekleyin. Görevi, tutar eşiğini, medyan çarpanını ve kur değişim oranını gösterin. Başlangıç değerleri 20.981,53 USD, 22.103,20 EUR, 3× ve %2. **Görevi Başlat** düğmesine basın.
5. **İzin Merkezi** açıldığında ajanı, çalışacak betiği, oturum klasörünü ve parametreleri kontrol edin. Beklenen komuta bir defalık izin verin. Uygun olmayan isteği reddedin. Reddedilen işlem o koşuyu durdurur. İş kuralı nedeniyle geri gönderme ayrı bir akıştır.
6. Ajan 1'in TCMB kartındaki bülten tarihini, TSİ saatini ve bağlantısını gösterin. Banka verileri SAML-D kaynaklı sentetik işlemlerdir. Ek tutarlar seçilen döviz cinsindedir. İki kur varsa 500 temel işlem ve beş örnek satır beklenir.
7. Ajan 2'de **İnceleme gerekli** filtresini seçin. Sonra **Toplam işlem** kartına dönüp `EK-` arayın. EK-4 için önceki üç tutarın medyanı 9.000 USD'dir. 25.000 USD, 27.000 USD eşiğinin altındadır. EK-5 için medyan 9.500 USD olur. 35.000 USD, 28.500 USD eşiğini aşar. İnceleme etiketi tek başına suistimal kanıtı değildir.
8. Ajan 3'te gerçek işlem sayısı, önceki kurun varlığı ve hesaplama sınırlarını açıklayın. **Görev Sonuçları** bölümünde EK-4 ve EK-5'i seçip gerekçeleri karşılaştırın. JSON raporunu ve JSONL oturumunu indirin. Bunlar aynı oturum klasöründen gelmelidir.
9. **Kontrollü geri gönderme** ile yeni görev başlatın. İlk analiz korunur. Çekirdek bir kopyadaki ilk kararı değiştirir. Ajan 3 sorunlu alanı ve gerekçeyi bildirir. Ajan 2'nin düzeltme komutuna, ardından Ajan 3'ün denetimine ayrı ayrı izin verin. Eski ve yeni çıktıları karşılaştırın. En çok iki geri gönderme vardır.
10. **Oturum Kayıtları** bölümünde Ajan 2 ve beceri okuma filtresini gösterin. Ardından izin kararı, çıktı ve geri gönderme olaylarını inceleyin. Gerçek kayıtta `tam_hesaplama_denetimi` doğru olmalı, her rapor satırında `hesaplama_denetimi` bulunmalıdır. `hesaplama_sinirlari` ile önceki kur eksikliğini ayrı değerlendirin.

## Sorun çıkarsa

- Kurulum için `python baslat.py --sadece-kur` çalıştırın. Linux tarayıcı sistem paketi isterse ekrandaki yönergeyi izleyin. Global Python paketleri yüklemeyin.
- Bekleyen izin varsa önce komutu inceleyin. Adaptör yanıt vermiyorsa **Durdur** ile koşuyu bitirin. Aktif terminali kapatmadan tanıyı ve oturum kimliğini alın.
- TCMB erişimi yoksa kayıtlı ekranları yalnızca geçmiş kanıt olarak gösterin. Canlı başarı beyan etmeyin.
- [#94](https://github.com/MAKU-VBA-GBT-II/group-c/issues/94) kapsamında Melih tüm akışı anlatır. Hiranur veri toplamayı, Rüveyda döviz bazlı işlem analizini, Gürol denetimi açıklar. Herkes kendi bölümünde Melih’e destek verir. Birlikte prova yapıldığında gerçek tarihi issue’ya ekleyin. Kura ve katılım tablosu kaldırıldı.
- Her ajan için İzin Merkezi’ni takip edin. Geri sayım her istek için ayrı başlar (varsayılan 300 saniye). Süre dolarsa komut çalışmaz. Görevi yeniden başlatın. İlk Codex girişinde tarayıcıda hesap doğrulamasını tamamlayın.
