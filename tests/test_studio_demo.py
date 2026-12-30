import json
import hashlib
from tempfile import TemporaryDirectory
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from io import BytesIO
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"soft-fintech"))
import server
from bank import project
from reports import tables, workbook


class StudioDemoTest(unittest.TestCase):
    def setUp(self):
        mock = patch.object(server, 'sessions', return_value={})
        mock.start();self.addCleanup(mock.stop)

    def test_approval_requires_matching_analysis_envelope_and_report(self):
        source=ROOT/"runs/20261230T192846939798Z-018ac1b0"
        with TemporaryDirectory() as tmp:
            folder=shutil.copytree(source,Path(tmp).resolve()/"runs"/source.name)
            server.sessions.return_value={folder.name:folder}
            log=folder/"oturum.jsonl"
            events=list(map(json.loads,log.read_bytes().splitlines()))
            self.assertTrue(server.snapshot(folder.name,True)["summary"]["complete"])

            def rejected(records):
                log.write_text("".join(json.dumps(e)+"\n" for e in records),encoding="utf8")
                state=server.snapshot(folder.name,True)
                self.assertFalse(state["summary"]["complete"])
                self.assertNotEqual(state["summary"]["status"],"onay")
                for kind in ("pdf","xlsx"):
                    with self.assertRaisesRegex(ValueError,"Kanıt"):
                        server.export(state,kind)

            for name in ("ajan2-t0.json","ajan3-t0.json","rapor-t0.json"):
                with self.subTest(missing=name):
                    rejected([e for e in events if not (e["olay"]=="ara_dosya"
                              and e["yol"].endswith(name))])
            for name in ("ajan3-t0.json","rapor-t0.json"):
                with self.subTest(changed=name):
                    path=folder/name
                    obj=json.loads(path.read_bytes())
                    if name.startswith("ajan3"):
                        obj={"durum":"red"}
                    else:
                        obj["islemler"][0]["gerekce"]="Değiştirilmiş gerekçe"
                    path.write_bytes(json.dumps(obj).encode())
                    digest=hashlib.sha256(path.read_bytes()).hexdigest()
                    rejected([dict(e,sha256=digest) if e.get("yol","").endswith(name) else e
                              for e in events])
                    shutil.copyfile(source/name,path)

    def test_login_per_attempt_and_role(self):
        def event(kind, **fields):
            return dict(olay=kind, ajan="ajan2", zaman="2026-12-30T19:16:00+00:00", **fields)

        start=[event("ajan_basladi"), event("baglanti", acp_araci="codex"),
               event("baglanti_hatasi", gerekce="Login required")]
        agents=server.measures(start, False)
        self.assertIn("codex login", agents[1]["login"])
        self.assertIsNone(agents[0]["login"])
        fallback=start+[event("baglanti", acp_araci="claude")]
        self.assertIsNone(server.measures(fallback, True)[1]["error"])
        failed=fallback+[event("baglanti_hatasi", gerekce="Authentication failed")]
        self.assertIn("/login", server.measures(failed, False)[1]["login"])
        success=fallback+[event("initialize", acp_araci="claude"),event("ara_dosya")]
        self.assertIsNone(server.measures(success, False)[1]["login"])
        vibe=start+[event("baglanti", acp_araci="vibe"),
                    event("adaptor_stderr", asama="calisma", metin="Missing API key for mistral provider")]
        error=event("baglanti_hatasi", gerekce="ACP bağlantısı kesildi")
        self.assertIn("Mistral", server.measures(vibe+[error], False)[1]["login"])
        self.assertIsNone(server.measures(fallback+[error], False)[1]["login"])
        for cause in (event("izin_zaman_asimi"),event("acp_zaman_asimi"),
                      event("izin_karari", karar="red"),event("adaptor_kapandi", zaman_asimi=True)):
            with self.subTest(cause=cause):
                self.assertIsNone(server.measures(vibe+[cause,error], False)[1]["login"])

    def test_vibe_guidance_preserves_role_command(self):
        with patch.object(sys,"argv",["worker.py","codex","vibe","claude","all","",""]), patch.object(sys,"path",sys.path.copy()):
            import worker
        for script in worker.chain.BETIKLER.values():
            command=f'python {script} --cikti runs/test/out.json'
            prompt=worker.role_prompt("vibe",command,["Rol belgesi"])
            self.assertIn(str(worker.ROOT),prompt)
            self.assertIn("ls, find veya pwd",prompt)
            self.assertIn("tek seferlik izin",prompt)
            self.assertTrue(prompt.endswith(command))
            self.assertEqual(prompt.count(command),1)
            self.assertNotIn("ls, find",worker.role_prompt("codex",command,[]))

    @unittest.skipUnless(shutil.which("node"), "Node.js gerekli")
    def test_permission_label(self):
        studio=(ROOT/"soft-fintech/studio.js").read_text(encoding="utf-8")
        visuals=(ROOT/"soft-fintech/visuals.js").read_text(encoding="utf-8")
        code=visuals+studio[studio.index("function permissionText"):studio.index("function elapsed")]
        code+="""
        const assert=require('node:assert/strict')
        const p={ajan:'ajan2',acp_araci:'vibe',seq:9,zaman:'2026-12-30T19:16:00Z',saniye:11.79}
        const now=Date.parse(p.zaman)/1000
        assert.equal(permissionText(p,now+2),'Ajan 2 · Mistral Vibe · İzin #9 · Yaklaşık 10 sn kaldı')
        assert.ok(permissionText(p,now+15).endsWith('0 sn kaldı'))
        assert.ok(!permissionText({...p,zaman:'?'},now).includes('sn kaldı'))
        assert.ok(!permissionText({...p,saniye:null},now).includes('sn kaldı'))
        """
        subprocess.run(["node","-"],input=code,encoding="utf-8",check=True)

    def test_default_demo_is_recomputed_from_real_sample(self):
        s = server.snapshot(full=True)
        self.assertEqual(s["session"], server.DEMO_ID)
        self.assertTrue(s["demo"])
        rows = s["transactions"]
        self.assertEqual(len(rows),500)
        self.assertEqual(s["counts"],{"piyasa_ile_uyumlu":433,"inceleme_gerekli":67})
        self.assertEqual(sum(round(r["tutar_try"]["deger"]*100) for r in rows),26887139692)
        review = [r for r in rows if r["analiz_sonucu"]=="inceleme_gerekli"]
        self.assertEqual(sum(round(r["tutar_try"]["deger"]*100) for r in review),7231337199)
        self.assertEqual([r["islem_id"] for r in review[:6]],["SAML-341","SAML-411","SAML-574","SAML-957","SAML-1316","SAML-1481"])
        self.assertEqual(s["summary"]["audit"]["count"],500)
        self.assertEqual(len(s["summary"]["transfers"]),9)
        self.assertAlmostEqual(s["summary"]["stop"]-s["summary"]["start"],201.9,places=3)
        self.assertEqual(s["summary"]["amounts"]["median"],455631.55)
        self.assertEqual(s["summary"]["amounts"]["mean"],537742.79)
        self.assertEqual(s["sample"]["sha"],"e315912a7b6f404dbb18c941b360a61d1e0a9e644e1d8e6ed1f61d48df7da99e")
        self.assertTrue(all(e.get("demo") for e in s["events"]))

    def test_native_currency_projection_does_not_change_decision(self):
        row={"islem_id":"X","doviz_cinsi":"USD","doviz_tutari":{"deger":100},
             "referans_kur":{"deger":50},"analiz_sonucu":"piyasa_ile_uyumlu",
             "hesaplama_denetimi":{"islem_esigi":"200","gecmis_medyan":"40","onceki_kur":{"deger":49}}}
        project([row],b"",{"--usd-esigi":"100","--medyan-carpani":"3"},[])
        self.assertEqual(row["tutar_try"]["deger"],5000)
        self.assertEqual(row["limit"],"10000.00")
        self.assertEqual(row["nativeThreshold"],"200")
        self.assertEqual(row["analiz_sonucu"],"piyasa_ile_uyumlu")
        self.assertEqual(row["prior"],49)

    def test_excel_structure(self):
        s=server.snapshot(full=True)
        sheets=tables(s)
        self.assertEqual(len(sheets["İşlemler"]),501)
        self.assertEqual(len(sheets["İnceleme"]),68)
        with ZipFile(BytesIO(workbook(sheets))) as z:
            self.assertIsNone(z.testzip())
            self.assertIn("xl/workbook.xml",z.namelist())

    def test_http_routes_and_token(self):
        with server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler) as http:
            http.host=f"127.0.0.1:{http.server_port}"
            thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
            base="http://"+http.host+"/"
            try:
                html=urlopen(base).read()
                self.assertIn(b"Multi-Agent Banking Intelligence",html)
                token=re.search(rb'name="token" content="([a-f0-9]+)"',html)[1].decode()
                with self.assertRaises(HTTPError) as error:
                    urlopen(base+"state")
                self.assertEqual(error.exception.code,403)
                def get(path):
                    return json.load(urlopen(Request(base+path,headers={"X-Center":token})))
                self.assertTrue(get("state")["demo"])
                self.assertEqual(len(get("rows")),500)
                for asset in ("studio.js","visuals.js","studio.css"):
                    with urlopen(base+asset) as response:
                        self.assertEqual(response.status,200)
            finally:
                http.shutdown();thread.join()
