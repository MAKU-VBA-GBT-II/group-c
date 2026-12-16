# Grup C canlı demo provası

## Rüveyda için 60 saniyelik anlatım

“Ben Ajan 2’de piyasa verisini banka işlemleriyle eşleştiriyorum. Önce kaynağı, üretim zamanını ve canlı verinin güncelliğini kontrol ediyorum. Örneğin bu kayıtta alış kurunun üretim zamanı eksik. Ekrandaki red zarfı Ajan 1’e hangi alanı düzeltmesi gerektiğini gösteriyor.

Geçerli girdide aynı gün ve para birimindeki kurlara bakıyorum. Saat 15.30’da yayımlanan kuru saat 14.00’te yapılan işlemde kullanmıyorum. Böylece karar verirken o anda bilinen bilgilerle sınırlı kalıyorum.

Tutar eşiğini müşterinin önceki işlemlerine göre belirliyorum. Örneğin önceki üç tutar 100, 200 ve 300 bin liraysa medyan 200 bin, eşik 600 bin lira. Tam 600 bin liralık işlem de incelemeye giriyor. Kurda yüzde iki değişim varsa bunu gerekçeye ekliyorum. İşlemin nedenini kesin bildiğimi söylemiyorum. Ajan 3 aynı girdilerle hesabı kontrol edip kararını veriyor.”

## Ekranda gösterilecekler

Depo kökünde Windows PowerShell ile çalış. macOS ve Linux’ta ilk komutta `python3`, sonraki komutlarda `.venv/bin/python` kullan.

```powershell
python baslat.py --sadece-kur
.venv/Scripts/python.exe src/ajan2_analiz.py dogrula --piyasa data/ajan2-bozuk-girdi.json --cikti .venv/prova-red.json
$LASTEXITCODE
Get-Content -Encoding UTF8 .venv/prova-red.json
.venv/Scripts/python.exe src/ajan2_analiz.py analiz --piyasa data/ornek-ajan1.json --banka data/banka-islemleri.csv --cikti .venv/prova-analiz.json
(Get-Content -Raw -Encoding UTF8 .venv/prova-analiz.json | ConvertFrom-Json).islemler.Count
```

Red için kod 2 ve `$.kurlar[0].alis_kuru_try.uretim_zamani`, örnek analiz için 500 satır bekle. Bu iki komut çevrimdışı örnek kullanır. Canlı zincirde seçilen aracın oturumunu önceden aç.

```powershell
python baslat.py --arac codex --zincir --gorev "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
```

Her komutu okuyup uygun olana bir defalık izin ver. Terminalin gösterdiği oturumda ajan çıktılarını, raporu ve son `zincir_bitti` kaydını aç. Kontrollü geri gönderme için aynı komuta `--denetim-red-demosu` ekle.

## Hocanın sorabileceği sorular

- **Üç geçmiş işlem yoksa?** Sabit eşik 500.000 TL. Üç veya daha fazla geçmiş işlemde 500.000 TL ile medyanın üç katından büyük olanı seçiyoruz.
- **Tam %2 nasıl sınanıyor?** 40,02’den 40,8204’e artış ve 39,2196’ya düşüş eşikte. Ondalık sayılarla mutlak farkı önceki kurun %2’siyle karşılaştırıyoruz.
- **Kur yoksa?** Önce tutar eşiğini kontrol ediyoruz. Eşik altındaki döviz işleminde referans kur yoksa yetersiz veri diyoruz.
- **Bayat veri ve bozuk CSV aynı mı?** Canlı girdide varsayılan yaş sınırı yedi gün. Geçersiz piyasa girdisi kod 2 ile geri döner. Yerel CSV veya yazma hatası kod 1 üretir.
- **Neden bazen iki, bazen 500 işlem var?** Canlı demo bültenle uyumlu iki sentetik işlem kullanıyor. Tam CSV provası ayrı bir veri kümesiyle kapsamı sınar.
- **Sonsuz döngüyü kim engelliyor?** Çekirdek iki geri gönderme hakkı tanır. Üçüncü redde tur 2’de durur.
- **Üç araç da canlı çalıştı mı?** Üç profil var. Karşılaştırma için Codex ve Vibe kayıtlarını gösterebiliriz.

## Dört kişilik prova çizelgesi

- [ ] Melih kurulumu, profil seçimini, izinleri ve oturum yolunu gösterdi.
- [ ] Hiranur TCMB kaynağını, yayın saatini ve iki kurun çıktısını gösterdi.
- [ ] Rüveyda eksik alanı, eşik örneğini ve işlem sayısını gösterdi.
- [ ] Gürol tam CSV denetimini, gerekçeli reddi ve onay raporunu gösterdi.
- [ ] Dört rolü kâğıtlara yazıp kura çekin. Her üye başka bir rolün girdisini, komutunu ve çıktısını bir dakikada anlatsın.
- [ ] Bir kez normal zinciri, bir kez kontrollü reddi deneyin. Tur numarasını ve rapor yolunu kaydedin.
- [ ] Bağlantı kesilirse [önceki kayıtları](../../docs/coklu-arac-testi.md) tarihini söyleyerek gösterin. Kişisel yolları ve oturum bilgilerini ekranda gizleyin.
- [ ] Prova tarihini, katılanları, commit’i, takılan adımı ve tekrar sonucunu kaydedin.

Kanıt: skills/ajan2-isleme/SKILL.md becerisini kullanarak Python ve Git ile ürettim.
