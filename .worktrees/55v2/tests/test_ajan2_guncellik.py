"""Canlı bir dosyadaki güncel kayıtlar bayat kayıtları gizleyemez."""

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Ajan2GuncellikTesti(unittest.TestCase):
    def test_canli_analiz_ornek_girdiyi_ajan1e_iade_eder(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "ajan2.json"
            command = [
                sys.executable, str(ROOT / "src/ajan2_analiz.py"), "analiz",
                "--canli-zorunlu", "--piyasa", str(ROOT / "data/ornek-ajan1.json"),
                "--cikti", str(output),
            ]
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            red = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(red["durum"], "red")
            self.assertEqual(red["hedef_ajan"], "ajan1")
            self.assertEqual(red["sorunlu_alanlar"], ["$.veri_turu"])

    def test_karisik_canli_girdi_bayat_kaydin_yoluyla_reddedilir(self):
        now = datetime.now(timezone(timedelta(hours=3)))
        event = {"olay_turu": "faiz_karari", "aciklama": "Test kaydı", "kaynak": "https://example.invalid"}
        for records, path in (
            ({
                "kurlar": [{
                    "tarih": (now - timedelta(days=30)).date().isoformat(),
                    "doviz_cinsi": "USD",
                    "alis_kuru_try": {
                        "deger": 34.85,
                        "kaynak": event["kaynak"],
                        "uretim_zamani": (now - timedelta(days=30)).isoformat(),
                    },
                }],
                "piyasa_olaylari": [dict(event, yayin_zamani=now.isoformat())],
            }, "$.kurlar[0].alis_kuru_try.uretim_zamani"),
            ({
                "kurlar": [],
                "piyasa_olaylari": [
                    dict(event, yayin_zamani=now.isoformat()),
                    dict(event, yayin_zamani=(now - timedelta(days=30)).isoformat()),
                ],
            }, "$.piyasa_olaylari[1].yayin_zamani"),
        ):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as temp:
                source = Path(temp) / "piyasa.json"
                output = Path(temp) / "sonuc.json"
                source.write_text(json.dumps(dict(records, veri_turu="canli")), encoding="utf-8")
                command = [
                    sys.executable, str(ROOT / "src/ajan2_analiz.py"), "dogrula",
                    "--piyasa", str(source), "--cikti", str(output),
                ]
                result = subprocess.run(command, capture_output=True)
                self.assertEqual(result.returncode, 2, result.stderr)
                red = json.loads(output.read_text(encoding="utf-8"))
                self.assertEqual(red["durum"], "red")
                self.assertEqual(red["hedef_ajan"], "ajan1")
                self.assertEqual(red["sorunlu_alanlar"], [path])
                self.assertIn("7", red["gerekce"])

                demo = subprocess.run(command + ["--azami-yas-gun", "45"], capture_output=True)
                self.assertEqual(demo.returncode, 0, demo.stderr)
                self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["durum"], "onay")
