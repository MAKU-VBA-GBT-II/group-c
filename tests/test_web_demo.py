import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

from src.web_demo import Demo


class WebDemoTest(unittest.TestCase):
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
                demo.izin_ver(izin["sira"], True)
                with self.assertRaises(ValueError):
                    demo.izin_ver(izin["sira"], True)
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
