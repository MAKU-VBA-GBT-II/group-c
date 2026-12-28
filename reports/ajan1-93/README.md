# 28 Aralık 2026 – Ajan 1 kontrolü

`python src/ajan1_topla.py --tarayici msedge --cikti reports/ajan1-93/ajan1.json` ile [21–25 Aralık bültenleri](ajan1.json) alındı. Her gün için bir USD ve bir EUR alış kuru var.

Windows üzerinde `python -m unittest discover -s tests` ile 135 test geçti. Beş yeni test hafta sonu ve tatil geçişini, yanlış bülten tarihini, HTTP hatasını, arşiv arama sınırını ve robots.txt kısıtını kapsıyor.

Canlı JSON ile geçici banka CSV’si üretildi. Ajan 2 ve Ajan 3 kendi çekirdek ayarlarıyla doğrudan Python üzerinden çalıştırıldı. Ajan 3 onay verdi ve çekirdek rapor kontrolü geçti. 500 işlemin tamamında önceki kur ve değişim oranı doluydu. Bu kontrol hem main tabanlı Ajan 1 dalında hem yerel döviz analizi dalında yapıldı. Tam ACP ve panel koşusu ayrıca yapılmalı.

Uzun tatillerde beşinci yayın yedi takvim gününden eski olabilir. Mevcut Ajan 2 ve Ajan 3 yaş kontrolü bu durumda girdiyi reddeder.

Kanıt: skills/ajan1-teslim/SKILL.md becerisini kullanarak Python ve Playwright ile ürettim.
