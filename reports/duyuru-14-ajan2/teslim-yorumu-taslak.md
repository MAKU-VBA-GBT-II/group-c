# Duyuru 14 · Ajan 2 prova teslimi

Örnek piyasa JSON'u ve sentetik banka CSV'siyle Ajan 2 analizini çalıştırdım. Analiz çıkış kodu `0`. Banka CSV'sindeki 500 işlem kimliğinin her biri analiz çıktısında tam bir kez yer alıyor. 504 sayısal kaydın kaynağını ve saat dilimi içeren üretim zamanını doğruladım. [Analiz çıktısı](analiz-prova.json)

Analiz 256 işlemi `inceleme_gerekli`, 191 işlemi `yetersiz_veri` ve 53 işlemi `piyasa_ile_uyumlu` olarak sınıflandırdı. Dört işlemde referans kur, on işlemde en az bir piyasa olayı eşleşti.

Bozuk piyasa girdisinde doğrulama çıkış kodu `2`. Ajan 1'e yönelik red zarfı, `$.kurlar[0].alis_kuru_try.uretim_zamani` alanının eksik olduğunu bildiriyor. Ajan 2 güncellik testi de geçti. [Red zarfı](red-prova.json)

Canlı analiz ve canlı teslim kanıtı için Ajan 1'in güncel piyasa JSON'u bekleniyor. Rol issue'su ve PR bağlantısı, yayımlandıklarında bu taslağa eklenebilir. [Alma](../../skills/ajan2-alma/SKILL.md) · [İşleme](../../skills/ajan2-isleme/SKILL.md) · [Teslim](../../skills/ajan2-teslim/SKILL.md)

## Prova komutları

```powershell
python src/ajan2_analiz.py analiz --piyasa data/ornek-ajan1.json --banka data/banka-islemleri.csv --cikti reports/duyuru-14-ajan2/analiz-prova.json
python src/ajan2_analiz.py dogrula --piyasa data/ajan2-bozuk-girdi.json --cikti reports/duyuru-14-ajan2/red-prova.json
python -m unittest discover -s tests -p 'test_ajan2*.py'
```

Kanıt: skills/ajan2-alma/SKILL.md becerisini kullanarak Python ile red zarfını ürettim.

Kanıt: skills/ajan2-isleme/SKILL.md becerisini kullanarak Python ile örnek analiz çıktısını ürettim.

Kanıt: skills/ajan2-teslim/SKILL.md becerisini kullanarak Python ile analiz ve red kanıtı doğrulama sonuçlarını ürettim.
