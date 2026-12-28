import io
import csv
import hashlib
import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from statistics import median
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from src.cekirdek import AcpOturumu, acp_calistir, olay_yaz
from src.cekirdek_zincir import banka_uret, analiz_dogrula, dosya_arac_baglantisi, piyasa_dogrula, zinciri_calistir, zarf_dogrula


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
        self.kur = {"deger": 40, "kaynak": "https://www.tcmb.gov.tr/kurlar/202612/03122026.xml",
                    "uretim_zamani": "2026-12-03T14:30:00+03:00"}
        self.bulten = {"tarih": "2026-12-03", "doviz_cinsi": "EUR", "alis_kuru_try": self.kur}
        self.piyasa = {"veri_turu": "canli", "kurlar": [self.bulten], "piyasa_olaylari": [self.olay]}
        self.analiz = {"veri_turu": "canli", "islemler": [{
            "islem_id": "1", "islem_zamani": "2026-12-03T15:00:00+03:00", "doviz_cinsi": "EUR",
            "doviz_tutari": {"deger": 20, "kaynak": "data/banka-islemleri.csv",
                          "uretim_zamani": "2026-12-03T15:00:00+03:00"},
            "referans_kur": self.kur, "eslesen_olaylar": [self.olay],
            "analiz_sonucu": "piyasa_ile_uyumlu", "gerekce": "Çevrimdışı birim testi",
        }]}
        self.onay = {"durum": "onay", "hedef_ajan": "ajan2", "gerekce": "Onaylandı",
                     "sorunlu_alanlar": []}
        self.red1 = {"durum": "red", "hedef_ajan": "ajan1", "gerekce": "Piyasa reddedildi",
                     "sorunlu_alanlar": ["$.piyasa_olaylari"]}
        self.red2 = {"durum": "red", "hedef_ajan": "ajan2", "gerekce": "Analiz reddedildi",
                     "sorunlu_alanlar": ["$.islemler"]}

    def calistir(self, yanitlar, *, red_demosu=False, banka_degistir=False, tam_denetim=False,
                 piyasa_degistir=False, komutu_degistir=None, eksik_alan=None, null_yap=False):
        yanitlar = iter(yanitlar)
        gecmisler = {}

        def yapay_ajan(istem, kayit, rol, tur):
            self.cagrilar.append((rol, tur, istem))
            yanit = next(yanitlar)
            if isinstance(yanit, tuple):
                return yanit
            if rol == "ajan2":
                banka = re.search(r"--banka (runs/\S+)", istem)[1]
                self.analiz["islemler"][0]["doviz_tutari"]["kaynak"] = banka
                if tam_denetim:
                    with (self.kok / banka).open(encoding="utf-8") as dosya:
                        satirlar = list(csv.DictReader(dosya))
                    self.analiz["islemler"] = [
                        dict(self.analiz["islemler"][0], islem_id=r["islem_id"]) for r in satirlar]
                    for r in satirlar:
                        gecmisler[r["islem_id"]] = [
                            Decimal(s["doviz_tutari"]) for s in satirlar
                            if s["musteri_id"] == r["musteri_id"] and
                            (s["tarih"], s["islem_saati"]) < (r["tarih"], r["islem_saati"])]
                if banka_degistir:
                    with (self.kok / banka).open("a", encoding="utf-8") as dosya:
                        dosya.write("\n")
            if yanit is not None:
                yol = re.search(r"--(?:cikti|yanit) (runs/\S+)", istem)[1]
                (self.kok / yol).write_text(json.dumps(yanit), encoding="utf-8")
            if yanit == self.onay:
                yol = re.search(r"--rapor (runs/\S+)", istem)[1]
                rapor = dict(self.analiz, hesaplama_sinirlari=[], islemler=[
                    dict(r, denetim_etiketi="piyasa_ile_uyumlu", denetim_gerekcesi="Doğrulandı",
                         hesaplama_denetimi={"onceki_islem_sayisi": 0, "islem_esigi": "500000",
                                             "gecmis_medyan": None, "onceki_kur": None,
                                             "mutlak_kur_degisim_orani": None,
                                             "kur_degisim_durumu": "Önceki kur yok."})
                    for r in self.analiz["islemler"]])
                if tam_denetim:
                    for satir in rapor["islemler"]:
                        onceki = gecmisler[satir["islem_id"]]
                        hesap = satir["hesaplama_denetimi"]
                        hesap["onceki_islem_sayisi"] = len(onceki)
                        if len(onceki) >= 3:
                            hesap["gecmis_medyan"] = str(median(onceki))
                if eksik_alan:
                    satir = rapor["islemler"][0]
                    if eksik_alan not in satir:
                        satir = satir["hesaplama_denetimi"]
                    if null_yap:
                        satir[eksik_alan] = None
                    else:
                        del satir[eksik_alan]
                (self.kok / yol).write_text(json.dumps(rapor), encoding="utf-8")
            komut = next(satir for satir in istem.splitlines() if satir.startswith("python "))
            if rol == "ajan3" and piyasa_degistir:
                piyasa = re.search(r"--piyasa (runs/\S+)", istem)[1]
                with (self.kok / piyasa).open("a", encoding="utf-8") as dosya:
                    dosya.write("\n")
            if rol == "ajan3" and komutu_degistir:
                komut = komutu_degistir(komut)
            return "end_turn", False, {f"{rol}-{tur}-arac": komut}

        sonuc = zinciri_calistir(self.kok, "İş", yapay_ajan, olay_yaz, self.ekran.append,
                                 denetim_red_demosu=red_demosu, tam_denetim=tam_denetim)
        kayit = next(self.kok.glob("runs/*/oturum.jsonl"))
        olaylar = [json.loads(line) for line in kayit.read_text(encoding="utf-8").splitlines()]
        return sonuc, olaylar

    def test_kur_degisimi_banka_tutarini_degistirmez(self):
        ilk, ikinci = self.kok / "ilk.csv", self.kok / "ikinci.csv"
        banka_uret(ilk, self.piyasa, [("EUR", "415.25")])
        self.kur["deger"] *= 1.2
        banka_uret(ikinci, self.piyasa, [("EUR", "415.25")])
        self.assertEqual(ilk.read_bytes(), ikinci.read_bytes())
        with ilk.open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertNotIn("islem_tutari_try", rows[0])
        self.assertEqual(rows[-1]["doviz_tutari"], "415.25")

    def test_saml_tam_denetim(self):
        self.piyasa["veri_turu"] = "ornek"
        self.piyasa["kurlar"].append(dict(self.bulten, doviz_cinsi="USD",
                                           alis_kuru_try=dict(self.kur, deger=35.1234)))
        piyasa = self.kok / "piyasa.json"
        piyasa.write_text(json.dumps(self.piyasa), encoding="utf-8")
        banka = self.kok / "banka.csv"
        banka_uret(banka, self.piyasa)
        with banka.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 500)
        self.assertEqual(len({r["islem_id"] for r in rows}), 500)
        self.assertEqual(len({r["musteri_id"] for r in rows}), 161)
        self.assertEqual(sum(r["doviz_cinsi"] == "USD" for r in rows), 250)
        for row in rows:
            self.assertGreater(Decimal(row["doviz_tutari"]), 0)
        analiz = self.kok / "analiz.json"
        rapor = self.kok / "rapor.json"
        src = Path(__file__).resolve().parents[1] / "src"
        ortak = ["--piyasa", piyasa, "--banka", banka, "--usd-esigi", "20981.53", "--eur-esigi", "22103.20",
                 "--medyan-carpani", "3", "--kur-degisim-orani", "0.02"]
        subprocess.run([sys.executable, src / "ajan2_analiz.py", "analiz",
                        "--cikti", analiz, *ortak], check=True)
        islemler = json.loads(analiz.read_text(encoding="utf-8"))["islemler"]
        self.assertEqual({r["analiz_sonucu"] for r in islemler},
                         {"inceleme_gerekli", "piyasa_ile_uyumlu"})
        self.assertTrue(any("müşteri geçmişine" in r["gerekce"] for r in islemler))
        subprocess.run([sys.executable, src / "ajan3_denetim.py", "--girdi", analiz,
                        "--yanit", self.kok / "yanit.json", "--rapor", rapor,
                        "--tam-csv", *ortak], check=True)
        sonuc = json.loads(rapor.read_text(encoding="utf-8"))
        self.assertEqual(len(sonuc["islemler"]), 500)
        self.assertEqual(sonuc["hesaplama_sinirlari"], ["500 işlemde kur değişimi hesaplanamadı."])

    def eksik_raporu_sina(self, alan, null_yap=False):
        kod, olaylar = self.calistir([self.piyasa, self.analiz, self.onay],
                                     tam_denetim=True, eksik_alan=alan, null_yap=null_yap)
        self.assertEqual(kod, 1)
        self.assertEqual(olaylar[-1]["olay"], "zincir_bitti")
        self.assertEqual(olaylar[-1]["durum"], "hata")
        self.assertIn(alan, olaylar[-1]["gerekce"])

    def test_eksik_denetim_gerekcesi(self):
        self.eksik_raporu_sina("denetim_gerekcesi")

    def test_eksik_denetim_etiketi(self):
        self.eksik_raporu_sina("denetim_etiketi")

    def test_eksik_gecmis_medyan(self):
        self.eksik_raporu_sina("gecmis_medyan")

    def test_eksik_onceki_kur(self):
        self.eksik_raporu_sina("onceki_kur")

    def test_null_denetim_gerekcesi(self):
        self.eksik_raporu_sina("denetim_gerekcesi", null_yap=True)

    def test_null_denetim_etiketi(self):
        self.eksik_raporu_sina("denetim_etiketi", null_yap=True)

    def test_gerekcesiz_null_onceki_kur(self):
        self.eksik_raporu_sina("kur_degisim_durumu")

    def test_tam_denetim_ozgun_piyasa_ve_ayni_esikleri_kullanir(self):
        kod, olaylar = self.calistir([self.piyasa, self.analiz, self.onay], tam_denetim=True)
        self.assertEqual(kod, 0, self.ekran)
        _, analiz, denetim = [o for o in olaylar if o["olay"] == "ajan_basladi"]
        self.assertEqual(denetim["piyasa"], analiz["girdi"])
        self.assertEqual(denetim["piyasa_sha256"], analiz["girdi_sha256"])
        self.assertIn("--tam-csv", self.cagrilar[2][2])
        for secenek in ("--usd-esigi 20981.53", "--eur-esigi 22103.20", "--medyan-carpani 3",
                        "--kur-degisim-orani 0.02", "--azami-yas-gun 7"):
            self.assertIn(secenek, self.cagrilar[1][2])
            self.assertIn(secenek, self.cagrilar[2][2])

    def test_tam_denetim_izinli_komuttaki_farkli_esigi_reddeder(self):
        kod, olaylar = self.calistir(
            [self.piyasa, self.analiz, self.onay], tam_denetim=True,
            komutu_degistir=lambda komut: komut.replace("--kur-degisim-orani 0.02", "--kur-degisim-orani 0.03"),
        )
        self.assertEqual(kod, 1)
        self.assertIn("zorunlu seçenekler", olaylar[-1]["gerekce"])

    def test_tam_denetim_tam_csv_secenegi_eksikse_durur(self):
        kod, olaylar = self.calistir(
            [self.piyasa, self.analiz, self.onay], tam_denetim=True,
            komutu_degistir=lambda komut: komut.removesuffix(" --tam-csv"),
        )
        self.assertEqual(kod, 1)
        self.assertIn("zorunlu seçenekler", olaylar[-1]["gerekce"])

    def test_tam_denetim_piyasa_dosyasi_degistiginde_durur(self):
        kod, olaylar = self.calistir([self.piyasa, self.analiz, self.onay],
                                     tam_denetim=True, piyasa_degistir=True)
        self.assertEqual(kod, 1)
        self.assertIn("ajan1-t0.json", olaylar[-1]["gerekce"])

    def test_basarili_aktarim_ve_rapor(self):
        kod, olaylar = self.calistir([self.piyasa, self.analiz, self.onay])
        self.assertEqual(kod, 0)
        self.assertEqual([c[0] for c in self.cagrilar], ["ajan1", "ajan2", "ajan3"])
        topla = re.search(
            r"^python src/ajan1_topla\.py --kaynak tcmb --cikti (runs/\S+/ajan1-t0\.json)$",
            self.cagrilar[0][2], re.MULTILINE,
        )
        self.assertIsNotNone(topla)
        self.assertIn(f"--piyasa {topla[1]}", self.cagrilar[1][2])
        self.assertIn("--canli-zorunlu", self.cagrilar[1][2])
        self.assertIn("ajan2-t0.json", self.cagrilar[2][2])
        self.assertTrue(all(o["zaman"].endswith("+00:00") for o in olaylar))
        giris = [o for o in olaylar if o["olay"] == "ajan_basladi"]
        dosyalar = [o for o in olaylar if o["olay"] == "ara_dosya"]
        self.assertEqual(giris[1]["girdi_sha256"], dosyalar[0]["sha256"])
        banka = giris[1]["banka"]
        self.assertEqual(banka, giris[2]["banka"])
        self.assertIn(f"--banka {banka}", self.cagrilar[1][2])
        self.assertIn(f"--banka {banka}", self.cagrilar[2][2])
        ozet = hashlib.sha256((self.kok / banka).read_bytes()).hexdigest()
        self.assertEqual([giris[1]["banka_sha256"], giris[2]["banka_sha256"]], [ozet, ozet])
        with (self.kok / banka).open(newline="", encoding="utf-8") as dosya:
            satirlar = list(csv.DictReader(dosya))
        self.assertEqual(len(satirlar), 250)
        satir = satirlar[0]
        self.assertEqual(satir["tarih"], self.bulten["tarih"])
        self.assertEqual(satir["doviz_cinsi"], self.bulten["doviz_cinsi"])
        self.assertEqual(satir["doviz_tutari"], "4619.17")
        self.assertEqual(len(dosyalar), 4)
        self.assertEqual([o["arac_id"] for o in dosyalar],
                         ["ajan1-0-arac", "ajan2-0-arac", "ajan3-0-arac", "ajan3-0-arac"])
        self.assertEqual(olaylar[-1]["durum"], "onay")

    def test_onceki_gunun_kuru_reddedilir(self):
        self.analiz["islemler"][0]["islem_zamani"] = "2026-12-04T15:00:00+03:00"
        with self.assertRaisesRegex(ValueError, "referans_kur"):
            analiz_dogrula(self.analiz, self.piyasa)

    def test_farkli_dovizin_kuru_reddedilir(self):
        self.bulten["doviz_cinsi"] = "USD"
        with self.assertRaisesRegex(ValueError, "referans_kur"):
            analiz_dogrula(self.analiz, self.piyasa)

    def test_istanbul_gunu_ve_dovizi_eslesen_kur_kabul_edilir(self):
        self.kur["uretim_zamani"] = "2026-12-03T00:00:00+03:00"
        self.analiz["islemler"][0]["islem_zamani"] = "2026-12-02T22:00:00+00:00"
        self.analiz["islemler"][0]["eslesen_olaylar"] = []
        analiz_dogrula(self.analiz, self.piyasa)

    def test_sifir_eslesmeli_demo_durur(self):
        self.analiz["islemler"][0]["referans_kur"] = None
        kod, olaylar = self.calistir([self.piyasa, self.analiz])
        self.assertEqual(kod, 1)
        self.assertIn("eşleşmesi (0)", olaylar[-1]["gerekce"])

    def test_banka_csv_degistiginde_zincir_durur(self):
        kod, olaylar = self.calistir([self.piyasa, self.analiz], banka_degistir=True)
        self.assertEqual(kod, 1)
        self.assertIn("sentetik-demo-banka", olaylar[-1]["gerekce"])

    def test_kontrollu_red_tek_sefer_ve_asil_analiz_korunur(self):
        kod, olaylar = self.calistir(
            [self.piyasa, self.analiz, self.red2, self.analiz, self.onay], red_demosu=True)
        self.assertEqual(kod, 0)
        kontrollu, = [o for o in olaylar if o["olay"] == "kontrollu_denetim_girdisi"]
        asil = json.loads((self.kok / kontrollu["kaynak"]).read_bytes())
        degisen = json.loads((self.kok / kontrollu["yol"]).read_bytes())
        self.assertEqual(asil["islemler"][0]["analiz_sonucu"], "piyasa_ile_uyumlu")
        self.assertEqual(degisen["islemler"][0]["analiz_sonucu"], "yetersiz_veri")
        self.assertIn(kontrollu["yol"], self.cagrilar[2][2])
        self.assertIn(kontrollu["kaynak"], self.cagrilar[3][2])
        self.assertIn("--girdi " + kontrollu["kaynak"].replace("-t0", "-t1"), self.cagrilar[4][2])

    def test_kontrollu_red_gercek_analiz_ve_denetim_betikleriyle(self):
        # Ağ erişimi olmayan testte yalnız Ajan 1 için kontrollü bülten kullanılır.
        gun = datetime.now(ZoneInfo("Europe/Istanbul")).date()
        self.piyasa["piyasa_olaylari"] = []
        self.bulten["tarih"] = gun.isoformat()
        self.kur["uretim_zamani"] = f"{gun}T00:00:00+03:00"
        self.kur["kaynak"] = f"https://www.tcmb.gov.tr/kurlar/{gun:%Y%m}/{gun:%d%m%Y}.xml"
        depo = Path(__file__).resolve().parents[1]
        kodlar = []

        def calistir(istem, kayit, rol, tur):
            komut = next(satir for satir in istem.splitlines() if satir.startswith("python "))
            _, betik, *argumanlar = shlex.split(komut)
            if rol == "ajan1":
                (self.kok / argumanlar[-1]).write_text(json.dumps(self.piyasa), encoding="utf-8")
            else:
                sonuc = subprocess.run([sys.executable, "-B", str(depo / betik), *argumanlar],
                                       cwd=self.kok, capture_output=True, text=True, encoding="utf-8")
                kodlar.append((rol, tur, sonuc.returncode))
            return "end_turn", False, {f"{rol}-{tur}-test": komut}

        self.assertEqual(zinciri_calistir(self.kok, "Çevrimdışı test", calistir, olay_yaz,
                                         self.ekran.append, denetim_red_demosu=True), 0, self.ekran)
        self.assertEqual(kodlar, [("ajan2", 0, 0), ("ajan3", 0, 2), ("ajan2", 1, 0), ("ajan3", 1, 0)])
        red = json.loads(next(self.kok.glob("runs/*/ajan3-t0.json")).read_bytes())
        self.assertEqual(red["hedef_ajan"], "ajan2")
        self.assertEqual(red["sorunlu_alanlar"], ["$.islemler[0].analiz_sonucu"])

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
            r"(?m)^python src/ajan1_topla\.py --kaynak tcmb --cikti "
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
            "toolCall": {"toolCallId": "1"}, "options": [{"kind": "allow_once", "optionId": "izin"}],
        }})
        self.assertTrue(oturum.onaylanan_betik_komutlari("src/ajan2_analiz.py"))
        self.assertFalse(oturum.onaylanan_betik_komutlari("src/ajan3_denetim.py"))
        oturum.guncelleme({
            "sessionUpdate": "tool_call_update", **arac,
            "rawInput": {"command": "python src/ajan3_denetim.py"},
        })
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

    def test_end_turn_sonrasi_sifir_disi_cikis_hata_sayilir(self):
        kod = """
import json, sys
replies = {
    'initialize': {'protocolVersion': 1},
    'session/new': {'sessionId': 'local-test'},
    'session/prompt': {'stopReason': 'end_turn'},
}
for line in sys.stdin:
    request = json.loads(line)
    print(json.dumps({'id': request['id'], 'result': replies[request['method']]}), flush=True)
sys.exit(7)
"""
        kayit = io.StringIO()
        with self.assertRaisesRegex(RuntimeError, "kapanışta.*kod 7"):
            acp_calistir(sys.executable, ["-B", "-c", kod], None, kayit, "Test")
        kapanis = json.loads(kayit.getvalue().splitlines()[-1])
        self.assertEqual(kapanis["acp_bitis_nedeni"], "end_turn")
        self.assertFalse(kapanis["normal_kapanis"])
