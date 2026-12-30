# Grup C · 16 Aralık 2026 final kontrolü

[72fab55](https://github.com/MAKU-VBA-GBT-II/group-c/commit/72fab55ccdc8aa06aee3cc988bf80910b9c12bba) üzerinde [üç işletim sisteminde kurulum ve testler](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/49864145746) geçti. Ayrı Windows klonunda mevcut izole ortamla Chromium 160.0.8195.19 açıldı ve 84 test geçti.

## Canlı prova

İlk istekte TCMB robots.txt bağlantısı sıfırlandı. Edge ile yeniden denendi. Ajan 1 [16 Aralık bülteninden](https://www.tcmb.gov.tr/kurlar/202612/16122026.xml) iki kur aldı. Çekirdek bu bültenle iki sentetik işlem üretti. Ajan 2 canlı girdi şartıyla ikisini de eşleştirdi. Ajan 3 tüm CSV’yi 500.000 TL, medyan çarpanı 3 ve %2 kur eşiğiyle kontrol etti. Sorunlu alan yok.

[Piyasa](pm-final-72fab55/ajan1.json) · [CSV](pm-final-72fab55/demo.csv) · [Analiz](pm-final-72fab55/ajan2.json) · [Onay](pm-final-72fab55/ajan3.json) · [Rapor](pm-final-72fab55/rapor.json)

Bu prova Python komutlarıyla yapıldı. Yeni ACP oturumu, Hiranur’un bağımsız teyidi ve ekip provası ayrı çalışmalardır. Diğer klasörlerde 500 işlemli örnek ve üç eski oturumun yeniden analizleri bulunur. Teslim yorumundaki final bağlantıları ancak yayın sonrasında kullanılabilir.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python, Playwright ve PowerShell ile ürettim.
