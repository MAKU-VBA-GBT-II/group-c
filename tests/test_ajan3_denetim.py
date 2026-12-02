"""Ajan 3 komut satırı ve sözleşme testleri."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class AuditTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.response = self.directory / "yanit.json"
        self.report = self.directory / "rapor.json"
        self.sample = load(ROOT / "data/ornek-ajan2.json")

    def run_audit(self, input_path, *extra_args):
        return subprocess.run([
            sys.executable, "src/ajan3_denetim.py", "--girdi", str(input_path),
            "--yanit", str(self.response), "--rapor", str(self.report), *extra_args,
        ], cwd=ROOT, capture_output=True)

    def assert_red(self, location, raw=None):
        input_path = self.directory / "girdi.json"
        input_path.write_text(json.dumps(self.sample) if raw is None else raw, encoding="utf-8")
        result = self.run_audit(input_path)
        self.assertEqual(result.returncode, 2, result.stderr)
        response = load(self.response)
        self.assertEqual(response["durum"], "red")
        self.assertEqual(response["hedef_ajan"], "ajan2")
        self.assertEqual(response["sorunlu_alanlar"], [location])
        self.assertTrue(response["gerekce"])
        self.assertFalse(self.report.exists())

    def test_onay_ve_kaynakli_rapor(self):
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(load(self.response), load(ROOT / "data/ajan3-onay.json"))
        report = load(self.report)
        self.assertEqual(report, load(ROOT / "reports/ajan3-nihai-rapor.json"))
        row = report["islemler"][0]
        self.assertEqual(row["denetim_etiketi"], "aciklanamayan_islem")
        self.assertTrue(row["denetim_gerekcesi"])
        for key in ("tutar_try", "referans_kur", "eslesen_olaylar", "gerekce"):
            self.assertEqual(row[key], self.sample["islemler"][0][key])

    def test_red_kaniti(self):
        result = self.run_audit("data/ajan3-bozuk-girdi.json")
        self.assertEqual(result.returncode, 2, result.stderr)
        response = load(self.response)
        self.assertEqual(response, load(ROOT / "data/ajan3-red.json"))
        self.assertEqual(response["sorunlu_alanlar"], ["$.islemler[0].tutar_try.uretim_zamani"])
        self.assertFalse(self.report.exists())

    def test_ajan2_tam_analiz_ciktisi(self):
        result = self.run_audit("data/ajan2-analiz.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        upstream = load(ROOT / "data/ajan2-analiz.json")["islemler"]
        rows = load(self.report)["islemler"]
        self.assertEqual([row["islem_id"] for row in rows], [row["islem_id"] for row in upstream])
        self.assertGreater(len(rows), 1)

    def test_bayat_canli_kur(self):
        self.sample["veri_turu"] = "canli"
        self.sample["islemler"][0]["referans_kur"]["kaynak"] = "https://www.tcmb.gov.tr/kurlar/today.xml"
        self.assert_red("$.islemler[0].referans_kur.uretim_zamani")

    def test_uyumsuz_doviz_birimi(self):
        self.sample["islemler"][0]["doviz_cinsi"] = "USD"
        self.assert_red("$.islemler[0].doviz_cinsi")

    def test_uyumsuz_banka_tutari(self):
        self.sample["islemler"][0]["tutar_try"]["deger"] = 1
        self.assert_red("$.islemler[0].tutar_try.deger")

    def test_islemden_sonra_yayimlanan_kur(self):
        self.sample["islemler"][0]["referans_kur"]["uretim_zamani"] = "2026-10-16T17:00:00+03:00"
        self.assert_red("$.islemler[0].referans_kur.uretim_zamani")

    def test_mevcut_raporu_korur(self):
        self.report.write_text("önceki rapor", encoding="utf-8")
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report.read_text(encoding="utf-8"), "önceki rapor")
        self.assertFalse(self.response.exists())

    def test_bos_analizi_reddeder(self):
        self.sample["islemler"] = []
        self.assert_red("$.islemler")

    def test_yetersiz_veri_etiketi_kurla_celisirse_reddeder(self):
        self.sample["islemler"][0]["analiz_sonucu"] = "yetersiz_veri"
        self.assert_red("$.islemler[0].analiz_sonucu")

    def test_islemle_ayni_anda_yayimlanan_olayi_reddeder(self):
        row = self.sample["islemler"][0]
        row["eslesen_olaylar"][0]["yayin_zamani"] = row["islem_zamani"]
        self.assert_red("$.islemler[0].eslesen_olaylar[0].yayin_zamani")

    def test_yinelenen_json_anahtarini_reddeder(self):
        self.assert_red("$", '{"veri_turu":"canli","veri_turu":"ornek","islemler":[]}')

    def test_sonlu_olmayan_json_sayisini_reddeder(self):
        self.assert_red("$", '{"veri_turu":"ornek","islemler":[],"ek":1e999}')

    def test_banka_dosyasi_hatasi_red_zarfi_uretmez(self):
        result = self.run_audit("data/ornek-ajan2.json", "--banka", str(self.directory / "yok.csv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(self.response.exists())
        self.assertFalse(self.report.exists())

    def test_yanit_yazilamazsa_raporu_geri_alir(self):
        self.response = self.directory / "yok" / "yanit.json"
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(self.response.exists())
        self.assertFalse(self.report.exists())
