import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock

from baslat import kurulum_ortami
from src.acp_kurulum import codex_girisi
from src.cekirdek_zincir import tam_rapor_dogrula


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
            banka.write_text("islem_id\nA\nB\n", encoding="utf8")
            d = {"onceki_islem_sayisi":0, "islem_esigi_try":"12.50",
                 "gecmis_medyan_try":None, "onceki_kur":None}
            a, b = [dict(islem_id=i, hesaplama_denetimi=d, analiz_sonucu="inceleme_gerekli",
                         denetim_etiketi="aciklanamayan_islem", denetim_gerekcesi="Ek kontrol") for i in "AB"]
            tam_rapor_dogrula(dict(islemler=[a,b], hesaplama_sinirlari=[]), banka)
            for rows in ([a], [a,a], [a,{"islem_id":"B"}],
                         [a,dict(b, denetim_gerekcesi=" ")], [a,dict(b, denetim_etiketi="yetersiz_veri")],
                         [a,dict(b, hesaplama_denetimi=dict(d, onceki_islem_sayisi=3))],
                         [a,dict(b, hesaplama_denetimi=dict(d, onceki_kur={}))],
                         [a,dict(b, hesaplama_denetimi=dict(d, islem_esigi_try="NaN"))]):
                with self.assertRaises(ValueError):
                    tam_rapor_dogrula(dict(islemler=rows, hesaplama_sinirlari=[]), banka)
