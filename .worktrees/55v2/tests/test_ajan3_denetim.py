"""Ajan 3 komut satırı ve sözleşme testleri."""

import copy
import io
import json
import sys
import unittest
from contextlib import redirect_stderr
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ajan2_analiz import analyse
import ajan3_denetim as denetim


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.directory = ROOT / "tests" / "ajan3-bellek"
        self.files = {}
        self.response = self.directory / "yanit.json"
        self.report = self.directory / "rapor.json"
        self.sample = load(ROOT / "data/ornek-ajan2.json")

    def run_audit(self, input_path, *extra_args):
        argv = [
            "src/ajan3_denetim.py", "--girdi", str(input_path),
            "--yanit", str(self.response), "--rapor", str(self.report), *extra_args,
        ]
        read_text = Path.read_text
        exists = Path.exists

        def read(path, *args, **kwargs):
            if path in self.files:
                return self.files[path]
            return read_text(path, *args, **kwargs)

        def remove(path, *args, **kwargs):
            if path in self.files:
                del self.files[path]
            else:
                raise AssertionError(f"Beklenmeyen dosya silme isteği: {path}")

        def write(path, payload):
            if path.parent != self.directory or path in self.files:
                raise OSError(f"Çıktı yazılamadı: {path}")
            self.files[path] = json.dumps(payload, allow_nan=False)

        stderr = io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            patch.object(Path, "read_text", read),
            patch.object(Path, "exists", lambda path: path in self.files or exists(path)),
            patch.object(Path, "unlink", remove),
            patch.object(denetim, "write_json", write),
            redirect_stderr(stderr),
        ):
            code = denetim.main()
        return SimpleNamespace(returncode=code, stderr=stderr.getvalue())

    def output(self, path):
        return json.loads(self.files[path])

    def assert_red(self, location, raw=None):
        input_path = self.directory / "girdi.json"
        self.files[input_path] = json.dumps(self.sample) if raw is None else raw
        result = self.run_audit(input_path, *getattr(self, "calculation_args", ()))
        self.assertEqual(result.returncode, 2, result.stderr)
        response = self.output(self.response)
        self.assertEqual(response["durum"], "red")
        self.assertEqual(response["hedef_ajan"], "ajan2")
        self.assertEqual(response["sorunlu_alanlar"], [location])
        self.assertTrue(response["gerekce"])
        self.assertNotIn(self.report, self.files)

    def test_onay_ve_kaynakli_rapor(self):
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.output(self.response), load(ROOT / "data/ajan3-onay.json"))
        report = self.output(self.report)
        self.assertIn("Özgün piyasa girdisi yok", report.pop("hesaplama_sinirlari")[0])
        checks = report["islemler"][0].pop("hesaplama_denetimi")
        self.assertEqual(checks["gecmis_medyan_try"], "2307456.05")
        self.assertNotIn("islem_esigi_try", checks)
        self.assertEqual(report, load(ROOT / "reports/ajan3-nihai-rapor.json"))
        row = report["islemler"][0]
        self.assertEqual(row["denetim_etiketi"], "aciklanamayan_islem")
        self.assertTrue(row["denetim_gerekcesi"])
        for key in ("tutar_try", "referans_kur", "eslesen_olaylar", "gerekce"):
            self.assertEqual(row[key], self.sample["islemler"][0][key])

    def test_red_kaniti(self):
        result = self.run_audit("data/ajan3-bozuk-girdi.json")
        self.assertEqual(result.returncode, 2, result.stderr)
        response = self.output(self.response)
        self.assertEqual(response, load(ROOT / "data/ajan3-red.json"))
        self.assertEqual(response["sorunlu_alanlar"], ["$.islemler[0].tutar_try.uretim_zamani"])
        self.assertNotIn(self.report, self.files)

    def test_ajan2_tam_analiz_ciktisi(self):
        result = self.run_audit("data/ajan2-analiz.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        upstream = load(ROOT / "data/ajan2-analiz.json")["islemler"]
        rows = self.output(self.report)["islemler"]
        self.assertEqual([row["islem_id"] for row in rows], [row["islem_id"] for row in upstream])
        self.assertGreater(len(rows), 1)

    def test_bayat_canli_kur(self):
        self.sample["veri_turu"] = "canli"
        self.sample["islemler"][0]["referans_kur"]["kaynak"] = "https://www.tcmb.gov.tr/kurlar/today.xml"
        self.assert_red("$.islemler[0].referans_kur.uretim_zamani")

    def test_uyumsuz_doviz_birimi(self):
        self.sample["islemler"][0]["doviz_cinsi"] = "USD"
        self.assert_red("$.islemler[0].doviz_cinsi")

    def test_uyumsuz_banka_tutari(self):
        self.sample["islemler"][0]["tutar_try"]["deger"] = 1
        self.assert_red("$.islemler[0].tutar_try.deger")

    def test_islemden_sonra_yayimlanan_kur(self):
        self.sample["islemler"][0]["referans_kur"]["uretim_zamani"] = "2026-10-16T17:00:00+03:00"
        self.assert_red("$.islemler[0].referans_kur.uretim_zamani")

    def test_mevcut_raporu_korur(self):
        self.files[self.report] = "önceki rapor"
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.files[self.report], "önceki rapor")
        self.assertNotIn(self.response, self.files)

    def test_bos_analizi_reddeder(self):
        self.sample["islemler"] = []
        self.assert_red("$.islemler")

    def test_yetersiz_veri_etiketi_kurla_celisirse_reddeder(self):
        self.sample["islemler"][0]["analiz_sonucu"] = "yetersiz_veri"
        self.assert_red("$.islemler[0].analiz_sonucu")

    def test_islemle_ayni_anda_yayimlanan_olayi_reddeder(self):
        row = self.sample["islemler"][0]
        row["eslesen_olaylar"][0]["yayin_zamani"] = row["islem_zamani"]
        self.assert_red("$.islemler[0].eslesen_olaylar[0].yayin_zamani")

    def test_yinelenen_json_anahtarini_reddeder(self):
        self.assert_red("$", '{"veri_turu":"canli","veri_turu":"ornek","islemler":[]}')

    def test_sonlu_olmayan_json_sayisini_reddeder(self):
        self.assert_red("$", '{"veri_turu":"ornek","islemler":[],"ek":1e999}')

    def test_banka_dosyasi_hatasi_red_zarfi_uretmez(self):
        result = self.run_audit("data/ornek-ajan2.json", "--banka", str(self.directory / "yok.csv"))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn(self.response, self.files)
        self.assertNotIn(self.report, self.files)

    def test_yanit_yazilamazsa_raporu_geri_alir(self):
        self.response = self.directory / "yok" / "yanit.json"
        result = self.run_audit("data/ornek-ajan2.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn(self.response, self.files)
        self.assertNotIn(self.report, self.files)

    def test_bagimsiz_tam_analiz(self):
        result = self.run_audit(
            "data/ajan2-analiz.json", "--piyasa", "data/ornek-ajan1.json",
            "--tutar-esigi", "500000", "--medyan-carpani", "3", "--kur-degisim-orani", "0.02", "--tam-csv",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = self.output(self.report)
        self.assertEqual(report["hesaplama_sinirlari"], [])
        self.assertEqual(len(report["islemler"]), 500)
        row = next(row for row in report["islemler"] if row["islem_id"] == "1237")
        checks = row["hesaplama_denetimi"]
        self.assertEqual(checks["islem_esigi_try"], "6922368.15")
        self.assertIsNone(checks["onceki_kur"])
        self.assertIsNone(checks["mutlak_kur_degisim_orani"])
        self.assertIn("önceki kur yok", checks["kur_degisim_durumu"])

    def test_ozgun_kur_degeri_ve_kaynagi_red(self):
        self.calculation_args = ("--piyasa", "data/ornek-ajan1.json")
        for key, bad_value in (("deger", 38.13), ("kaynak", "https://other.invalid/rate")):
            with self.subTest(key=key):
                self.sample = load(ROOT / "data/ornek-ajan2.json")
                self.sample["islemler"][0]["referans_kur"][key] = bad_value
                self.assert_red(f"$.islemler[0].referans_kur.{key}")
                del self.files[self.response]

    def test_ozgun_olay_kaynagi_red(self):
        self.calculation_args = ("--piyasa", "data/ornek-ajan1.json")
        self.sample["islemler"][0]["eslesen_olaylar"][0]["kaynak"] = "https://other.invalid/event"
        self.assert_red("$.islemler[0].eslesen_olaylar")

    def test_gecersiz_piyasa_verisi_yerel_hata(self):
        path = self.directory / "piyasa.json"
        self.files[path] = "{}"
        result = self.run_audit("data/ornek-ajan2.json", "--piyasa", str(path))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Özgün piyasa girdisi geçersiz", result.stderr)
        self.assertNotIn(self.response, self.files)
        self.assertNotIn(self.report, self.files)

    def test_ozgun_kur_gunu_ve_dovizi_red(self):
        path = self.directory / "piyasa.json"
        self.calculation_args = ("--piyasa", str(path))
        for key, value in (("tarih", "2026-10-15"), ("doviz_cinsi", "GBP")):
            with self.subTest(key=key):
                market = load(ROOT / "data/ornek-ajan1.json")
                market["kurlar"][1][key] = value
                self.files[path] = json.dumps(market)
                self.assert_red("$.islemler[0].referans_kur")
                del self.files[self.response]

    def test_kur_yayin_ani_siniri(self):
        path = self.directory / "piyasa.json"
        input_path = self.directory / "girdi.json"
        market = load(ROOT / "data/ornek-ajan1.json")
        row = self.sample["islemler"][0]
        rate = market["kurlar"][1]["alis_kuru_try"]
        rate["uretim_zamani"] = row["islem_zamani"]
        row["referans_kur"] = rate.copy()
        self.files[path] = json.dumps(market)
        self.files[input_path] = json.dumps(self.sample)
        self.calculation_args = ("--piyasa", str(path))
        result = self.run_audit(input_path, *self.calculation_args)
        self.assertEqual(result.returncode, 0, result.stderr)
        del self.files[self.report], self.files[self.response]
        published = denetim.timestamp(row, "islem_zamani", "$") + timedelta(seconds=1)
        rate["uretim_zamani"] = published.isoformat()
        self.files[path] = json.dumps(market)
        self.assert_red("$.islemler[0].referans_kur")

    def test_eksik_islem_ve_yanlis_esik_karari_red(self):
        self.calculation_args = ("--tam-csv",)
        self.assert_red("$.islemler")
        del self.files[self.response]
        self.calculation_args = ("--tutar-esigi", "500000", "--medyan-carpani", "3")
        self.assert_red("$.islemler[0].analiz_sonucu")

    def customer_audit(self, customer, *, complete=True, thresholds=True, tamper=False):
        with TemporaryDirectory() as directory:
            bank = Path(directory) / "banka.csv"
            bank.write_text(
                "islem_id,tarih,islem_saati,doviz_cinsi,musteri_id,islem_tutari_try\n"
                f"T1,2026-10-16,12:00:00,TRY,{customer},600000\n", encoding="utf-8",
            )
            data = analyse(bank, ("ornek", {}, []), 500000, 3, 0.02)
            row = data["islemler"][0]
            self.assertEqual(row["analiz_sonucu"], "inceleme_gerekli")
            if tamper:
                row.update(analiz_sonucu="piyasa_ile_uyumlu", gerekce="Esik alti")
            source = self.directory / "analiz.json"
            market = self.directory / "piyasa.json"
            self.files[source] = json.dumps(data)
            self.files[market] = json.dumps({"veri_turu": "ornek", "kurlar": [], "piyasa_olaylari": []})
            args = ["--banka", str(bank), "--piyasa", str(market)]
            if complete:
                args.append("--tam-csv")
            if thresholds:
                args.extend(["--tutar-esigi", "500000", "--medyan-carpani", "3", "--kur-degisim-orani", "0.02"])
            return self.run_audit(source, *args)

    def test_bos_musteri_yanlis_onayi_engeller(self):
        result = self.customer_audit("", tamper=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("musteri_id", result.stderr)
        self.assertNotIn(self.response, self.files)
        self.assertNotIn(self.report, self.files)

    def test_bosluk_musteri_tam_csv_ve_esik_denetiminde_gecersiz(self):
        for complete, thresholds in ((True, False), (False, True)):
            with self.subTest(complete=complete):
                self.files.clear()
                result = self.customer_audit("   ", complete=complete, thresholds=thresholds)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("musteri_id", result.stderr)
                self.assertNotIn(self.response, self.files)
                self.assertNotIn(self.report, self.files)

    def test_gecerli_musteri_gecmissiz_sabit_esik(self):
        result = self.customer_audit("M1")
        self.assertEqual(result.returncode, 0, result.stderr)
        checks = self.output(self.report)["islemler"][0]["hesaplama_denetimi"]
        self.assertEqual(checks["islem_esigi_try"], "500000")
        self.assertEqual(checks["onceki_islem_sayisi"], 0)

    def test_kismi_denetim_bos_musteri_sinirini_bildirir(self):
        result = self.customer_audit("", complete=False, thresholds=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        checks = self.output(self.report)["islemler"][0]["hesaplama_denetimi"]
        self.assertIn("islem_esigi_durumu", checks)

    def test_medyan_gecmisi_ve_esik_sinirlari(self):
        path = (ROOT / "data/banka-islemleri.csv").resolve()
        sample = copy.deepcopy(self.sample)
        row = sample["islemler"][0]
        moment = denetim.timestamp(row, "islem_zamani", "$")
        total = row["tutar_try"]["deger"]
        bank_row = {"musteri_id": "test", "doviz_cinsi": "EUR", "islem_tutari_try": str(total)}
        bank = {row["islem_id"]: (moment, total, bank_row)}
        for i in range(3):
            bank[str(i)] = (moment - timedelta(seconds=i), 10, dict(bank_row, islem_tutari_try="10"))
        fixed = Decimal(str(total))
        limits = (fixed, fixed, None)
        report = denetim.audit(sample, bank, path, 7, limits=limits)
        checks = report["islemler"][0]["hesaplama_denetimi"]
        self.assertEqual(checks["onceki_islem_sayisi"], 2)
        self.assertIsNone(checks["gecmis_medyan_try"])
        self.assertEqual(Decimal(checks["islem_esigi_try"]), fixed)
        bank["0"] = (moment - timedelta(seconds=3), 10, bank["0"][2])
        row["analiz_sonucu"] = "piyasa_ile_uyumlu"
        report = denetim.audit(sample, bank, path, 7, limits=limits)
        checks = report["islemler"][0]["hesaplama_denetimi"]
        self.assertEqual(checks["onceki_islem_sayisi"], 3)
        self.assertEqual(checks["gecmis_medyan_try"], "10")
        self.assertEqual(Decimal(checks["islem_esigi_try"]), fixed * 10)

    def test_kur_degisim_orani_sinirlari_ve_gerekce(self):
        market = load(ROOT / "data/ornek-ajan1.json")
        row = self.sample["islemler"][0]
        reference = market["kurlar"][1]
        previous = copy.deepcopy(reference)
        previous["tarih"] = "2026-10-14"
        previous["alis_kuru_try"].update(deger=100, uretim_zamani="2026-10-14T15:30:00+03:00")
        market["kurlar"].append(previous)
        late = copy.deepcopy(previous)
        late["tarih"] = "2026-10-15"
        late["alis_kuru_try"]["uretim_zamani"] = "2026-10-16T18:00:00+03:00"
        market["kurlar"].append(late)
        bank_path = (ROOT / "data/banka-islemleri.csv").resolve()
        bank = {r["islem_id"]: (t, v, r) for t, v, r in denetim.load_transactions(bank_path)}
        limits = (Decimal("500000"), Decimal("0.1"), Decimal("0.02"))
        for rate, ratio, signal in ((101, "0.01", False), (102, "0.02", True), (103, "0.03", True), (98, "0.02", True)):
            with self.subTest(rate=rate):
                reference["alis_kuru_try"]["deger"] = rate
                row["referans_kur"] = reference["alis_kuru_try"].copy()
                row["gerekce"] = "Aday sinyal: kur değişimi." if signal else "Eşleşen piyasa sinyali bulunamadı."
                report = denetim.audit(self.sample, bank, bank_path, 7, market=market, limits=limits)
                checks = report["islemler"][0]["hesaplama_denetimi"]
                self.assertEqual(checks["mutlak_kur_degisim_orani"], ratio)
                self.assertIs(checks["kur_degisimi_esige_ulasti"], signal)
                self.assertEqual(checks["onceki_kur"], previous["alis_kuru_try"])
        row["gerekce"] = "Eşleşen piyasa sinyali bulunamadı."
        with self.assertRaises(denetim.InvalidInput) as error:
            denetim.audit(self.sample, bank, bank_path, 7, market=market, limits=limits)
        self.assertEqual(error.exception.path, "$.islemler[0].gerekce")
        report = denetim.audit(self.sample, bank, bank_path, 7, market=market)
        checks = report["islemler"][0]["hesaplama_denetimi"]
        self.assertEqual(checks["mutlak_kur_degisim_orani"], "0.02")
        self.assertIn("oran eşiği sağlanmadı", checks["kur_degisim_durumu"])
        self.assertNotIn("kur_degisimi_esige_ulasti", checks)

    def configure_rate_change(self, rate, reason):
        market = load(ROOT / "data/ornek-ajan1.json")
        reference = market["kurlar"][1]
        previous = copy.deepcopy(reference)
        previous["tarih"] = "2026-10-15"
        previous["alis_kuru_try"].update(deger=40.02, uretim_zamani="2026-10-15T15:30:00+03:00")
        market["kurlar"].append(previous)
        reference["alis_kuru_try"]["deger"] = rate
        row = self.sample["islemler"][0]
        row["referans_kur"] = reference["alis_kuru_try"].copy()
        row["gerekce"] = reason
        path = self.directory / "piyasa.json"
        self.files[path] = json.dumps(market)
        self.calculation_args = (
            "--piyasa", str(path), "--tutar-esigi", "500000",
            "--medyan-carpani", "0.1", "--kur-degisim-orani", "0.02",
        )

    def rate_change_checks(self, rate, reason):
        self.configure_rate_change(rate, reason)
        path = self.directory / "girdi.json"
        self.files[path] = json.dumps(self.sample)
        result = self.run_audit(path, *self.calculation_args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.output(self.response)["durum"], "onay")
        return self.output(self.report)["islemler"][0]["hesaplama_denetimi"]

    def test_tam_yuzde_iki_artis(self):
        checks = self.rate_change_checks(40.8204, "Eşleşen piyasa sinyali bulunamadı.")
        self.assertEqual(Decimal(checks["mutlak_kur_degisim_orani"]), Decimal("0.02"))
        self.assertIs(checks["kur_degisimi_esige_ulasti"], True)
        self.assertIs(checks["ajan2_float_kur_degisimi_esige_ulasti"], False)

    def test_tam_yuzde_iki_dusus(self):
        checks = self.rate_change_checks(39.2196, "Aday sinyal: kur değişimi.")
        self.assertEqual(Decimal(checks["mutlak_kur_degisim_orani"]), Decimal("0.02"))
        self.assertIs(checks["kur_degisimi_esige_ulasti"], True)
        self.assertIs(checks["ajan2_float_kur_degisimi_esige_ulasti"], True)
        self.assertNotIn("kur_degisim_durumu", checks)

    def test_kur_degisim_esiginin_hemen_alti(self):
        checks = self.rate_change_checks(40.8203, "Eşleşen piyasa sinyali bulunamadı.")
        self.assertLess(Decimal(checks["mutlak_kur_degisim_orani"]), Decimal("0.02"))
        self.assertIs(checks["kur_degisimi_esige_ulasti"], False)
        self.assertIs(checks["ajan2_float_kur_degisimi_esige_ulasti"], False)

    def test_kur_degisim_esiginin_hemen_ustu(self):
        checks = self.rate_change_checks(40.8205, "Aday sinyal: kur değişimi.")
        self.assertGreater(Decimal(checks["mutlak_kur_degisim_orani"]), Decimal("0.02"))
        self.assertIs(checks["kur_degisimi_esige_ulasti"], True)
        self.assertIs(checks["ajan2_float_kur_degisimi_esige_ulasti"], True)

    def test_kayan_nokta_farki_raporlanir(self):
        checks = self.rate_change_checks(40.8204, "Eşleşen piyasa sinyali bulunamadı.")
        self.assertEqual(checks["ajan2_float_kur_degisim_orani"], "0.019999999999999796")
        self.assertIn("eşikte farklı sonuç verdi", checks["kur_degisim_durumu"])

    def test_gercek_kur_gerekcesi_uyusmazligi_red(self):
        for rate, reason in (
            (40.8204, "Aday sinyal: kur değişimi."),
            (40.8205, "Eşleşen piyasa sinyali bulunamadı."),
        ):
            with self.subTest(rate=rate):
                self.configure_rate_change(rate, reason)
                self.assert_red("$.islemler[0].gerekce")
                del self.files[self.response]
