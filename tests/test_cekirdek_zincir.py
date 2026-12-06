import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from src.cekirdek import AcpOturumu, acp_calistir, olay_yaz
from src.cekirdek_zincir import analiz_dogrula, dosya_arac_baglantisi, piyasa_dogrula, zinciri_calistir, zarf_dogrula


class ZincirTest(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.kok = Path(klasor.name)
        self.cagrilar = []
        self.ekran = []
        self.olay = {
            "olay_turu": "faiz_karari", "yayin_zamani": "2026-12-03T10:00:00+03:00",
            "aciklama": "Çevrimdışı birim testi", "kaynak": "https://www.ecb.europa.eu/test",
        }
        self.piyasa = {"veri_turu": "canli", "kurlar": [], "piyasa_olaylari": [self.olay]}
        self.analiz = {"veri_turu": "canli", "islemler": [{
            "islem_id": "1", "islem_zamani": "2026-12-03T15:00:00+03:00", "doviz_cinsi": "EUR",
            "tutar_try": {"deger": 20, "kaynak": "data/banka-islemleri.csv",
                          "uretim_zamani": "2026-12-03T15:00:00+03:00"},
            "referans_kur": None, "eslesen_olaylar": [self.olay],
            "analiz_sonucu": "yetersiz_veri", "gerekce": "Çevrimdışı birim testi",
        }]}
        self.onay = {"durum": "onay", "hedef_ajan": "ajan2", "gerekce": "Onaylandı",
                     "sorunlu_alanlar": []}
        self.red1 = {"durum": "red", "hedef_ajan": "ajan1", "gerekce": "Piyasa reddedildi",
                     "sorunlu_alanlar": ["$.piyasa_olaylari"]}
        self.red2 = {"durum": "red", "hedef_ajan": "ajan2", "gerekce": "Analiz reddedildi",
                     "sorunlu_alanlar": ["$.islemler"]}

    def calistir(self, yanitlar):
        yanitlar = iter(yanitlar)

        def yapay_ajan(istem, kayit, rol, tur):
            self.cagrilar.append((rol, tur, istem))
            yanit = next(yanitlar)
            if isinstance(yanit, tuple):
                return yanit
            if yanit is not None:
                yol = re.search(r"--(?:cikti|yanit) (runs/\S+)", istem)[1]
                (self.kok / yol).write_text(json.dumps(yanit), encoding="utf-8")
            if yanit == self.onay:
                yol = re.search(r"--rapor (runs/\S+)", istem)[1]
                (self.kok / yol).write_text(json.dumps(self.analiz), encoding="utf-8")
            komut = next(satir for satir in istem.splitlines() if satir.startswith("python "))
            return "end_turn", False, {f"{rol}-{tur}-arac": komut}

        sonuc = zinciri_calistir(self.kok, "İş", yapay_ajan, olay_yaz, self.ekran.append)
        kayit = next(self.kok.glob("runs/*/oturum.jsonl"))
        olaylar = [json.loads(line) for line in kayit.read_text(encoding="utf-8").splitlines()]
        return sonuc, olaylar

    def test_basarili_aktarim_ve_rapor(self):
        kod, olaylar = self.calistir([self.piyasa, self.analiz, self.onay])
        self.assertEqual(kod, 0)
        self.assertEqual([c[0] for c in self.cagrilar], ["ajan1", "ajan2", "ajan3"])
        topla = re.search(
            r"^python src/ajan1_topla\.py --kaynak tcmb --tarayici msedge --cikti (runs/\S+/ajan1-t0\.json)$",
            self.cagrilar[0][2], re.MULTILINE,
        )
        self.assertIsNotNone(topla)
        self.assertIn(f"--piyasa {topla[1]}", self.cagrilar[1][2])
        self.assertIn("ajan2-t0.json", self.cagrilar[2][2])
        self.assertTrue(all(o["zaman"].endswith("+00:00") for o in olaylar))
        giris = [o for o in olaylar if o["olay"] == "ajan_basladi"]
        dosyalar = [o for o in olaylar if o["olay"] == "ara_dosya"]
        self.assertEqual(giris[1]["girdi_sha256"], dosyalar[0]["sha256"])
        self.assertEqual(len(dosyalar), 4)
        self.assertEqual([o["arac_id"] for o in dosyalar],
                         ["ajan1-0-arac", "ajan2-0-arac", "ajan3-0-arac", "ajan3-0-arac"])
        self.assertEqual(olaylar[-1]["durum"], "onay")

    def test_iki_hedefe_red_ve_yeniden_calisma(self):
        kod, _ = self.calistir([self.piyasa, self.red1, self.piyasa, self.analiz,
                                self.red2, self.analiz, self.onay])
        self.assertEqual(kod, 0)
        self.assertEqual([c[:2] for c in self.cagrilar], [
            ("ajan1", 0), ("ajan2", 0), ("ajan1", 1), ("ajan2", 1),
            ("ajan3", 1), ("ajan2", 2), ("ajan3", 2)])
        self.assertIn(self.red1["gerekce"], self.cagrilar[2][2])
        self.assertRegex(
            self.cagrilar[2][2],
            r"(?m)^python src/ajan1_topla\.py --kaynak tcmb --tarayici msedge --cikti "
            r"(runs/[^/\s]+)/ajan1-t1\.json --red \1/ajan2-t0\.json$",
        )
        self.assertIn(self.red2["gerekce"], self.cagrilar[5][2])
        self.assertIn("ajan1-t1.json", self.cagrilar[5][2])
        self.assertIn("ajan2-t1.json", self.cagrilar[5][2])
        self.assertIn("ajan2-t2.json", self.cagrilar[6][2])

    def test_ucuncu_redde_durur(self):
        kod, olaylar = self.calistir([self.piyasa, self.red1] * 3)
        self.assertEqual(kod, 2)
        self.assertEqual(len(self.cagrilar), 6)
        self.assertEqual(olaylar[-1]["durum"], "tur_siniri")
        self.assertEqual(olaylar[-1]["gerekce"], self.red1["gerekce"])
        son_zarf = [o for o in olaylar if o["olay"] == "red_zarfi"][-1]
        self.assertEqual(son_zarf["arac_id"], "ajan2-2-arac")

    def test_izin_reddi_sonraki_ajani_baslatmaz(self):
        kod, olaylar = self.calistir([self.piyasa, ("cancelled", True, {})])
        self.assertEqual(kod, 1)
        self.assertEqual(len(self.cagrilar), 2)
        self.assertIn("iznini reddetti", olaylar[-1]["gerekce"])

    def test_izin_almayan_adim_durur(self):
        kod, olaylar = self.calistir([("end_turn", False, {})])
        self.assertEqual(kod, 1)
        self.assertIn("onayı kaydetmedi", olaylar[-1]["gerekce"])

    def test_eksik_dosya_kontrollu_hata(self):
        kod, olaylar = self.calistir([None])
        self.assertEqual(kod, 1)
        self.assertEqual(olaylar[-1]["durum"], "hata")

    def test_gecersiz_cikti_aktarilmaz(self):
        kod, olaylar = self.calistir([{"veri_turu": "canli", "kurlar": []}])
        self.assertEqual(kod, 1)
        self.assertEqual(len(self.cagrilar), 1)
        self.assertIn("$.piyasa_olaylari", olaylar[-1]["gerekce"])

    def test_ayni_zamandaki_olay_ve_yanlis_hedef_reddedilir(self):
        piyasa_dogrula(self.piyasa)
        self.olay["yayin_zamani"] = self.analiz["islemler"][0]["islem_zamani"]
        with self.assertRaisesRegex(ValueError, "eslesen_olaylar"):
            analiz_dogrula(self.analiz, self.piyasa)
        with self.assertRaisesRegex(ValueError, "hedef_ajan"):
            zarf_dogrula(self.red1, "ajan2")

    def test_acp_arac_izi_ve_red_karari_baglamla_kaydedilir(self):
        arac = {"toolCallId": "1", "title": "Analiz", "kind": "execute",
                "rawInput": {"command": "python src/ajan2_analiz.py", "url": "https://www.ecb.europa.eu/"}}
        kayit, ekran = io.StringIO(), io.StringIO()
        oturum = AcpOturumu(SimpleNamespace(stdin=io.StringIO()), kayit, oku=lambda _: "h",
                           ekran=ekran, baglam={"ajan": "ajan2", "tur": 1, "acp_araci": "test"})
        oturum.guncelleme({"sessionUpdate": "tool_call", **arac})
        oturum.gelen_mesaj({"id": 1, "method": "session/request_permission", "params": {
            "toolCall": arac, "options": [{"kind": "reject_once", "optionId": "red"}],
        }})
        olaylar = [json.loads(line) for line in kayit.getvalue().splitlines()]
        self.assertTrue(oturum.izin_reddi)
        self.assertEqual(olaylar[0]["komut"], arac["rawInput"]["command"])
        self.assertEqual(olaylar[0]["sayfa"], arac["rawInput"]["url"])
        self.assertEqual(olaylar[0]["arac_turu"], "execute")
        self.assertTrue(all(o["tur"] == 1 and o["arac_id"] == "1" for o in olaylar))
        self.assertEqual(olaylar[-1]["karar"], "red")
        self.assertEqual(olaylar[-1]["ajan"], "ajan2")
        self.assertEqual(olaylar[-1]["tur"], 1)
        self.assertEqual(olaylar[-1]["acp_araci"], "test")


    def test_yalnizca_onaylanan_betigin_komutu_kabul_edilir(self):
        kayit = io.StringIO()
        oturum = AcpOturumu(SimpleNamespace(stdin=io.StringIO()), kayit, oku=lambda _: "e",
                           ekran=io.StringIO(), baglam={"ajan": "ajan2"})
        arac = {"toolCallId": "1", "title": "Analiz"}
        oturum.guncelleme({
            "sessionUpdate": "tool_call", **arac,
            "rawInput": {"command": ["python.exe", r"src\ajan2_analiz.py"]},
        })
        self.assertFalse(oturum.onaylanan_betik_komutlari("src/ajan2_analiz.py"))
        oturum.gelen_mesaj({"id": 1, "method": "session/request_permission", "params": {
            "toolCall": arac, "options": [{"kind": "allow_once", "optionId": "izin"}],
        }})
        self.assertTrue(oturum.onaylanan_betik_komutlari("src/ajan2_analiz.py"))
        self.assertFalse(oturum.onaylanan_betik_komutlari("src/ajan3_denetim.py"))


    def test_arac_cikis_kodu_yalnizca_sayisal_bildirimden_kaydedilir(self):
        kayit = io.StringIO()
        oturum = AcpOturumu(None, kayit, baglam={"ajan": "ajan2", "tur": 2})
        for ek in (
            {"_meta": {"terminal_exit": {"exit_code": 2}}},
            {"rawOutput": {"exit_code": 0}},
            {"rawOutput": {"exitCode": "2"}, "exitCode": True},
        ):
            oturum.guncelleme({"sessionUpdate": "tool_call_update", "toolCallId": "komut",
                               "status": "failed", **ek})
        olaylar = [json.loads(satir) for satir in kayit.getvalue().splitlines()]
        self.assertEqual([o.get("arac_cikis_kodu") for o in olaylar], [2, 0, None])
        self.assertNotIn("arac_cikis_kodu", olaylar[-1])
        self.assertTrue(all(o["arac_id"] == "komut" and o["tur"] == 2 for o in olaylar))

    def test_belirsiz_veya_farkli_dosya_yolu_eslestirilmez(self):
        yol = "runs/id/ajan2-t2.json"
        komut = f"python src/ajan2_analiz.py --cikti './{yol}'"
        self.assertEqual(dosya_arac_baglantisi(yol, {"a": komut}), {"arac_id": "a"})
        self.assertEqual(dosya_arac_baglantisi(yol, {"a": komut, "b": komut}), {})
        self.assertEqual(dosya_arac_baglantisi(yol, {"a": komut.replace(".json", ".json.bak")}), {})

    def test_end_turn_sonrasi_stderr_kapanis_kaydinda_kalir(self):
        kod = """
import json, sys
for line in sys.stdin:
    request = json.loads(line)
    replies = {
        'initialize': {'protocolVersion': 1},
        'session/new': {'sessionId': 'local-test'},
        'session/prompt': {'stopReason': 'end_turn'},
    }
    if request['method'] == 'session/prompt':
        print('during prompt', file=sys.stderr, flush=True)
    print(json.dumps({'id': request['id'], 'result': replies[request['method']]}), flush=True)
print('after input closed', file=sys.stderr, flush=True)
"""
        kayit = io.StringIO()
        sonuc, red, _ = acp_calistir(sys.executable, ["-B", "-c", kod], None, kayit, "Test")
        olaylar = [json.loads(satir) for satir in kayit.getvalue().splitlines()]
        stderr = {o["asama"]: o["metin"].strip() for o in olaylar if o["olay"] == "adaptor_stderr"}
        self.assertEqual(sonuc, "end_turn")
        self.assertFalse(red)
        self.assertEqual(stderr, {"calisma": "during prompt", "kapanis": "after input closed"})
        self.assertEqual(olaylar[-1]["surec_cikis_kodu"], 0)
        self.assertTrue(olaylar[-1]["normal_kapanis"])

    def test_oturum_yaniti_oncesi_surec_hatasi_kaybolmaz(self):
        kayit = io.StringIO()
        kod = "import sys; sys.stdin.readline(); print('startup failure', file=sys.stderr); sys.exit(7)"
        with self.assertRaisesRegex(RuntimeError, "initialize yanıtından önce"):
            acp_calistir(sys.executable, ["-B", "-c", kod], None, kayit, "Test")
        olaylar = [json.loads(satir) for satir in kayit.getvalue().splitlines()]
        self.assertIn("startup failure", olaylar[0]["metin"])
        self.assertEqual(olaylar[-1]["surec_cikis_kodu"], 7)
        self.assertIsNone(olaylar[-1]["acp_bitis_nedeni"])
        self.assertFalse(olaylar[-1]["normal_kapanis"])
