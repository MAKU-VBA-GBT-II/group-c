"""CLI ve yerel ACP alt süreci üzerinden zincir regresyonları."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


KOK = Path(__file__).resolve().parents[1]


class AcpUctanUcaTest(unittest.TestCase):
    def kos(self, senaryo="normal", ek=(), izin="e"):
        gecici = tempfile.TemporaryDirectory(prefix="Grup C ACP ")
        self.addCleanup(gecici.cleanup)
        kok = Path(gecici.name)
        shutil.copytree(KOK / "src", kok / "src", ignore=shutil.ignore_patterns("__pycache__"))
        (kok / "data").mkdir()
        shutil.copy(KOK / "data/saml-d-500.csv", kok / "data")
        ayar = kok / "ayar.json"
        ayar.write_text(json.dumps({
            "komut": sys.executable,
            "argumanlar": ["-B", str(KOK / "tests" / "sahte_acp.py"), senaryo],
        }), encoding="utf-8")
        sonuc = subprocess.run(
            [sys.executable, "-B", "src/cekirdek.py", "--ayar", str(ayar), "--zincir",
             "--gorev", "Çevrimdışı ACP doğrulaması", *ek],
            cwd=kok, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "ascii"},
            input=(izin + "\n") * 6, capture_output=True, encoding="utf-8", timeout=60,
        )
        kayit = next(kok.glob("runs/*/oturum.jsonl"))
        olaylar = [json.loads(satir) for satir in kayit.read_text(encoding="utf-8").splitlines()]
        return sonuc, olaylar, kayit.parent

    def dogrula(self, sonuc, olaylar, kod, roller):
        self.assertEqual(sonuc.returncode, kod, sonuc.stdout + sonuc.stderr)
        self.assertEqual([(o["ajan"], o["tur"]) for o in olaylar if o["olay"] == "ajan_basladi"], roller)
        for ad in ("initialize", "session/new", "session/prompt", "izin_karari", "adaptor_kapandi"):
            self.assertEqual(sum(o["olay"] == ad for o in olaylar), len(roller))
        self.assertTrue(all(o["adaptor"] == "sahte-acp" for o in olaylar if o["olay"] == "initialize"))
        self.assertTrue(all(o["surec_cikis_kodu"] == 0 and not o["zaman_asimi"] for o in olaylar
                            if o["olay"] == "adaptor_kapandi"))

    def test_normal_zincir(self):
        sonuc, olaylar, oturum = self.kos()
        self.assertEqual(olaylar[0]["mod"],"yerel_test")
        self.dogrula(sonuc, olaylar, 0, [("ajan1", 0), ("ajan2", 0), ("ajan3", 0)])
        self.assertIn("Çevrimdışı adım tamamlandı.", sonuc.stdout)
        self.assertEqual(olaylar[-1]["durum"], "onay")
        self.assertEqual(len(json.loads((oturum / "rapor-t0.json").read_bytes())["islemler"]), 500)
        satirlar = json.loads((oturum / "ajan2-t0.json").read_bytes())["islemler"]
        self.assertEqual({s["analiz_sonucu"] for s in satirlar},
                         {"inceleme_gerekli", "piyasa_ile_uyumlu"})
        self.assertTrue(any(o.get("tam_hesaplama_denetimi") for o in olaylar))
        self.assertTrue(all("arac_id" in o for o in olaylar if o["olay"] == "ara_dosya"))

    def test_ayri_esikler_ve_ayni_tutar(self):
        ayar = {"usd": "25000", "eur": "26000", "ekler": "USD 25000\nEUR 25000"}
        sonuc, olaylar, oturum = self.kos(ek=("--senaryo", json.dumps(ayar)))
        self.dogrula(sonuc, olaylar, 0, [("ajan1", 0), ("ajan2", 0), ("ajan3", 0)])
        rapor = json.loads((oturum / "rapor-t0.json").read_bytes())
        rows = {r["islem_id"]: r for r in rapor["islemler"]}
        self.assertEqual(rows["EK-1"]["analiz_sonucu"], "inceleme_gerekli")
        self.assertEqual(rows["EK-2"]["analiz_sonucu"], "piyasa_ile_uyumlu")
        self.assertTrue(all(r["hesaplama_denetimi"]["onceki_kur"] for r in rows.values()))
        self.assertTrue(all("tutar_try" not in r and "doviz_tutari" in r for r in rows.values()))

    def test_ozel_esikler_ve_ek_islem(self):
        ayar = {"usd": "900000", "carpan": "4", "oran": "1.5", "ekler": "USD 2500000.25"}
        sonuc, olaylar, oturum = self.kos(ek=("--senaryo", json.dumps(ayar)))
        self.dogrula(sonuc, olaylar, 0, [("ajan1", 0), ("ajan2", 0), ("ajan3", 0)])
        satirlar = json.loads((oturum / "ajan2-t0.json").read_bytes())["islemler"]
        self.assertEqual(len(satirlar), 501)
        rapor = json.loads((oturum / "rapor-t0.json").read_bytes())
        self.assertEqual(rapor["hesaplama_sinirlari"], [])
        self.assertEqual(len(rapor["islemler"]), 501)
        self.assertTrue(all(i["hesaplama_denetimi"] for i in rapor["islemler"]))
        self.assertEqual([s["doviz_tutari"]["deger"] for s in satirlar
                          if s["islem_id"] == "EK-1" and s["analiz_sonucu"] == "inceleme_gerekli"], [2500000.25])
        self.assertEqual(olaylar[-1]["durum"], "onay")

    def test_kontrollu_geri_gonderme(self):
        sonuc, olaylar, oturum = self.kos(ek=("--denetim-red-demosu",))
        self.dogrula(sonuc, olaylar, 0, [
            ("ajan1", 0), ("ajan2", 0), ("ajan3", 0), ("ajan2", 1), ("ajan3", 1),
        ])
        red = [o for o in olaylar if o["olay"] == "red_zarfi"]
        self.assertEqual([(o["hedef_ajan"], o["sorunlu_alanlar"]) for o in red],
                         [("ajan2", ["$.islemler[0].analiz_sonucu"])])
        banka_hashleri = {o["banka_sha256"] for o in olaylar if o["olay"] == "ajan_basladi" and o["banka"]}
        self.assertEqual(len(banka_hashleri), 1)
        self.assertTrue((oturum / "rapor-t1.json").is_file())

    def test_ust_sinir(self):
        sonuc, olaylar, oturum = self.kos(senaryo="sinir")
        self.dogrula(sonuc, olaylar, 2, [(rol, tur) for tur in range(3) for rol in ("ajan1", "ajan2")])
        self.assertEqual([(o["tur"], o["hedef_ajan"]) for o in olaylar if o["olay"] == "red_zarfi"],
                         [(0, "ajan1"), (1, "ajan1"), (2, "ajan1")])
        self.assertEqual(olaylar[-1]["durum"], "tur_siniri")
        self.assertEqual(list(oturum.glob("rapor-*.json")), [])

    def test_izin_reddi(self):
        sonuc, olaylar, oturum = self.kos(izin="h")
        self.dogrula(sonuc, olaylar, 1, [("ajan1", 0)])
        self.assertEqual(next(o["karar"] for o in olaylar if o["olay"] == "izin_karari"), "red")
        self.assertFalse((oturum / "ajan1-t0.json").exists())
