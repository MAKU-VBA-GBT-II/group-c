import copy
import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import ajan2_analiz as analysis
import ajan3_denetim as audit


class RateBoundaryTests(unittest.TestCase):
    def test_iki_ajan_ayni_esik_kararini_verir(self):
        bank_path = ROOT / "data/banka-islemleri.csv"
        bank = {r["islem_id"]: (t, v, r) for t, v, r in audit.load_transactions(bank_path)}
        market = json.loads((ROOT / "data/ornek-ajan1.json").read_text(encoding="utf8"))
        reference = market["kurlar"][1]
        previous = copy.deepcopy(reference)
        previous["tarih"] = "2026-10-15"
        previous["alis_kuru_try"].update(deger=40.02, uretim_zamani="2026-10-15T15:30:00+03:00")
        market["kurlar"].append(previous)
        limits = (Decimal("500000"), Decimal("0.1"), Decimal("0.02"))
        with TemporaryDirectory() as directory:
            path = Path(directory) / "market.json"
            for rate, signal in ((40.8203, False), (40.8204, True), (40.8205, True),
                                 (39.2197, False), (39.2196, True), (39.2195, True)):
                with self.subTest(rate=rate):
                    reference["alis_kuru_try"]["deger"] = rate
                    path.write_text(json.dumps(market), encoding="utf8")
                    result = analysis.analyse(bank_path, analysis.load_market(path, 7), 500000, 0.1, 0.02)
                    row = next(r for r in result["islemler"] if r["islem_id"] == "1237")
                    self.assertEqual("kur değişimi" in row["gerekce"], signal)
                    result["islemler"] = [row]
                    report = audit.audit(result, bank, bank_path, 7, market=market, limits=limits)
                    checks = report["islemler"][0]["hesaplama_denetimi"]
                    self.assertIs(checks["kur_degisimi_esige_ulasti"], signal)
