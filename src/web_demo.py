"""Ders demosu için yerel tarayıcı arayüzü."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import signal
from time import monotonic
from .panel_durum import denetle, baglanti, izler
from .ci_durum import ci_durum
from pathlib import Path
import re
from secrets import token_urlsafe
import subprocess
from threading import Lock, Thread
from urllib.parse import urlsplit
import webbrowser

from .kayit_gizlilik import guvenli_ortam, kayit_verisini_temizle
from .senaryo import senaryo


def windows_is_grubu(surec):
    """Çekirdeği ve sonradan açacağı süreçleri tek Windows Job içinde tut."""
    import ctypes
    from ctypes.wintypes import BOOL, DWORD, HANDLE

    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateJobObjectW.argtypes = (ctypes.c_void_p, ctypes.c_wchar_p)
    api.CreateJobObjectW.restype = HANDLE
    api.AssignProcessToJobObject.argtypes = (HANDLE, HANDLE)
    api.AssignProcessToJobObject.restype = BOOL
    api.TerminateJobObject.argtypes = (HANDLE, DWORD)
    api.TerminateJobObject.restype = BOOL
    api.CloseHandle.argtypes = (HANDLE,)
    grup = api.CreateJobObjectW(None, None)
    if not grup:
        return None
    # Popen süreç tutamacının sahibidir. Yalnızca grup tutamacını kapatırız.
    if not api.AssignProcessToJobObject(grup, int(surec._handle)):
        api.CloseHandle(grup)
        return None
    return api, grup


GOREV = "TCMB USD ve EUR alış kurlarını sentetik banka işlemleriyle analiz edip denetle"
ARACLAR = {"codex", "vibe", "claude"}
CIKTI = re.compile(r"(?:ajan[1-3]|rapor)-t[0-2]\.json|oturum\.jsonl")


class Demo:
    def __init__(self, kok, python, ortam):
        self.kok, self.python, self.ortam = kok, python, ortam
        self.kilit = Lock()
        self.surec = None
        self.grup = None
        self.oturum = None
        self.cikis = None
        self.mesajlar = []
        self.yanitlanan = 0
        self.ayar = None
        self.baslangic = self.bitis = None
        self.sayac = {"toplam":0, "tamam":0, "hata":0, "iptal":0}
        self.arac_durum = {}
        self.iptal = False
        self.sistem = denetle(self.kok)

    def baslat(self, arac, red, gorev=GOREV, ayarlar=None):
        if not isinstance(gorev, str) or not 1 <= len(gorev.strip()) <= 1000 or "\0" in gorev:
            raise ValueError("Görev 1–1000 karakter olmalı.")
        if ayarlar is None:
            ayarlar = {}
        senaryo(ayarlar)
        if arac not in ARACLAR:
            raise ValueError("Geçersiz ACP aracı.")
        if kayit_verisini_temizle(gorev, self.kok, self.ortam) != gorev:
            raise ValueError("Görev kişisel yol veya gizli bilgi içeriyor. Bu alanları kaldırın.")
        with self.kilit:
            if self.surec is not None and self.cikis is None:
                raise ValueError("Bir koşu zaten açık.")
            komut = [str(self.python), "-u", str(self.kok / "src" / "cekirdek.py"),
                     "--arac", arac, "--zincir", "--gorev=" + gorev.strip(),
                     "--senaryo", json.dumps(ayarlar, ensure_ascii=True)]
            if red:
                komut.append("--denetim-red-demosu")
            surec = subprocess.Popen(
                komut, cwd=self.kok, start_new_session=os.name != "nt", env={**guvenli_ortam(self.ortam), "GRUP_C_WEB": "1"},
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                encoding="utf-8", errors="replace",
            )
            self.grup = windows_is_grubu(surec) if os.name == "nt" else None
            self.baslangic, self.bitis = monotonic(), None
            self.iptal = False
            self.sayac["toplam"] += 1
            self.ayar = {k: ayarlar[k] for k in ("tutar","carpan","oran","ekler") if k in ayarlar}
            self.ayar.update(arac=arac, gorev=gorev.strip())
            self.surec, self.oturum, self.cikis = surec, None, None
            self.mesajlar, self.yanitlanan = [], 0
            Thread(target=self.oku, args=(surec,), daemon=True).start()

    def durdur(self):
        with self.kilit:
            if not self.surec or self.surec.poll() is not None:
                return
            if os.name == "nt":
                if not self.grup or not self.grup[0].TerminateJobObject(self.grup[1], 1):
                    sonuc = subprocess.run(["taskkill", "/PID", str(self.surec.pid), "/T", "/F"],
                                           capture_output=True, timeout=10)
                    if sonuc.returncode and self.surec.poll() is None:
                        raise ValueError("Zincir durdurulamadı.")
                self.surec.wait(timeout=5)
            else:
                os.killpg(self.surec.pid, signal.SIGTERM)
                try:
                    self.surec.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(self.surec.pid, signal.SIGKILL)
            self.iptal = True
            self.mesajlar.append("Koşu kullanıcı tarafından durduruldu.")

    def oku(self, surec):
        with surec.stdout:
            for satir in surec.stdout:
                with self.kilit:
                    self.mesajlar.append(kayit_verisini_temizle(satir.rstrip(), self.kok, self.ortam))
                    self.mesajlar = self.mesajlar[-80:]
                    if satir.startswith("Oturum kaydı: "):
                        dosya = (self.kok / satir.split(": ", 1)[1].strip()).resolve()
                        if dosya.name == "oturum.jsonl" and dosya.parent.parent == self.kok / "runs":
                            self.oturum = dosya.parent
        sonuc = surec.wait()
        with self.kilit:
            surec.stdin.close()
            if self.grup:
                self.grup[0].CloseHandle(self.grup[1])
                self.grup = None
            self.cikis = sonuc
            self.bitis = monotonic()
            olaylar = self.olaylar()
            onay = any(o.get("olay")=="zincir_bitti" and o.get("durum")=="onay" for o in olaylar)
            hedef = "iptal" if self.iptal else "tamam" if sonuc==0 and onay else "hata"
            self.sayac[hedef] += 1
            arac = self.ayar["arac"]
            self.arac_durum[arac] = ("Hazır" if self.iptal else
                baglanti(olaylar,self.mesajlar,False,sonuc))

    def olaylar(self):
        if not self.oturum:
            return []
        dosya = self.oturum / "oturum.jsonl"
        if not dosya.is_file():
            return []
        # Son satır UTF-8 karakterinin ortasında bile olabilir.
        return [json.loads(satir) for satir in dosya.read_bytes().split(b"\n")[:-1] if satir]

    def bekleyen_izin(self, olaylar):
        istekler = [olay for olay in olaylar if olay.get("olay") == "izin_istegi"]
        kararlar = sum(olay.get("olay") == "izin_karari" for olay in olaylar)
        if self.cikis is None and len(istekler) > max(kararlar, self.yanitlanan):
            return {**istekler[-1], "sira": len(istekler), "oturum":self.oturum.name}

    def izin_ver(self, sira, onay, oturum=None):
        with self.kilit:
            izin = self.bekleyen_izin(self.olaylar())
            if not izin or izin["sira"] != sira or (oturum is not None and izin["oturum"] != oturum):
                raise ValueError("Bu izin isteği artık açık değil.")
            if onay and "secenekler" in izin and "allow_once" not in izin["secenekler"]:
                raise ValueError("Araç tek kullanımlık izin sunmadı.")
            self.surec.stdin.write("e\n" if onay else "h\n")
            self.surec.stdin.flush()
            self.yanitlanan = sira

    def durum(self):
        with self.kilit:
            olaylar = self.olaylar()
            ilgili = {"ajan_basladi", "ara_dosya", "red_zarfi", "zincir_bitti"}
            dosyalar = {}
            if self.oturum:
                for dosya in self.oturum.glob("*.json"):
                    if CIKTI.fullmatch(dosya.name):
                        try:
                            dosyalar[dosya.name] = json.loads(dosya.read_text(encoding="utf-8"))
                        except (json.JSONDecodeError, UnicodeDecodeError):
                            continue
            baslangic = next((o for o in olaylar if o.get("olay") == "zincir_basladi"), {})
            calisiyor = self.surec is not None and self.cikis is None
            durumlar = self.arac_durum.copy()
            if calisiyor:
                durumlar[self.ayar["arac"]] = baglanti(olaylar,self.mesajlar,True,None)
            sure = int((self.bitis or monotonic())-self.baslangic) if self.baslangic else 0
            return {"sistem": self.sistem, "sayac":self.sayac.copy(), "sure":sure,
                    "baglantilar":durumlar,"izler":izler(olaylar),"iptal":self.iptal,
                    "mod":baslangic.get("mod"), "ayar": self.ayar, "tamDenetim": baslangic.get("tam_hesaplama_denetimi") is True,
                    "calisiyor": self.surec is not None and self.cikis is None,
                    "cikis": self.cikis, "izin": self.bekleyen_izin(olaylar),
                    "olaylar": [olay for olay in olaylar if olay.get("olay") in ilgili],
                    "dosyalar": dosyalar, "oturum": self.oturum.name if self.oturum else None,
                    "mesajlar": self.mesajlar[:]}


def sun(kok, python, ortam, port, tarayici=True):
    demo = Demo(kok.resolve(), python, ortam)
    token = token_urlsafe(32)
    sayfa = (Path(__file__).with_name("web_demo.html")).read_text(encoding="utf-8")
    for uzanti in ("css", "js"):
        parca = Path(__file__).with_name(f"ajan2_panel.{uzanti}").read_text(encoding="utf-8")
        sayfa = sayfa.replace(f"/* ajan2_panel.{uzanti} */", parca)
    for dosya in ("tcmb.css", "tcmb.js", "sunum.css", "denetim.js", "merkez.css", "merkez.js"):
        icerik = Path(__file__).with_name(dosya).read_text(encoding="utf-8")
        sayfa = sayfa.replace("__" + dosya + "__", icerik)
    sayfa = sayfa.replace("__DEMO_TOKEN__", token).encode()

    class Istek(BaseHTTPRequestHandler):
        def yanit(self, veri, tur="application/json; charset=utf-8", kod=200):
            self.send_response(kod)
            self.send_header("Content-Type", tur)
            self.send_header("Content-Length", str(len(veri)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(veri)

        def json_yanit(self, veri, kod=200):
            self.yanit(json.dumps(veri, ensure_ascii=False).encode(), kod=kod)

        def guvenli(self):
            return self.headers.get("Host") in {f"localhost:{self.server.server_port}",
                                                 f"127.0.0.1:{self.server.server_port}"}

        def do_GET(self):
            if not self.guvenli():
                return self.send_error(403)
            yol = urlsplit(self.path).path
            if yol == "/":
                return self.yanit(sayfa, "text/html; charset=utf-8")
            if yol == "/api/durum":
                return self.json_yanit(demo.durum())
            if yol == "/api/oturum":
                with demo.kilit:
                    if demo.oturum:
                        return self.yanit((demo.oturum / "oturum.jsonl").read_bytes(),
                                          "text/plain; charset=utf-8")
            self.send_error(404)

        def do_POST(self):
            if not self.guvenli() or self.headers.get("X-Demo-Token") != token:
                return self.send_error(403)
            try:
                boyut = int(self.headers.get("Content-Length", "0"))
                if not 0 < boyut <= 16384:
                    raise ValueError("Geçersiz istek boyutu.")
                veri = json.loads(self.rfile.read(boyut))
                if not isinstance(veri, dict):
                    raise ValueError("Geçersiz istek.")
                if self.path == "/api/ci":
                    return self.json_yanit(ci_durum(demo.kok))
                if self.path == "/api/baslat" and veri.get("arac") in ARACLAR:
                    demo.baslat(veri["arac"], veri.get("red") is True,
                                veri.get("gorev", GOREV), veri.get("ayarlar"))
                elif self.path == "/api/durdur":
                    demo.durdur()
                elif (self.path == "/api/izin" and type(veri.get("onay")) is bool
                      and isinstance(veri.get("oturum"), str) and type(veri.get("sira")) is int):
                    demo.izin_ver(veri["sira"], veri["onay"], veri["oturum"])
                else:
                    raise ValueError("Geçersiz demo işlemi.")
            except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as hata:
                return self.json_yanit({"hata": kayit_verisini_temizle(str(hata),demo.kok,demo.ortam)}, 400)
            self.json_yanit({"tamam": True})

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Istek) as sunucu:
        adres = f"http://localhost:{sunucu.server_port}/"
        print(f"VBA Bankacılık ders demosu: {adres}", flush=True)
        if tarayici:
            webbrowser.open(adres)
        try:
            sunucu.serve_forever()
        finally:
            demo.durdur()
