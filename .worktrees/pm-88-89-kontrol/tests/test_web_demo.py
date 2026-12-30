import json
import os
import shutil
from pathlib import Path
import sys
import tempfile
import time
import unittest

from src.web_demo import Demo


class WebDemoTest(unittest.TestCase):
    def test_panel_ilk_cekirdek_surecine_anahtar_aktarmaz(self):
        adlar = ("OPENAI_API_KEY", "CODEX_API_KEY", "ANTHROPIC_API_KEY",
                 "ANTHROPIC_AUTH_TOKEN", "MISTRAL_API_KEY", "GEMINI_API_KEY",
                 "GOOGLE_API_KEY", "ornek_ApiKey", "ORNEK_ACCESS_TOKEN")
        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin)
            (kok / "src").mkdir()
            (kok / "src/cekirdek.py").write_text(
                "import os\n"
                f"assert not any(k in os.environ for k in {adlar!r})\n"
                "assert os.environ['GRUP_C_WEB'] == '1'\n"
                "assert os.environ['GRUP_C_ACP_TIMEOUT'] == '12'\n", encoding="utf8")
            ortam = {**os.environ, **dict.fromkeys(adlar, "test-kimlik-74"), "GRUP_C_ACP_TIMEOUT": "12"}
            demo = Demo(kok, sys.executable, ortam)
            demo.baslat("codex", False)
            self.bekle(demo, lambda s: s["cikis"] is not None)
            self.assertEqual(demo.cikis, 0)
            self.assertTrue(all(k in ortam for k in adlar))

    def test_yanitsiz_izin_oturumu_kapatir_gec_karar_yeni_istege_gecmez(self):
        depo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin).resolve()
            shutil.copytree(depo / "src", kok / "src", ignore=shutil.ignore_patterns("__pycache__"))
            (kok / "data").mkdir()
            shutil.copy(depo / "data/saml-d-500.csv", kok / "data")
            profil = {"komut": sys.executable,
                      "argumanlar": [str(depo / "tests/sahte_acp.py"), "normal"]}
            (kok / "config.json").write_text(json.dumps({"profiller": {"codex": profil}}),
                                              encoding="utf8")
            ortam = {**os.environ, "GRUP_C_ACP_TIMEOUT": "1.5", "GRUP_C_IZIN_TIMEOUT": "60",
                     "GRUP_C_ACP_KURULUM": "0", "PYTHONUTF8": "1"}
            demo = Demo(kok, sys.executable, ortam)
            try:
                demo.baslat("codex", False)
                eski = self.bekle(demo, lambda s: s["izin"])["izin"]
                son = self.bekle(demo, lambda s: s["cikis"] is not None)
                self.assertEqual(son["cikis"], 1)
                self.assertIsNone(son["izin"])
                olaylar = demo.olaylar()
                self.assertEqual([o["karar"] for o in olaylar if o["olay"] == "izin_karari"],
                                 ["iptal"])
                self.assertTrue(any(o["olay"] == "acp_zaman_asimi" for o in olaylar))
                self.assertTrue(any(o["olay"] == "adaptor_kapandi" and o["zaman_asimi"]
                                    for o in olaylar))
                ortam["GRUP_C_ACP_TIMEOUT"] = "15"
                demo.baslat("codex", False)
                yeni = self.bekle(demo, lambda s: s["izin"])["izin"]
                self.assertEqual(eski["sira"], yeni["sira"])
                self.assertNotEqual(eski["oturum"], yeni["oturum"])
                with self.assertRaises(ValueError):
                    demo.izin_ver(eski["sira"], True, eski["oturum"])
                demo.izin_ver(yeni["sira"], False, yeni["oturum"])
                self.bekle(demo, lambda s: s["cikis"] is not None)
                self.assertEqual([o["karar"] for o in demo.olaylar() if o["olay"] == "izin_karari"],
                                 ["red"])
            finally:
                demo.durdur()

    def test_yeni_oturum_izin_ile_devam_eder_ve_sonucu_gosterir(self):
        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin).resolve()
            (kok / "src").mkdir()
            (kok / "src" / "cekirdek.py").write_text(
                "import json\n"
                "from pathlib import Path\n"
                "p = Path('runs/yeni')\n"
                "p.mkdir(parents=True)\n"
                "f = p / 'oturum.jsonl'\n"
                "f.write_text(json.dumps({'olay':'izin_istegi','komut':'ajan1'})+'\\n', encoding='utf-8')\n"
                "print('Oturum kaydı: ' + str(f), flush=True)\n"
                "assert input() == 'e'\n"
                "(p / 'rapor-t0.json').write_text('{\"islemler\":[]}', encoding='utf-8')\n"
                "with f.open('a', encoding='utf-8') as out:\n"
                "    print(json.dumps({'olay':'zincir_bitti','durum':'onay'}), file=out)\n",
                encoding="utf-8",
            )
            demo = Demo(kok, sys.executable, {**os.environ, "PYTHONUTF8": "1"})
            demo.baslat("codex", False)
            try:
                izin = self.bekle(demo, lambda s: s["izin"])["izin"]
                with self.assertRaises(ValueError):
                    demo.baslat("codex", False)
                with self.assertRaises(ValueError):
                    demo.izin_ver(izin["sira"], False, None)
                demo.izin_ver(izin["sira"], True, izin["oturum"])
                with self.assertRaises(ValueError):
                    demo.izin_ver(izin["sira"], True, izin["oturum"])
                sonuc = self.bekle(demo, lambda s: s["cikis"] is not None)
                self.assertEqual(sonuc["cikis"], 0)
                self.assertEqual(sonuc["dosyalar"]["rapor-t0.json"], {"islemler": []})
                self.assertEqual(sonuc["olaylar"][-1]["durum"], "onay")
            finally:
                if demo.surec.poll() is None:
                    demo.surec.terminate()
                    demo.surec.wait()

    def test_yarim_jsonl_satirini_bekler(self):
        with tempfile.TemporaryDirectory() as dizin:
            kok = Path(dizin)
            demo = Demo(kok, sys.executable, {})
            demo.oturum = kok
            (kok / "oturum.jsonl").write_text(
                json.dumps({"olay": "ajan_basladi"}) + '\n{"olay":', encoding="utf-8")
            self.assertEqual(demo.olaylar(), [{"olay": "ajan_basladi"}])

    def bekle(self, demo, kosul):
        son = time.monotonic() + 15
        while time.monotonic() < son:
            durum = demo.durum()
            if kosul(durum):
                return durum
            if durum["cikis"] not in (None, 0):
                break
            time.sleep(0.025)
        self.fail(f"Demo beklenen duruma geçmedi: {durum}")
