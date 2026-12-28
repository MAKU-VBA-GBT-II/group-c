import csv
import json
import subprocess
import sys
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ajan2_analiz import ISTANBUL, InvalidInput, analyse, currency_limits, load_market, load_transactions
from ajan3_denetim import audit


class DovizTesti(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "banka.csv"

    def hesapla(self, rows, rates=None, limits=None):
        with self.path.open("w", newline="", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow("islem_id tarih islem_saati musteri_id doviz_cinsi doviz_tutari".split())
            for i, (customer, currency, amount) in enumerate(rows):
                writer.writerow([i, "2026-12-23", f"16:{i//60:02}:{i%60:02}", customer, currency, amount])
        return analyse(self.path, ("ornek", rates or {}, []), limits, 3, .02)["islemler"]

    def test_orneklem_ve_kur_bagimsizligi(self):
        self.assertEqual(currency_limits(), {"USD": Decimal("20981.53"), "EUR": Decimal("22103.20")})
        with (ROOT / "data/saml-d-500.csv").open(encoding="utf-8-sig") as f:
            rows = [(r["musteri_id"], r["doviz_cinsi"], r["doviz_tutari"]) for r in csv.DictReader(f)]
        base = self.hesapla(rows)
        self.assertEqual(len(base), 500)
        self.assertNotIn("tutar_try", base[0])
        self.assertEqual(base[0]["doviz_tutari"]["deger"], float(rows[0][2]))
        today = datetime(2026, 12, 23, 15, 30, tzinfo=ISTANBUL)
        for factor in (1, 1.1, 1.2):
            rates = {}
            for code, price in (("USD", 51), ("EUR", 55)):
                for days in (0, 1):
                    t = today - timedelta(days=days)
                    rates[t.date(), code] = (t, {"deger": price if days else price * factor})
            result = self.hesapla(rows, rates)
            self.assertEqual([r["analiz_sonucu"] for r in result], [r["analiz_sonucu"] for r in base])
            self.assertEqual(any("kur değişimi" in r["gerekce"].lower() for r in result), factor > 1)

    def test_ayni_musteride_iki_medyan(self):
        rows = [("A", code, amount) for i in (-1, 0, 1)
                for code, amount in (("USD", 100+i), ("EUR", 1000+i))]
        rows += [("A", "USD", 300), ("A", "EUR", 300)]
        usd, eur = self.hesapla(rows, limits={"USD": 50, "EUR": 50})[-2:]
        self.assertIn("300 USD", usd["gerekce"])
        self.assertIn("3000 EUR", eur["gerekce"])
        self.assertEqual(usd["analiz_sonucu"], "inceleme_gerekli")
        self.assertEqual(eur["analiz_sonucu"], "piyasa_ile_uyumlu")

    def test_esik_ve_birim(self):
        rows = [("A", "USD", "20981.53"), ("A", "EUR", "20981.53")]
        self.assertEqual([r["analiz_sonucu"] for r in self.hesapla(rows)],
                         ["inceleme_gerekli", "piyasa_ile_uyumlu"])
        with self.assertRaises(ValueError):
            self.hesapla([("A", "TRY", 100)])

    def test_23_aralik_arsiv_komutu(self):
        run = ROOT / "runs/20261223T222119276120Z-578e1de4"
        with (ROOT / "data/saml-d-500.csv").open(encoding="utf-8-sig") as f:
            sample = {"SAML-" + r["kaynak_sira"]: r for r in csv.DictReader(f)}
        with (run / "sentetik-demo-banka-t0.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        with self.path.open("w", newline="", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow("islem_id tarih islem_saati musteri_id doviz_cinsi doviz_tutari".split())
            for r in rows:
                original = sample[r["islem_id"]]
                self.assertEqual(original["doviz_cinsi"], r["doviz_cinsi"])
                writer.writerow([r["islem_id"], r["tarih"], r["islem_saati"], original["musteri_id"],
                                 original["doviz_cinsi"], original["doviz_tutari"]])
        data = json.loads((run / "ajan1-t0.json").read_text(encoding="utf8"))
        data["veri_turu"] = "ornek"  # Tarihsel test. Güncel bülten gibi değerlendirme.
        market = self.path.with_suffix(".json")
        output = self.path.with_name("sonuc.json")
        decisions = []
        for factor in (1, 1.1, 1.2):
            modified = json.loads(json.dumps(data))
            for rate in modified["kurlar"]:
                rate["alis_kuru_try"]["deger"] *= factor
            market.write_text(json.dumps(modified), encoding="utf8")
            subprocess.run([sys.executable, str(ROOT / "src/ajan2_analiz.py"), "analiz",
                            "--banka", self.path, "--piyasa", market, "--cikti", output], check=True)
            items = json.loads(output.read_text(encoding="utf8"))["islemler"]
            self.assertEqual(len(items), 500)
            self.assertEqual(set(sample), {i["islem_id"] for i in items})
            for i in items:
                self.assertNotIn("tutar_try", i)
                original = sample[i["islem_id"]]
                amount = i["doviz_tutari"]
                self.assertEqual(i["doviz_cinsi"], original["doviz_cinsi"])
                self.assertEqual(amount["deger"], float(original["doviz_tutari"]))
                self.assertEqual(amount["kaynak"], self.path.as_posix())
                self.assertEqual(amount["uretim_zamani"], i["islem_zamani"])
                self.assertTrue(i["gerekce"].strip())
            decisions.append({i["islem_id"]: i["analiz_sonucu"] for i in items})
        self.assertEqual(decisions[0], decisions[1])
        self.assertEqual(decisions[0], decisions[2])
        for code, expected in (("USD", 9), ("EUR", 6)):
            flagged = sum(i["doviz_cinsi"] == code and i["analiz_sonucu"] == "inceleme_gerekli"
                          for i in items)
            self.assertEqual(flagged, expected)

    def test_eski_tutar_otomatik_kabul_edilmez(self):
        self.path.write_text("islem_id,tarih,islem_saati,musteri_id,doviz_cinsi,islem_tutari_try\n"
                             "A,2026-12-23,15:30:00,M1,USD,20000\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "doviz_tutari"):
            analyse(self.path, ("ornek", {}, []), None, 3, .02)

    def test_bes_bulten_yedi_gun_ve_eksik_kur(self):
        now = datetime(2026, 12, 28, 12, tzinfo=ISTANBUL)
        records = []
        for day in (25, 24, 23, 22, 21):
            date = f"2026-12-{day}"
            for code in ("USD", "EUR"):
                price = 51 if code == "USD" and day == 23 else 50
                records.append({"tarih": date, "doviz_cinsi": code, "alis_kuru_try": {
                    "deger": price, "kaynak": "https://example.org/rates",
                    "uretim_zamani": date + "T15:30:00+03:00"}})
        path = self.path.with_suffix(".json")
        path.write_text(json.dumps({"veri_turu": "canli", "kurlar": records,
                                    "piyasa_olaylari": []}), encoding="utf8")
        with patch("ajan2_analiz.datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            _, rates, _ = load_market(path, 7, require_live=True)
            self.assertEqual(len(rates), 10)
            clock.now.return_value = now + timedelta(days=1)
            with self.assertRaisesRegex(InvalidInput, "7 günden eski"):
                load_market(path, 7, require_live=True)
            self.assertEqual(len(load_market(path, 8, require_live=True)[1]), 10)
        rows = [("A", "USD", 30000), ("A", "EUR", 30000)]
        usd, eur = self.hesapla(rows, rates)
        self.assertEqual(usd["referans_kur"]["deger"], 51)
        self.assertIn("kur değişimi", usd["gerekce"])
        self.assertNotIn("kur değişimi", eur["gerekce"])
        missing = self.hesapla(rows)[0]
        self.assertEqual(missing["analiz_sonucu"], usd["analiz_sonucu"])
        self.assertNotIn("kur değişimi", missing["gerekce"].lower())

    def test_teslim_birim_medyan_ve_eksik_kur(self):
        rows = [("A", code, value) for i in range(3)
                for code, value in (("USD", 8999+i), ("EUR", 999+i))]
        rows += [("A", "USD", 25000), ("A", "EUR", 25000)]
        items = self.hesapla(rows)
        bank = {r["islem_id"]: (t, v, r) for t, v, r in load_transactions(self.path)}
        payload = {"veri_turu": "ornek", "islemler": items}

        def denetle():
            return audit(payload, bank, self.path.resolve(), 7,
                         market={"veri_turu": "ornek", "kurlar": [], "piyasa_olaylari": []},
                         limits=(None, Decimal(3), Decimal(".02")), complete=True)

        report = denetle()
        self.assertEqual(report["hesaplama_sinirlari"], ["8 işlemde kur değişimi hesaplanamadı."])
        usd, eur = report["islemler"][-2:]
        self.assertEqual(Decimal(usd["hesaplama_denetimi"]["islem_esigi"]), 27000)
        self.assertEqual(Decimal(eur["hesaplama_denetimi"]["islem_esigi"]), Decimal("22103.20"))
        self.assertEqual(usd["analiz_sonucu"], "piyasa_ile_uyumlu")
        self.assertEqual(eur["analiz_sonucu"], "inceleme_gerekli")
        for key, bad in (("doviz_cinsi", "USD"), ("analiz_sonucu", "piyasa_ile_uyumlu"),
                         ("tutar_try", items[-1]["doviz_tutari"])):
            with self.subTest(key=key), patch.dict(items[-1], {key: bad}):
                with self.assertRaises(InvalidInput):
                    denetle()
