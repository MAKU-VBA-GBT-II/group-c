import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from src.cekirdek import AcpOturumu, ayarlari_oku, izin_karari


SECENEKLER = [
    {"kind": "allow_once", "optionId": "bir-defa"},
    {"kind": "allow_always", "optionId": "daima"},
    {"kind": "reject_once", "optionId": "reddet"},
]


class CekirdekTest(unittest.TestCase):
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
