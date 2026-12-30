"""Yerel panelin gerçek kanıt ve izin kontrolleri. Bu testler ACP hizmetine bağlanmaz."""
import io
import json
import os
import shutil
import subprocess
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from src.ci_durum import ci_durum

from src.panel_durum import baglanti, beceriler, izler, kanit
from src.web_demo import Demo
from src.cekirdek import AcpOturumu, olay_yaz

KOK = Path(__file__).resolve().parents[1]


class PanelDurumTest(unittest.TestCase):
    def test_oturum_ve_baglanti_hatalari_ayrilir(self):
        for mesaj in ("Authentication failed", "Login required", "Please run /login",
                      "Missing API key", "Kimlik doğrulama gerekli"):
            with self.subTest(mesaj=mesaj):
                self.assertEqual(baglanti([{"gerekce": mesaj}], [], False, 1),
                                 "Kimlik doğrulama gerekli")
        for mesaj in ("Connection refused", "Login server timeout", "403 Forbidden"):
            with self.subTest(mesaj=mesaj):
                self.assertEqual(baglanti([], [mesaj], False, 1), "Bağlantı hatası")

    @unittest.skipUnless(shutil.which("node"), "Panel testi için Node.js gerekli")
    def test_secili_profil_oturum_uyarisi(self):
        kod = (KOK / "src/merkez.js").read_text(encoding="utf-8")
        ortam = """
        const assert = require("node:assert/strict");
        class ResizeObserver { observe() {} }
        const document = {querySelector:()=>({addEventListener(){}})};
        const alanlar = {profiller:{children:[]}, arac:{}, aracNotu:{}};
        const el = id => alanlar[id];
        const aracNotlari = {codex:"C", claude:"A", vibe:"V"};
        """
        senaryo = """
        for(const [key,adim] of Object.entries({codex:"codex login",claude:"/login",vibe:"Mistral hesabınla"})){
          sonDurum={baglantilar:{[key]:"Kimlik doğrulama gerekli"}};
          for(const arac of Object.keys(aracNotlari)){
            el("arac").value=arac;
            profilSecimi();
            const not=el("aracNotu").textContent;
            if(arac===key) assert.ok(not.includes(adim) && not.includes("oturum aç"));
            else assert.equal(not,aracNotlari[arac]);
          }
          el("arac").value=key;
          for(const durum of ["Bağlantı hatası","Bağlandı","Hazır"]){
            sonDurum.baglantilar[key]=durum;
            profilSecimi();
            assert.equal(el("aracNotu").textContent,aracNotlari[key]);
          }
        }
        """
        subprocess.run(["node", "-"], input=ortam+kod+senaryo, encoding="utf-8", check=True)

    def test_izin_suresi_dolunca_komut_iptal_edilir(self):
        from threading import Event
        bekle=Event()
        surec=SimpleNamespace(stdin=io.StringIO())
        kayit=io.StringIO()
        acp=AcpOturumu(surec,kayit,oku=lambda _:bekle.wait(2) and "e",
                       ekran=io.StringIO(),ortam={"GRUP_C_IZIN_TIMEOUT":"0.04"})
        try:
            with self.assertRaises(TimeoutError):
                acp.gelen_mesaj({"id":1,"method":"session/request_permission","params":{
                    "toolCall":{"toolCallId":"a","title":"Test"},
                    "options":[{"kind":"allow_once","optionId":"once"}]}})
        finally:
            bekle.set()
        self.assertEqual(json.loads(surec.stdin.getvalue())["result"]["outcome"],{"outcome":"cancelled"})
        self.assertFalse(acp.onaylanan_komutlar)
        self.assertEqual(json.loads(kayit.getvalue().splitlines()[-1])["olay"],"izin_zaman_asimi")

    def test_ci_yalniz_ayni_commit(self):
        sha="a"*40
        with patch("src.ci_durum.surum",return_value=sha), patch("src.ci_durum.getir") as api:
            api.side_effect=[{"workflow_runs":[{"head_sha":sha,"id":123}]},
                {"jobs":[{"name":"test (ubuntu-latest)","head_sha":sha,"status":"completed","conclusion":"success"},
                         {"name":"test (macos-latest)","head_sha":"b"*40,"conclusion":"success"},
                         {"name":"test (windows-latest)","head_sha":sha,"status":"completed","conclusion":"failure"}]}]
            self.assertEqual(ci_durum(KOK)["sonuclar"],{"Linux":"Başarılı","Windows":"Başarısız"})

    def test_gec_onay_kalan_acp_suresini_asamaz(self):
        istek = {"id": 8, "method": "session/request_permission", "params": {
            "toolCall": {"toolCallId": "t", "title": "Test komutu"},
            "options": [{"kind": "allow_once", "optionId": "bir"}]}}
        surec = Mock(stdin=io.StringIO(), stdout=io.StringIO(json.dumps(istek) + "\n"))
        surec.poll.return_value = None
        saat = [0.]

        def izin(_):
            saat[0] = 11
            return "e"

        kayit = io.StringIO()
        with patch("src.cekirdek.monotonic", side_effect=lambda: saat[0]):
            acp = AcpOturumu(surec, kayit, oku=izin, ekran=io.StringIO(),
                             ortam={"GRUP_C_ACP_TIMEOUT": "10"})
            with self.assertRaises(TimeoutError):
                acp.istek("session/prompt", {})
            with self.assertRaises(TimeoutError):
                acp.istek("session/prompt", {})
        surec.terminate.assert_called_once()
        surec.wait.assert_called_once_with(timeout=3)
        mesajlar = [json.loads(x) for x in surec.stdin.getvalue().splitlines()]
        self.assertEqual(len(mesajlar), 2)
        self.assertEqual(mesajlar[1]["result"]["outcome"], {"outcome": "cancelled"})
        olaylar = [json.loads(x)["olay"] for x in kayit.getvalue().splitlines()]
        self.assertEqual(olaylar[-2:], ["izin_zaman_asimi", "acp_zaman_asimi"])

    def test_beceriler(self):
        yollar = beceriler(KOK)
        self.assertEqual(len(yollar),9)
        self.assertTrue(all(yollar.values()))
        with tempfile.TemporaryDirectory() as klasor:
            self.assertFalse(any(beceriler(Path(klasor)).values()))

    def test_kanit_ayrimi(self):
        for klasor, red in [("20261222T115708672728Z-ab485538",0),("20261222T120328853737Z-538c07ea",1)]:
            sonuc = kanit(KOK / "runs" / klasor)
            self.assertEqual(sonuc["red"],red)
            self.assertEqual(sonuc["islem"],505)
        with tempfile.TemporaryDirectory() as klasor:
            yer=Path(klasor)
            (yer/"oturum.jsonl").write_text('{"olay":"zincir_bitti","durum":"onay"}\n',encoding="utf8")
            self.assertIsNone(kanit(yer))

    def test_gercek_baglanma_olayi_gerekir(self):
        iz=[{"olay":"initialize"}]
        self.assertEqual(baglanti(iz,[],True,None),"Bağlanıyor")
        iz.append({"olay":"session/new"})
        self.assertEqual(baglanti(iz,[],True,None),"Bağlandı")
        iz.append({"olay":"adaptor_kapandi"})
        self.assertNotEqual(baglanti(iz,[],True,None),"Bağlandı")
        self.assertEqual(baglanti(iz,["Authentication required"],False,1),"Kimlik doğrulama gerekli")
        self.assertEqual(baglanti([],["programı bulunamadı"],False,1),"Araç bulunamadı")

    def test_log_izin_ve_gizlilik(self):
        kayit=io.StringIO()
        olay_yaz(kayit,"izin_istegi",komut="işlem --password deneme12345",ortam={})
        self.assertNotIn("deneme12345",kayit.getvalue())
        sonuc=izler([json.loads(kayit.getvalue()),{"olay":"tool_call_update"},
                      {"olay":"tool_call_update","durum":"completed","rawInput":"gizli"}])
        self.assertEqual(len(sonuc),2)
        self.assertNotIn("rawInput",sonuc[-1])

    def test_izin_yalniz_gecerli_oturum_ve_tek_sefer(self):
        with tempfile.TemporaryDirectory() as klasor:
            yer=Path(klasor)
            d=Demo(yer,"python",os.environ.copy())
            d.oturum=yer
            olay={"olay":"izin_istegi","secenekler":["reject_once"]}
            (yer/"oturum.jsonl").write_text(json.dumps(olay)+"\n",encoding="utf8")
            with self.assertRaises(ValueError):
                d.izin_ver(1,False,"önceki-oturum")
            with self.assertRaises(ValueError):
                d.izin_ver(1,True,yer.name)
            self.assertEqual(d.yanitlanan,0)

    def test_gorevde_gizli_bilgi_reddi(self):
        d=Demo(KOK,"python",{})
        with self.assertRaises(ValueError):
            d.baslat("codex",False,"password=deneme12345")
        self.assertIsNone(d.surec)
        self.assertEqual(d.sayac["toplam"],0)
