import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.cekirdek import (AcpOturumu, KOK, acp_programini_bul, ayarlari_oku,
                          izin_demo_gorevi, izin_karari, olay_yaz)


SECENEKLER = [
    {"kind": "allow_once", "optionId": "bir-defa"},
    {"kind": "allow_always", "optionId": "daima"},
    {"kind": "reject_once", "optionId": "reddet"},
]


class CekirdekTest(unittest.TestCase):
    def test_npx_platforma_gore_cozumlenir(self):
        with patch("src.cekirdek.shutil.which", side_effect=[None, "npx.exe"]) as which:
            self.assertEqual(acp_programini_bul("npx", "PATH", True), "npx.exe")
        self.assertEqual([c.args[0] for c in which.call_args_list], ["npx.cmd", "npx.exe"])
        with patch("src.cekirdek.shutil.which", return_value="/bin/npx") as which:
            self.assertEqual(acp_programini_bul("npx", "PATH", False), "/bin/npx")
        which.assert_called_once_with("npx", path="PATH")

    def test_izin_demosu_platforma_ve_araca_uyar(self):
        self.assertIn("Get-Content", izin_demo_gorevi(True, True))
        self.assertIn("sandbox_permissions=require_escalated", izin_demo_gorevi(True, True))
        self.assertIn("cat -- data/ornek-ajan1.json", izin_demo_gorevi(False, False))
        self.assertNotIn("shell_command", izin_demo_gorevi(False, False))

    def test_kayit_maskeleme_yollari_sirlari_ve_url_parametrelerini_kapsar(self):
        kayit = io.StringIO()
        olay_yaz(kayit, "adaptor_stderr", ortam={"MISTRAL_API_KEY": "sentetik-anahtar"},
                 metin=r'C:\Users\Deneme Kullanıcı\dosya.txt /home/deneme/.env '
                 r'"D:\İş Klasörü\not.txt" sentetik-anahtar kisi@example.org',
                 ayrintilar=[{"password": "orneksifre", "yanit": "Authorization: Bearer test-bearer"}],
                 kaynak="https://demo:parola@example.org/kurlar/kur.xml?token=ornek-sir#bolum",
                 komut=[str(KOK / "src" / "ajan1_topla.py"), "runs/test/ajan1-t0.json"])
        yazi = kayit.getvalue()
        for hassas in ("Deneme Kullanıcı", "/home/deneme", "İş Klasörü", "sentetik-anahtar",
                        "kisi@example.org", "orneksifre", "test-bearer", "parola", "ornek-sir", "bolum"):
            self.assertNotIn(hassas, yazi)
        veri = json.loads(yazi)
        self.assertEqual(veri["kaynak"], "https://example.org/kurlar/kur.xml")
        self.assertEqual(veri["komut"][1], "runs/test/ajan1-t0.json")
        self.assertTrue(veri["komut"][0].startswith("."))

    def test_hazir_profiller_iki_ayar_dosyasinda_da_secilebilir(self):
        komutlar = {
            "vibe": ["vibe-acp"],
            "claude": ["npx", "-y", "@agentclientprotocol/claude-agent-acp"],
            "codex": ["npx", "-y", "@agentclientprotocol/codex-acp"],
        }
        for ad in ("config.json", "config.example.json"):
            yol = KOK / ad
            self.assertFalse(yol.read_bytes().startswith(b"\xef\xbb\xbf"))
            for profil, beklenen in komutlar.items():
                with self.subTest(dosya=ad, profil=profil):
                    komut, ortam = ayarlari_oku(yol, profil)
                    self.assertEqual(komut, beklenen)
                    self.assertEqual(ortam["PYTHONUTF8"], "1")
            self.assertEqual(ayarlari_oku(yol)[0], komutlar["codex"])
            with self.assertRaisesRegex(ValueError, "Bilinmeyen ACP profili"):
                ayarlari_oku(yol, "gecersiz")

    def test_terminal_menusunden_profil_secimi(self):
        with patch("builtins.input", return_value="claude"), patch("builtins.print") as ekran:
            komut, _ = ayarlari_oku(KOK / "config.json", sec=True)
        self.assertEqual(komut, ["npx", "-y", "@agentclientprotocol/claude-agent-acp"])
        ekran.assert_any_call("  vibe — Mistral Vibe", flush=True)

    def test_acp_ortami_venv_pythonunu_once_cozumler(self):
        with tempfile.TemporaryDirectory() as klasor:
            kok = Path(klasor)
            venv_bin = kok / ".venv" / ("Scripts" if os.name == "nt" else "bin")
            venv_bin.mkdir(parents=True)
            (venv_bin / ("python.exe" if os.name == "nt" else "python")).touch()
            with patch("src.cekirdek.KOK", kok), patch.dict(os.environ, {"PATH": "eski-yol"}):
                _, ortam = ayarlari_oku(KOK / "config.json")
            self.assertEqual(ortam["PATH"].split(os.pathsep), [str(venv_bin), "eski-yol"])
            self.assertEqual(ortam["PYTHONUTF8"], "1")

    def test_ayar_araci_degistirir(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "config.json"
            yol.write_text('{"komut":"baska-acp","argumanlar":["--acp"]}', encoding="utf-8")
            self.assertEqual(ayarlari_oku(yol)[0], ["baska-acp", "--acp"])
            yol.write_text('{"komut":"baska-acp","argumanlar":"--acp"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                ayarlari_oku(yol)

    def test_kalici_izin_secilmez(self):
        self.assertEqual(izin_karari([SECENEKLER[1]], True), {"outcome": "cancelled"})

    def test_oturum_akisi_ve_izin_kararlari(self):
        for giris, beklenen_karar in [("e", "bir-defa"), ("h", "reddet"), ("", "reddet")]:
            with self.subTest(giris=giris):
                arac = {"toolCallId": "arac-1", "title": "Örnek dosyayı oku"}
                izin_araci = {**arac, "rawInput": {"command": "Get-Content dosya.json"}}
                mesajlar = [
                    {"id": 1, "result": {"protocolVersion": 1, "agentInfo": {"name": "Test"}}},
                    {"id": 2, "result": {"sessionId": "oturum"}},
                    {"method": "session/request_permission", "id": 25,
                     "params": {"toolCall": izin_araci, "options": SECENEKLER}},
                    {"method": "session/update", "params": {"update": {
                        "sessionUpdate": "tool_call_update", **arac, "status": "completed",
                    }}},
                    {"method": "session/update", "params": {"update": {
                        "sessionUpdate": "agent_message_chunk",
                        "content": {"type": "text", "text": "Yanıt geldi."},
                    }}},
                    {"id": 3, "result": {"stopReason": "end_turn"}},
                ]
                surec = SimpleNamespace(
                    stdin=io.StringIO(), stdout=iter(map(json.dumps, mesajlar)),
                )
                kayit, ekran = io.StringIO(), io.StringIO()
                AcpOturumu(surec, kayit, oku=lambda _: giris, ekran=ekran).calistir("Görev")
                giden = [json.loads(satir) for satir in surec.stdin.getvalue().splitlines()]
                self.assertEqual([m["method"] for m in giden[:3]],
                                 ["initialize", "session/new", "session/prompt"])
                self.assertEqual(giden[3]["id"], 25)
                self.assertEqual(giden[3]["result"]["outcome"]["optionId"], beklenen_karar)
                self.assertIn("Yanıt geldi.", ekran.getvalue())
                olaylar = [json.loads(satir) for satir in kayit.getvalue().splitlines()]
                self.assertEqual(olaylar[3]["komut"], "Get-Content dosya.json")
                self.assertEqual(olaylar[-1]["neden"], "end_turn")
                self.assertTrue(all(o["zaman"].endswith("+00:00") for o in olaylar))
