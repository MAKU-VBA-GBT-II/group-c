# GitHub teslim yorumu

**PM için yayın öncesi not** — Bu metni henüz paylaşma. Release yayımlandığında aşağıdaki iki yer tutucuyu gerçek değerlerle değiştir. Etiket, main ve başarılı Actions koşusunun aynı commit’e ait olduğunu doğrula. Bağlantıları oturumsuz tarayıcıda aç. Yalnızca çizginin altını gönder.

---

@eofdred merhaba hocam,

Grup C olarak VBA Bankacılık projemizin [final sürümünü](https://github.com/MAKU-VBA-GBT-II/group-c/releases/tag/final) paylaşıyoruz. [Teslim commit’i](https://github.com/MAKU-VBA-GBT-II/group-c/commit/FINAL_SHA) · [Windows, macOS ve Ubuntu testleri](https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/MAIN_RUN_ID)

Ajan 1 TCMB kurlarını topluyor. Ajan 2, işlem anında erişilebilen verilerle sentetik banka işlemlerini değerlendiriyor. Ajan 3 sonuçları denetleyerek rapor üretiyor veya gerekçesiyle geri gönderiyor.

Depo kökünde `python baslat.py --sadece-kur` ile kurulumu doğrulayabilir, seçtiğiniz ACP aracında oturum açtıktan sonra `python baslat.py` ile demoyu başlatabilirsiniz.

- [Kurulum ve demo](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/docs/cekirdek-acp.md)
- [Codex kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/evidence/duyuru-14/codex/oturum.jsonl) · [Mistral Vibe kaydı](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/evidence/duyuru-14/vibe/oturum.jsonl) · [Karşılaştırma ve sınırlamalar](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/docs/coklu-arac-testi.md)
- [500 işlem ve red örneği](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/reports/duyuru-14-ajan2/teslim.md) · [Test günlüğü](https://github.com/MAKU-VBA-GBT-II/group-c/blob/final/tests/test-log.md)

İyi çalışmalar dileriz.

Grup C adına Rüveyda Başboğa

Kanıt: skills/pm-rapor/SKILL.md becerisini kullanarak Git ve PowerShell ile ürettim.
