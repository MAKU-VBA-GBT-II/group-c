import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import baslat
from src.cekirdek import AcpOturumu, KOK, ayarlari_oku
from src.cekirdek_zincir import banka_uret
from src.senaryo import senaryo
from src.web_demo import Demo


class SenaryoTest(unittest.TestCase):
    def test_kurus(self):
        kur = {"deger": 55.053, "uretim_zamani": "2026-12-03T15:30:00+03:00",
               "kaynak": "https://www.tcmb.gov.tr/kurlar/202612/03122026.xml"}
        with tempfile.TemporaryDirectory() as dizin:
            yol = Path(dizin) / "test.csv"
            banka_uret(yol, {"kurlar": [{"tarih": "2026-12-03", "doviz_cinsi": "EUR",
                                         "alis_kuru_try": kur}]})
            with yol.open(encoding="utf-8") as f:
                self.assertEqual(next(csv.DictReader(f))["islem_tutari_try"], "5505.30")

    def test_gecersiz(self):
        for veri in ({"oran": "NaN"}, {"carpan": 0}, {"ekler": "USD 1.333"}, {"ekler": "GBP 5"}):
            with self.assertRaises(ValueError):
                senaryo(veri)

    def test_anahtarlar(self):
        adlar = "OPENAI_API_KEY CODEX_API_KEY ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN MISTRAL_API_KEY GEMINI_API_KEY GOOGLE_API_KEY"
        with patch.dict(os.environ, dict.fromkeys(adlar.split(), "test")):
            _, ortam = ayarlari_oku(KOK / "config.json")
            self.assertFalse(set(adlar.split()).intersection(ortam))

    def test_sessiz_adaptor(self):
        kayit = io.StringIO()
        with subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
            oturum = AcpOturumu(p, kayit, ortam={"GRUP_C_ACP_TIMEOUT": "0.2"})
            with self.assertRaises(TimeoutError):
                oturum.istek("session/prompt", {})
            self.assertIsNotNone(p.poll())
            self.assertEqual(json.loads(kayit.getvalue())["olay"], "acp_zaman_asimi")

    def test_panel_girissiz_acilir(self):
        with (patch.object(sys, "argv", ["baslat.py"]), patch.object(baslat, "hazirla"),
              patch("src.web_demo.sun") as sun, patch("src.acp_kurulum.codex_girisi") as giris):
            self.assertEqual(baslat.main(), 0)
            sun.assert_called_once()
            giris.assert_not_called()

    def test_durdur(self):
        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin)
            (kok / "src").mkdir()
            (kok / "src/cekirdek.py").write_text("import time; time.sleep(30)", encoding="utf8")
            demo = Demo(kok, sys.executable, os.environ.copy())
            demo.baslat("vibe", False, "Özel görev", {"carpan": "4"})
            self.assertIn("--gorev=Özel görev", demo.surec.args)
            demo.durdur()
            self.assertNotEqual(demo.surec.wait(timeout=5), 0)
