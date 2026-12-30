import json
from pathlib import Path
import re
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
