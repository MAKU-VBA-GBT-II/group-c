import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import baslat
from src.cekirdek import AcpOturumu, KOK, ayarlari_oku

from src.senaryo import senaryo
from src.web_demo import Demo


class SenaryoTest(unittest.TestCase):
    def test_iki_esik(self):
        args, extra = senaryo({"usd": "100", "eur": "220.45", "ekler": "EUR 50.30"})
        self.assertEqual(dict(args)["--usd-esigi"], "100")
        self.assertEqual(dict(args)["--eur-esigi"], "220.45")
        self.assertEqual(extra, [("EUR", "50.30")])
        with self.assertRaises(ValueError):
            senaryo({"tutar": 500000})

    def test_gecersiz(self):
        for veri in ({"oran": "NaN"}, {"carpan": 0}, {"ekler": "USD 1.333"}, {"ekler": "GBP 5"}):
            with self.assertRaises(ValueError):
                senaryo(veri)

    def test_anahtarlar(self):
        adlar = "OPENAI_API_KEY CODEX_API_KEY ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN MISTRAL_API_KEY GEMINI_API_KEY GOOGLE_API_KEY"
        with patch.dict(os.environ, dict.fromkeys(adlar.split(), "test")):
            _, ortam = ayarlari_oku(KOK / "config.json")
            self.assertFalse(set(adlar.split()).intersection(ortam))

    def test_alt_surec_anahtarlari_almaz(self):
        adlar = ("OPENAI_ADMIN_KEY", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                 "AZURE_BEARER_TOKEN", "OPENAI_API_KEY", "ANTHROPIC_AUTH_TOKEN")
        with tempfile.TemporaryDirectory() as dizin:
            yol = Path(dizin) / "config.json"
            yol.write_text(json.dumps({"komut": sys.executable, "ortam": {
                "MISTRAL_API_KEY": "test", "GRUP_C_ACP_TIMEOUT": "12"
            }}), encoding="utf-8")
            with patch.dict(os.environ, dict.fromkeys(adlar, "test")):
                _, ortam = ayarlari_oku(yol)
            kod = ("import os, sys; "
                   "sys.exit(int(any(k in os.environ for k in sys.argv[1:]) "
                   "or os.getenv('GRUP_C_ACP_TIMEOUT') != '12'))")
            subprocess.run([sys.executable, "-c", kod, *adlar, "MISTRAL_API_KEY"],
                           env=ortam, timeout=10, check=True)

    def test_sessiz_adaptor(self):
        kayit = io.StringIO()
        with subprocess.Popen([sys.executable, "-c", "import time;time.sleep(30)"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
            oturum = AcpOturumu(p, kayit, ortam={"GRUP_C_ACP_TIMEOUT": "0.2"})
            with self.assertRaises(TimeoutError):
                oturum.istek("session/prompt", {})
            self.assertIsNotNone(p.poll())
            self.assertTrue(oturum.zaman_asimi)
            olay = json.loads(kayit.getvalue())
            self.assertEqual(olay["olay"], "acp_zaman_asimi")
            self.assertEqual(olay["metot"], "session/prompt")
            self.assertEqual(olay["saniye"], 0.2)

    def test_panel_girissiz_acilir(self):
        with (patch.object(sys, "argv", ["baslat.py"]), patch.object(baslat, "hazirla"),
              patch.object(baslat, "python_calistir", return_value=subprocess.CompletedProcess([], 0)) as run,
              patch("src.acp_kurulum.codex_girisi") as giris):
            self.assertEqual(baslat.main(), 0)
            self.assertEqual(Path(run.call_args.args[2]).name, "server.py")
            giris.assert_not_called()
        with (patch.object(sys, "argv", ["baslat.py", "--eski-panel"]), patch.object(baslat, "hazirla"),
              patch("src.web_demo.sun") as sun):
            self.assertEqual(baslat.main(), 0)
            sun.assert_called_once()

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

    @unittest.skipUnless(os.name == "nt", "Windows süreç grubu")
    def test_windows_alt_sureci_durdur_ve_yeniden_baslat(self):
        def bekle(kosul):
            son = time.monotonic() + 5
            while not kosul() and time.monotonic() < son:
                time.sleep(0.02)
            self.assertTrue(kosul())

        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin)
            (kok / "src").mkdir()
            (kok / "src/cekirdek.py").write_text(
                "import subprocess, sys\n"
                "subprocess.run([sys.executable, '-u', '-c', "
                "\"import time; print('hazir'); time.sleep(12)\"])\n", encoding="utf8")
            demo = Demo(kok, sys.executable, os.environ.copy())
            for tur in (1, 2):
                demo.baslat("vibe", False)
                try:
                    bekle(lambda: "hazir" in demo.mesajlar)
                finally:
                    demo.durdur()
                # Alt süreç stdout'u açık tuttuğu sürece okuyucu bitmez.
                bekle(lambda: demo.sayac["iptal"] == tur)
                self.assertIsNone(demo.grup)
                self.assertNotEqual(demo.cikis, 0)
