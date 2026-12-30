"""PM teslim kontrolü yalnızca kaydın geçici kopyalarını değiştirir."""
import json
import hashlib
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from tests.teslim_kontrol import dogrula, izinleri_dogrula


class RolIzniTest(unittest.TestCase):
    kosular = {
        "codex": "20261228T123205815993Z-5db9e358",
        "vibe": "20261229T093911789279Z-3c97d257",
    }

    def kayitlar(self):
        for profil, ad in self.kosular.items():
            klasor = Path(__file__).resolve().parents[1] / "runs" / ad
            olaylar = [json.loads(s) for s in (klasor / "oturum.jsonl").read_bytes().splitlines()]
            yield profil, klasor, olaylar

    def test_codex_ve_yardimci_izinli_vibe(self):
        for profil, klasor, olaylar in self.kayitlar():
            with self.subTest(profil=profil):
                self.assertEqual(sum(o["olay"] == "izin_karari" for o in olaylar),
                                 3 if profil == "codex" else 12)
                self.assertEqual(dogrula(klasor), {"piyasa_ile_uyumlu": 485, "inceleme_gerekli": 15})

    def test_her_rol_icin_zorunlu_izin(self):
        for profil, klasor, olaylar in self.kayitlar():
            for rol in ("ajan1", "ajan2", "ajan3"):
                kimlik = next(o["arac_id"] for o in olaylar
                              if o["olay"] == "ara_dosya" and o["ajan"] == rol)
                for olay, degisiklik in (
                    ("izin_karari", {"karar": "red"}),
                    ("izin_karari", {"optionId": "allow_always"}),
                    ("izin_karari", {"outcome": "cancelled"}),
                    ("izin_istegi", {"secenekler": ["reject_once"]}),
                    ("izin_istegi", {"komut": "ls"}),
                    ("tool_call", {"komut": "ls"}),
                    ("ara_dosya", {"arac_id": "baska-cagri"}),
                ):
                    with self.subTest(profil=profil, rol=rol, alan=degisiklik):
                        bozuk = [dict(o, **degisiklik) if o["olay"] == olay and o.get("arac_id") == kimlik
                                 else o for o in olaylar]
                        with self.assertRaises(ValueError):
                            izinleri_dogrula(bozuk, klasor.name)
                with self.subTest(profil=profil, rol=rol, durum="izinsiz rol komutu"):
                    izinsiz = [o for o in olaylar if not (o.get("arac_id") == kimlik
                               and o["olay"] in ("izin_istegi", "izin_karari"))]
                    with self.assertRaises(ValueError):
                        izinleri_dogrula(izinsiz, klasor.name)
                with self.subTest(profil=profil, rol=rol, durum="eksik ajan"):
                    with self.assertRaises(ValueError):
                        izinleri_dogrula([o for o in olaylar if o.get("ajan") != rol], klasor.name)

    def test_yardimci_izin_rol_izni_yerine_gecmez(self):
        for profil, klasor, olaylar in self.kayitlar():
            if profil == "vibe":
                yardimci = next(o for o in olaylar if o["olay"] == "izin_istegi"
                                and o["komut"].startswith("ls "))
                cikti = next(o for o in olaylar if o["olay"] == "ara_dosya"
                             and o["ajan"] == yardimci["ajan"])
                cikti["arac_id"] = yardimci["arac_id"]
                with self.assertRaises(ValueError):
                    izinleri_dogrula(olaylar, klasor.name)


class Duyuru15Test(unittest.TestCase):
    def setUp(self):
        kaynak = Path(__file__).resolve().parents[1] / "runs/20261230T192846939798Z-018ac1b0"
        gecici = TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = shutil.copytree(kaynak, Path(gecici.name).resolve() / "runs" / kaynak.name)
        self.log = self.klasor / "oturum.jsonl"
        self.olaylar = list(map(json.loads, self.log.read_bytes().splitlines()))

    def yaz(self, olaylar):
        self.log.write_text("".join(json.dumps(o)+"\n" for o in olaylar), encoding="utf8")

    def test_acp_kapanis_ve_sira(self):
        self.assertEqual(sum(dogrula(self.klasor).values()), 500)
        for olay, degisim in (
            ("adaptor_kapandi", dict(zaman_asimi=True, normal_kapanis=False, surec_cikis_kodu=1)),
            ("adaptor_kapandi", dict(surec_cikis_kodu=1)),
            ("adaptor_kapandi", dict(normal_kapanis=False)),
            ("oturum_bitti", dict(neden="cancelled")),
            ("session/new", dict(acp_araci="codex")),
            ("initialize", dict(adaptor="codex")),
            ("initialize", dict(tur=1)),
        ):
            with self.subTest(olay=olay, degisim=degisim):
                self.yaz([dict(o, **degisim) if o.get("ajan")=="ajan3" and o["olay"]==olay
                          else o for o in self.olaylar])
                with self.assertRaises(ValueError):
                    dogrula(self.klasor)
        self.yaz([o for o in self.olaylar if o["olay"] not in
                  ("initialize", "oturum_bitti", "adaptor_kapandi")])
        with self.assertRaises(ValueError):
            dogrula(self.klasor)
        i = next(i for i,o in enumerate(self.olaylar) if o["olay"]=="session/new")
        self.olaylar[i], self.olaylar[i+1] = self.olaylar[i+1], self.olaylar[i]
        self.yaz(self.olaylar)
        with self.assertRaises(ValueError):
            dogrula(self.klasor)

    def test_ozeti_guncellenmis_gecersiz_zarf(self):
        yol = self.klasor / "ajan3-t0.json"
        asil = json.loads(yol.read_bytes())
        kayit = next(o for o in self.olaylar if o.get("yol","").endswith(yol.name))
        for zarf in ({"durum":"red"}, dict(asil, hedef_ajan="ajan1"), dict(asil, gerekce=" "),
                     dict(asil, sorunlu_alanlar=["$.islemler"]), dict(asil, durum="red", sorunlu_alanlar=["$"])):
            with self.subTest(zarf=zarf):
                yol.write_bytes(json.dumps(zarf).encode())
                kayit["sha256"] = hashlib.sha256(yol.read_bytes()).hexdigest()
                self.yaz(self.olaylar)
                with self.assertRaises(ValueError):
                    dogrula(self.klasor)


class TeslimTest(unittest.TestCase):
    def setUp(self):
        kaynak = Path(__file__).resolve().parents[1] / "runs/20261222T200813406161Z-72d5b1ab"
        gecici = TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = shutil.copytree(kaynak, Path(gecici.name) / kaynak.name)

    def test_tam_rapor(self):
        self.assertEqual(sum(dogrula(self.klasor).values()), 505)

    def test_dosya_degisti(self):
        with (self.klasor / "ajan2-t0.json").open("ab") as dosya:
            dosya.write(b" ")
        with self.assertRaisesRegex(ValueError, "ajan2-t0"):
            dogrula(self.klasor)

    def test_denetim_kapali(self):
        yol = self.klasor / "oturum.jsonl"
        satirlar = yol.read_text(encoding="utf8").splitlines()
        ilk = json.loads(satirlar[0])
        ilk["tam_hesaplama_denetimi"] = False
        satirlar[0] = json.dumps(ilk)
        yol.write_text("\n".join(satirlar), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "tam hesaplama"):
            dogrula(self.klasor)
