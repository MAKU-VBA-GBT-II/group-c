import json
import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock

from baslat import kurulum_ortami
from src.acp_kurulum import codex_girisi
from src.cekirdek_zincir import tam_rapor_dogrula


class GecmisTest(unittest.TestCase):
    def setUp(self):
        klasor = Path(__file__).resolve().parents[1] / "runs/20261223T105327944926Z-0f3d4cf6"
        self.banka = klasor / "sentetik-demo-banka-t0.csv"
        self.rapor = json.loads((klasor / "rapor-t0.json").read_bytes())
        self.hesap = next(s["hesaplama_denetimi"] for s in self.rapor["islemler"]
                          if s["hesaplama_denetimi"]["onceki_islem_sayisi"] >= 3)

    def test_yanlis_gecmis_sayisi(self):
        self.hesap["onceki_islem_sayisi"] += 1
        with self.assertRaisesRegex(ValueError, "onceki_islem_sayisi"):
            tam_rapor_dogrula(self.rapor, self.banka)

    def test_kursuz_esik_sinyali(self):
        self.assertIsNone(self.hesap["onceki_kur"])
        self.hesap["kur_degisimi_esige_ulasti"] = True
        with self.assertRaisesRegex(ValueError, "kur_degisimi_esige_ulasti"):
            tam_rapor_dogrula(self.rapor, self.banka)

    def test_cok_kucuk_negatif_medyan(self):
        self.hesap["gecmis_medyan_try"] = "-1e-500"
        with self.assertRaisesRegex(ValueError, "gecmis_medyan_try"):
            tam_rapor_dogrula(self.rapor, self.banka)

    def test_yanlis_pozitif_medyan(self):
        self.hesap["gecmis_medyan_try"] = "0.00001"
        with self.assertRaisesRegex(ValueError, "gecmis_medyan_try"):
            tam_rapor_dogrula(self.rapor, self.banka)


class FinalKontrol(unittest.TestCase):
    def test_kurulum_anahtarlari_aktarmaz(self):
        with patch.dict(os.environ, {"ANTHROPIC_AUTH_TOKEN":"test", "OPENAI_API_KEY":"test",
                                     "MISTRAL_API_KEY":"test", "PATH":"koru"}, clear=True):
            ortam = kurulum_ortami()
            self.assertEqual(ortam["PATH"], "koru")
            self.assertEqual(ortam["PYTHONUTF8"], "1")
            self.assertNotIn("test", ortam.values())

    @patch("src.acp_kurulum.npm_komutu", return_value=["codex"])
    @patch("src.acp_kurulum.subprocess.run")
    def test_web_girisi_izin_kanalini_okumaz(self, run, npm):
        run.return_value = Mock(returncode=1)
        codex_girisi(None, {"GRUP_C_WEB":"1"})
        self.assertEqual(run.call_args.args[0], ["codex", "login"])
        for kanal in ("stdin", "stdout", "stderr"):
            self.assertEqual(run.call_args.kwargs[kanal], subprocess.DEVNULL)
        run.reset_mock()
        run.return_value.returncode = 0
        codex_girisi(None, {"GRUP_C_WEB":"1"})
        self.assertEqual(run.call_count, 1)

    def test_eksik_denetim_ve_kapsam_reddedilir(self):
        with TemporaryDirectory() as tmp:
            banka = Path(tmp) / "b.csv"
            banka.write_text("islem_id,musteri_id,tarih,islem_saati,islem_tutari_try\n"
                             "B,M1,2026-12-22,11:00:00,20\n"
                             "A,M1,2026-12-22,11:00:00,10\n", encoding="utf8")
            d = {"onceki_islem_sayisi":0, "islem_esigi_try":"12.50",
                 "gecmis_medyan_try":None, "onceki_kur":None, "mutlak_kur_degisim_orani":None,
                 "kur_degisim_durumu":"Önceki kur yok."}
            a, b = [dict(islem_id=i, hesaplama_denetimi=d, referans_kur=None, analiz_sonucu="inceleme_gerekli",
                         denetim_etiketi="aciklanamayan_islem", denetim_gerekcesi="Ek kontrol") for i in "AB"]
            tam_rapor_dogrula(dict(islemler=[a,b], hesaplama_sinirlari=[]), banka)
            kur = dict(deger=50, kaynak="örnek", uretim_zamani="2026-12-21T15:30:00+03:00")
            hesap = dict(onceki_islem_sayisi=0, gecmis_medyan_try=None, islem_esigi_try="12.50",
                         onceki_kur=kur, mutlak_kur_degisim_orani="0.02", kur_degisimi_esige_ulasti=True)
            yeni = dict(b, referans_kur=dict(kur, deger=51, uretim_zamani="2026-12-22T15:30:00+03:00"),
                        hesaplama_denetimi=hesap)
            tam_rapor_dogrula(dict(islemler=[a,yeni], hesaplama_sinirlari=[]), banka)
            for rows in ([a], [a,a], [a,{"islem_id":"B"}],
                         [a,dict(b, denetim_gerekcesi=" ")], [a,dict(b, denetim_etiketi="yetersiz_veri")],
                         [a,dict(b, hesaplama_denetimi=dict(d, onceki_islem_sayisi=3))],
                         [a,dict(b, hesaplama_denetimi=dict(d, onceki_kur={}))],
                         [a,dict(b, hesaplama_denetimi=dict(d, kur_degisim_durumu=""))],
                         [a,dict(b, hesaplama_denetimi=dict(d, mutlak_kur_degisim_orani="0"))],
                         [a,dict(yeni, hesaplama_denetimi=dict(hesap, kur_degisimi_esige_ulasti=None))],
                         [a,dict(b, hesaplama_denetimi=dict(d, islem_esigi_try="NaN"))]):
                with self.assertRaises(ValueError):
                    tam_rapor_dogrula(dict(islemler=rows, hesaplama_sinirlari=[]), banka)
