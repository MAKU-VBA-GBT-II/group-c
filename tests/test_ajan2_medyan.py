import inspect
import json
import sys
from decimal import Decimal
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import ajan2_analiz as analysis
import ajan3_denetim as audit


def medyan_provasi(path, amount):
    header = "islem_id,tarih,islem_saati,musteri_id,doviz_cinsi,islem_tutari_try"
    rows = [f"{i},2026-10-16,10:00:0{i},M1,TRY,{value}"
            for i, value in enumerate(["170000.10"] * 3 + [amount])]
    path.write_text("\n".join([header, *rows]), encoding="utf8")
    return analysis.analyse(path, ("ornek", {}, []), 500000, 3, 0.02)


class MedianTests(unittest.TestCase):
    def test_medyan_carpani_kurus_siniri(self):
        with TemporaryDirectory() as folder:
            for amount, expected in (("510000.29", "piyasa_ile_uyumlu"),
                                     ("510000.30", "inceleme_gerekli"),
                                     ("510000.31", "inceleme_gerekli")):
                with self.subTest(amount=amount):
                    result = medyan_provasi(Path(folder) / "banka.csv", amount)
                    self.assertEqual(result["islemler"][-1]["analiz_sonucu"], expected)

    @unittest.skipUnless("complete" in inspect.signature(audit.audit).parameters,
                         "Tam CSV denetimi için #55 gerekiyor")
    def test_tam_csv_medyan_denetimi(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "banka.csv"
            for amount in ("510000.29", "510000.30", "510000.31"):
                with self.subTest(amount=amount):
                    payload = json.loads(json.dumps(medyan_provasi(path, amount)))
                    bank = {r["islem_id"]: (t, v, r) for t, v, r in audit.load_transactions(path)}
                    limits = (Decimal("500000"), Decimal("3"), Decimal("0.02"))
                    # CLI gibi kısa adları ve sembolik bağlantıları çöz.
                    report = audit.audit(payload, bank, path.resolve(), 7, limits=limits, complete=True)
                    checks = report["islemler"][-1]["hesaplama_denetimi"]
                    self.assertEqual(Decimal(checks["islem_esigi_try"]), Decimal("510000.30"))
