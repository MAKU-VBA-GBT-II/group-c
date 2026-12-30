"""Zed ACP terminal istemcisi ve üç ajanlı iş zinciri."""

import argparse
from hashlib import sha256
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from queue import Queue, Empty
from threading import Thread
from time import monotonic

if __package__:
    from .senaryo import senaryo
    from .kayit_gizlilik import guvenli_ortam, depo_yolunu_kisalt, kayit_verisini_temizle
else:
    from senaryo import senaryo
    from kayit_gizlilik import guvenli_ortam, depo_yolunu_kisalt, kayit_verisini_temizle


KOK = Path(__file__).resolve().parents[1]
DEMO_GOREVI = (
    "Depo kökündeki data/ornek-ajan1.json dosyasını terminal komutuyla oku. "
    "Dosyadaki veri türünü, döviz kodlarını ve piyasa olaylarının sayısını "
    "Türkçe özetle. Yalnızca bu dosyayı oku, hiçbir dosyaya yazma. "
    "Komut için izin reddedilirse tekrar deneme ve bunu bildir."
)
def izin_demo_gorevi(windows, codex):
    komut = ("Get-Content -Raw -LiteralPath data/ornek-ajan1.json" if windows
             else "cat -- data/ornek-ajan1.json")
    codex_talimati = ("Codex shell_command aracında sandbox_permissions=require_escalated kullan. "
                       if codex else "")
    return ("Bu bir ACP izin ekranı demosu. Tek terminal çağrısı için önce bir defalık ACP izni iste. "
            + codex_talimati + f"Yalnızca şu komutu çalıştır: {komut}. "
            "İzin verilirse veri türünü, döviz kodlarını ve piyasa olayı sayısını Türkçe yaz. "
            "İzin reddedilirse tekrar deneme ve bildir. Hiçbir dosyaya yazma.")


def yerel_yollari_kisalt(metin):
    return depo_yolunu_kisalt(metin, KOK)


def terminal_utf8():
    for akis in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")


def venv_python():
    return KOK / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def acp_programini_bul(komut, yol, windows):
    adaylar = ("npx.cmd", "npx.exe") if windows and komut.lower() == "npx" else (komut,)
    for aday in adaylar:
        program = shutil.which(aday, path=yol)
        if program:
            return program
    raise FileNotFoundError(f"ACP programı bulunamadı: {komut}. Kurulum belgesine bak.")


def profil_sec(ayar, arac, sec):
    profiller = ayar.get("profiller")
    if profiller is None:
        if arac or sec:
            raise ValueError("Bu ayar dosyası araç profili tanımlamıyor.")
        return ayar
    if not isinstance(profiller, dict) or not profiller:
        raise ValueError("'profiller' boş olmayan bir nesne olmalı.")
    varsayilan = ayar.get("varsayilan")
    if sec:
        print("ACP araçları:", flush=True)
        for kimlik, profil in profiller.items():
            ad = profil.get("ad", kimlik) if isinstance(profil, dict) else kimlik
            print(f"  {kimlik} — {ad}", flush=True)
        arac = input(f"Araç [{varsayilan}]: ").strip() or varsayilan
    kimlik = arac if arac is not None else varsayilan
    if not isinstance(kimlik, str) or kimlik not in profiller:
        raise ValueError(f"Bilinmeyen ACP profili: {kimlik}. Seçenekler: {', '.join(profiller)}")
    return profiller[kimlik]


def ayarlari_oku(yol, arac=None, *, sec=False):
    ayar = json.loads(yol.read_text(encoding="utf-8-sig"))
    if not isinstance(ayar, dict):
        raise ValueError("Ayar dosyası bir JSON nesnesi olmalı.")
    ayar = profil_sec(ayar, arac, sec)
    if not isinstance(ayar, dict) or not isinstance(ayar.get("komut"), str):
        raise ValueError("Ayar dosyasında 'komut' bir metin olmalı.")
    komut = ayar["komut"].strip()
    argumanlar = ayar.get("argumanlar", [])
    ortam = ayar.get("ortam", {})
    if not komut or not isinstance(argumanlar, list) or not all(
        isinstance(deger, str) for deger in argumanlar
    ):
        raise ValueError("Komut boş olamaz ve 'argumanlar' metin listesi olmalı.")
    if not isinstance(ortam, dict) or not all(isinstance(v, str) for v in ortam.values()):
        raise ValueError("'ortam' değerleri metin olmalı.")
    ortam = guvenli_ortam({**os.environ, **ortam})
    ortam["PYTHONUTF8"] = "1"
    ortam["PYTHONIOENCODING"] = "utf-8"
    python = venv_python()
    if python.is_file():
        venv_bin = python.parent
        yol = ortam.get("PATH")
        ortam["PATH"] = os.pathsep.join([str(venv_bin), yol] if yol else [str(venv_bin)])
        ortam.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(KOK / ".venv" / "playwright-browsers"))
    return [komut, *argumanlar], ortam


def izin_karari(secenekler, izin_ver):
    tur = "allow_once" if izin_ver else "reject_once"
    for secenek in secenekler:
        if secenek["kind"] == tur:
            return {"outcome": "selected", "optionId": secenek["optionId"]}
    return {"outcome": "cancelled"}


def olay_yaz(kayit, olay, *, ortam=None, **alanlar):
    satir = dict(zaman=datetime.now(timezone.utc).isoformat(), olay=olay, **alanlar)
    print(json.dumps(kayit_verisini_temizle(satir, KOK, ortam), ensure_ascii=False),
          file=kayit, flush=True)


def arac_ayrintilari(arac):
    alanlar = {}
    girdi = arac.get("rawInput")
    if isinstance(girdi, dict):
        for anahtar, etiket in (("command", "komut"), ("url", "sayfa"), ("path", "yol"),
                                ("script", "betik")):
            deger = girdi.get(anahtar)
            if isinstance(deger, str):
                alanlar[etiket] = yerel_yollari_kisalt(deger)
            elif anahtar == "command" and isinstance(deger, list):
                alanlar[etiket] = [yerel_yollari_kisalt(parca) for parca in deger
                                   if isinstance(parca, str)]
    konumlar = [yerel_yollari_kisalt(konum["path"]) for konum in arac.get("locations") or []
                if isinstance(konum.get("path"), str)]
    if konumlar:
        alanlar["konumlar"] = konumlar
    meta = arac.get("_meta")
    terminal = meta.get("terminal_exit") if isinstance(meta, dict) else None
    for sonuc in (terminal, arac.get("rawOutput"), arac):
        if not isinstance(sonuc, dict):
            continue
        for anahtar in ("exit_code", "exitCode"):
            kod = sonuc.get(anahtar)
            if type(kod) is int:
                alanlar["arac_cikis_kodu"] = kod
                return alanlar
    return alanlar


class AcpOturumu:
    def __init__(self, surec, kayit, oku=input, ekran=sys.stdout, baglam=None, ortam=None):
        self.surec = surec
        self.kayit = kayit
        self.oku = oku
        self.ekran = ekran
        self.zaman_asimi = False
        self.son_id = 0
        self.sure = float((ortam or {}).get("GRUP_C_ACP_TIMEOUT", "300"))
        self.izin_suresi = float((ortam or {}).get("GRUP_C_IZIN_TIMEOUT", "300"))
        if not 0 < self.izin_suresi <= 3600:
            raise ValueError("GRUP_C_IZIN_TIMEOUT 0 ile 3600 saniye arasında olmalı.")
        if not math.isfinite(self.sure) or not 0 < self.sure <= 86400:
            raise ValueError("GRUP_C_ACP_TIMEOUT 0 ile 86400 saniye arasında olmalı.")
        self.satirlar = Queue()
        self.okuyucu = Thread(target=self.akis_oku, daemon=True)
        self.baglam = baglam or {}
        self.ortam = ortam
        self.izin_reddi = False
        self.arac_izleri = {}
        self.onaylanan_komutlar = {}

    def yaz(self, olay, **alanlar):
        olay_yaz(self.kayit, olay, ortam=self.ortam, **{**self.baglam, **alanlar})

    def gonder(self, mesaj):
        print(json.dumps({"jsonrpc": "2.0", **mesaj}), file=self.surec.stdin, flush=True)

    def akis_oku(self):
        try:
            for satir in self.surec.stdout:
                self.satirlar.put(satir)
        finally:
            self.satirlar.put(None)

    def istek(self, metot, parametreler):
        if self.zaman_asimi:
            raise TimeoutError("Süresi dolmuş ACP oturumu yeniden kullanılamaz.")
        if not self.son_id:
            self.okuyucu.start()
        self.son_id += 1
        istek_id = self.son_id
        self.gonder({"id": istek_id, "method": metot, "params": parametreler})
        bitis = monotonic() + self.sure
        while True:
            try:
                kalan = bitis - monotonic()
                if kalan <= 0:
                    raise Empty
                satir = self.satirlar.get(timeout=kalan)
                if monotonic() >= bitis:
                    raise Empty
            except Empty:
                self.zaman_asiminda_kapat(metot)
                raise TimeoutError(f"{metot} zaman aşımına uğradı.") from None
            if satir is None:
                break
            mesaj = json.loads(satir)
            if "method" in mesaj:
                try:
                    self.gelen_mesaj(mesaj, bitis)
                except TimeoutError:
                    self.zaman_asiminda_kapat(metot if monotonic() >= bitis else None)
                    raise
            elif mesaj.get("id") == istek_id:
                if "error" in mesaj:
                    raise RuntimeError(f"{metot} başarısız: {mesaj['error'].get('message')}")
                return mesaj["result"]
        raise RuntimeError(f"Adaptör {metot} yanıtından önce bağlantıyı kapattı.")

    def zaman_asiminda_kapat(self, metot):
        self.zaman_asimi = True
        if metot:
            self.yaz("acp_zaman_asimi", metot=metot, saniye=self.sure)
        if self.surec.poll() is None:
            self.surec.terminate()
            try:
                self.surec.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.surec.kill()
                self.surec.wait()

    def izin_bekle(self, son_an):
        # Geç gelen yanıt yalnız bu isteğin kuyruğuna yazılabilir.
        yanit = Queue()

        def sor():
            try:
                if self.oku is input and (self.ortam or {}).get("GRUP_C_WEB") == "1":
                    # Panel borusunda beklerken Python kapanışında stdin kilidi tutma.
                    with os.fdopen(os.dup(sys.stdin.fileno()), "rb", buffering=0) as boru:
                        yanit.put(boru.readline(4) in (b"e\n", b"e\r\n"))
                else:
                    yanit.put(self.oku("Bir kez izin ver? [e/H] ").strip().lower() == "e")
            except (EOFError, OSError):
                yanit.put(False)

        if monotonic() >= son_an:
            return None
        Thread(target=sor, daemon=True).start()
        try:
            karar = yanit.get(timeout=max(0, son_an - monotonic()))
            return karar if monotonic() < son_an else None
        except Empty:
            return None

    def gelen_mesaj(self, mesaj, bitis=None):
        metot = mesaj["method"]
        parametreler = mesaj.get("params", {})
        if metot == "session/request_permission" and "id" in mesaj:
            arac = parametreler["toolCall"]
            arac_id = arac["toolCallId"]
            onceki_iz = self.arac_izleri.get(arac_id, {})
            baslik = arac.get("title") or onceki_iz.get("baslik") or "Araç çağrısı"
            print(f"\nİzin isteği: {kayit_verisini_temizle(baslik, KOK, self.ortam)}", file=self.ekran, flush=True)
            ham_girdi = arac.get("rawInput")
            if ham_girdi is not None:
                print(json.dumps(kayit_verisini_temizle(ham_girdi, KOK, self.ortam), ensure_ascii=False), file=self.ekran, flush=True)
            iz = {"arac_id": arac_id, "baslik": yerel_yollari_kisalt(baslik)}
            iz.update(arac_ayrintilari(arac))
            if "komut" not in iz and "komut" in onceki_iz:
                iz["komut"] = onceki_iz["komut"]
                if self.baglam:
                    print(json.dumps({"command": kayit_verisini_temizle(iz["komut"], KOK, self.ortam)}, ensure_ascii=False),
                          file=self.ekran, flush=True)
            if self.baglam:
                self.arac_izleri.setdefault(arac_id, {}).update(iz)
            secenekler = [o["kind"] for o in parametreler["options"]
                          if o.get("kind") in ("allow_once", "reject_once")]
            bekleme_baslangici = monotonic()
            son_an = bekleme_baslangici + self.izin_suresi
            if bitis is not None:
                son_an = min(son_an, bitis)
            sure = max(0, son_an - bekleme_baslangici)
            self.yaz("izin_istegi", secenekler=secenekler, saniye=sure, **iz)
            izin_ver = self.izin_bekle(son_an)
            bekleme = monotonic() - bekleme_baslangici
            karar = ({"outcome":"cancelled"} if izin_ver is None
                     else izin_karari(parametreler["options"], izin_ver))
            try:
                self.gonder({"id": mesaj["id"], "result": {"outcome": karar}})
            except BrokenPipeError:
                if izin_ver is not None:
                    raise
            sonuc = "iptal" if karar["outcome"] == "cancelled" else (
                "izin" if izin_ver else "red"
            )
            self.izin_reddi |= sonuc != "izin"
            if sonuc == "izin" and "komut" in iz:
                self.onaylanan_komutlar[arac_id] = iz["komut"]
            self.yaz("izin_karari", arac_id=arac_id, karar=sonuc, bekleme_sn=round(bekleme, 3), **karar)
            if izin_ver is None:
                self.yaz("izin_zaman_asimi", arac_id=arac_id, saniye=sure)
                raise TimeoutError("İzin süresi doldu. Komut çalıştırılmadı.")
            if self.baglam:
                print(f"İzin kararı: {sonuc}", file=self.ekran, flush=True)
        elif "id" in mesaj:
            self.gonder({"id": mesaj["id"], "error": {"code": -32601, "message": "Method not found"}})
        elif metot == "session/update":
            self.guncelleme(parametreler["update"])

    def guncelleme(self, guncelleme):
        tur = guncelleme["sessionUpdate"]
        if tur == "agent_message_chunk":
            icerik = guncelleme["content"]
            if icerik["type"] == "text":
                print(kayit_verisini_temizle(icerik["text"], KOK, self.ortam), end="", file=self.ekran, flush=True)
        elif tur in {"tool_call", "tool_call_update"}:
            alanlar = {"arac_id": guncelleme["toolCallId"], **arac_ayrintilari(guncelleme)}
            for anahtar, etiket in (("title", "baslik"), ("kind", "arac_turu"), ("status", "durum")):
                if anahtar in guncelleme:
                    alanlar[etiket] = guncelleme[anahtar]
            if "baslik" in alanlar:
                print(f"\n[Araç] {kayit_verisini_temizle(alanlar['baslik'], KOK, self.ortam)}", file=self.ekran, flush=True)
                alanlar["baslik"] = yerel_yollari_kisalt(alanlar["baslik"])
            self.arac_izleri.setdefault(alanlar["arac_id"], {}).update(alanlar)
            self.yaz(tur, **alanlar)

    def onaylanan_betik_komutlari(self, betik):
        komutlar = {}
        for arac_id, komut in self.onaylanan_komutlar.items():
            metin = " ".join(komut) if isinstance(komut, list) else komut
            metin = metin.replace(chr(92), "/")
            if betik in metin:
                komutlar[arac_id] = metin
        return komutlar

    def calistir(self, gorev):
        tanitim = self.istek("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        if tanitim["protocolVersion"] != 1:
            raise RuntimeError("Adaptör ACP protokol sürümü 1'i kabul etmedi.")
        bilgi = tanitim.get("agentInfo") or {}
        if "ajan" in self.baglam:
            self.yaz("initialize", protokol=1, adaptor=bilgi.get("name"), surum=bilgi.get("version"))
        else:
            self.yaz("initialize", protokol=1, ajan=bilgi.get("name"), surum=bilgi.get("version"))
        oturum = self.istek("session/new", {"cwd": str(KOK), "mcpServers": []})
        oturum_id = oturum["sessionId"]
        self.yaz("session/new", **({"acp_oturum": oturum_id} if self.baglam else {}))
        self.yaz("session/prompt")
        sonuc = self.istek("session/prompt", {
            "sessionId": oturum_id,
            "prompt": [{"type": "text", "text": gorev}],
        })
        self.yaz("oturum_bitti", neden=sonuc["stopReason"])
        print(f"\nOturum sonucu: {sonuc['stopReason']}", file=self.ekran, flush=True)
        return sonuc["stopReason"]


def acp_calistir(program, argumanlar, ortam, kayit, gorev, baglam=None, beklenen_betik=None):
    # Bir dosya kullanmak, adaptör stderr'e çok yazdığında ACP stdout akışının kilitlenmesini önler.
    with tempfile.TemporaryFile() as stderr, subprocess.Popen(
        [program, *argumanlar], cwd=KOK, env=ortam,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr,
        encoding="utf-8", bufsize=1,
    ) as surec:
        oturum = AcpOturumu(surec, kayit, baglam=baglam, ortam=ortam)
        sonuc = None
        try:
            sonuc = oturum.calistir(gorev)
        except TimeoutError:
            raise
        except (OSError, ValueError, RuntimeError):
            if not (baglam and oturum.izin_reddi):
                raise
            sonuc = "cancelled"
        finally:
            kapanis_baslangici = os.fstat(stderr.fileno()).st_size
            try:
                surec.stdin.close()
            except BrokenPipeError:
                pass
            zaman_asimi = oturum.zaman_asimi
            try:
                surec.wait(timeout=60)
            except subprocess.TimeoutExpired:
                zaman_asimi = True
                surec.kill()
                surec.wait()

            stderr.seek(0)
            for asama, cikti in (("calisma", stderr.read(kapanis_baslangici)),
                                 ("kapanis", stderr.read())):
                if cikti:
                    oturum.yaz("adaptor_stderr", asama=asama,
                               metin=yerel_yollari_kisalt(cikti.decode("utf-8", errors="replace")))
            oturum.yaz("adaptor_kapandi", surec_cikis_kodu=surec.returncode,
                       acp_bitis_nedeni=sonuc, zaman_asimi=zaman_asimi,
                       normal_kapanis=sonuc == "end_turn" and surec.returncode == 0
                       and not zaman_asimi)

        if sonuc == "end_turn" and (surec.returncode != 0 or zaman_asimi):
            raise RuntimeError(f"ACP adaptörü kapanışta başarısız oldu (kod {surec.returncode}, "
                               f"zaman aşımı: {zaman_asimi}).")
        komutlar = oturum.onaylanan_betik_komutlari(beklenen_betik) if beklenen_betik else {}
        return sonuc, oturum.izin_reddi, komutlar


def main():
    terminal_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ayar", type=Path, default=KOK / "config.json")
    arac_secimi = parser.add_mutually_exclusive_group()
    arac_secimi.add_argument("--arac", metavar="PROFİL", help="Ayar dosyasındaki ACP profilini seç")
    arac_secimi.add_argument("--arac-sec", action="store_true", help="ACP araç seçim menüsünü aç")
    gorev = parser.add_mutually_exclusive_group()
    gorev.add_argument("--gorev", help="Kullanıcının tek işi")
    gorev.add_argument("--izin-demosu", action="store_true", help="Tek seferlik ACP izin demosu")
    parser.add_argument("--zincir", action="store_true", help="Üç ACP ajanını sırayla çalıştır")
    parser.add_argument("--denetim-red-demosu", action="store_true",
                        help="Ajan 3'e bir defalık kontrollü red girdisi gönder")
    parser.add_argument("--kayit", type=Path, help="Yeni JSONL dosyasının yolu")
    parser.add_argument("--senaryo", type=json.loads, default={})
    args = parser.parse_args()
    if args.denetim_red_demosu and not args.zincir:
        parser.error("--denetim-red-demosu için --zincir gerekir.")
    if args.zincir and (args.izin_demosu or args.kayit):
        parser.error("--zincir kendi oturum kaydını açar ve izin demosuyla birlikte kullanılamaz.")

    zaman = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    kayit_yolu = args.kayit or KOK / "logs" / f"yerel-{zaman}.jsonl"
    try:
        komut, ortam = ayarlari_oku(args.ayar, args.arac, sec=args.arac_sec)
        acp_araci = komut[2] if komut[:2] == ["npx", "-y"] and len(komut) == 3 else komut[0]
        if ortam.get("GRUP_C_ACP_KURULUM") == "1":
            if __package__:
                from .acp_kurulum import NPM_PAKETLERI, codex_girisi, npm_komutu, vibe_komutu
            else:
                from acp_kurulum import NPM_PAKETLERI, codex_girisi, npm_komutu, vibe_komutu

            kurulum = KOK / ".venv" / "acp"
            if komut[:2] == ["npx", "-y"] and acp_araci in NPM_PAKETLERI:
                komut = npm_komutu(kurulum, acp_araci, ortam)
                if acp_araci == "@agentclientprotocol/codex-acp":
                    codex_girisi(kurulum, ortam)
            elif komut == ["vibe-acp"] and not shutil.which("vibe-acp", path=ortam.get("PATH")):
                komut = vibe_komutu(kurulum, ortam)
        program = acp_programini_bul(komut[0], ortam.get("PATH"), os.name == "nt")
        if args.zincir:
            if __package__:
                from .cekirdek_zincir import BETIKLER, TAM_DENETIM_SECENEKLERI, zinciri_calistir
            else:
                from cekirdek_zincir import BETIKLER, TAM_DENETIM_SECENEKLERI, zinciri_calistir

            is_metni = args.gorev if args.gorev is not None else input("İş: ")
            if not is_metni.strip():
                raise ValueError("İş metni boş olamaz.")
            print(f"ACP aracı: {acp_araci} | Ayar: {args.ayar}", flush=True)

            test_araci = any(Path(a).name == "sahte_acp.py" for a in komut)
            def ajan_calistir(istem, kayit, rol, tur):
                if not test_araci:
                    belgeler = []
                    for ad in ("alma", "isleme", "teslim"):
                        yol = f"skills/{rol}-{ad}/SKILL.md"
                        icerik = (KOK / yol).read_bytes()
                        belge = icerik.decode("utf-8-sig").strip()
                        if not belge:
                            raise ValueError(f"Boş beceri dosyası: {yol}")
                        belgeler.append(yol + "\n" + belge)
                        olay_yaz(kayit, "beceri_okundu", ortam=ortam, ajan=rol, tur=tur,
                                 beceri=yol, sha256=sha256(icerik).hexdigest())
                    istem = ("Aşağıdaki üç rol belgesi bu görev için okundu. Belgelerdeki tarihsel "
                             "komutlar örnektir. Yalnızca son bölümdeki güncel rol komutunu çalıştır.\n"
                             + "\n".join(belgeler) + "\nGÜNCEL GÖREV\n" + istem)
                return acp_calistir(program, komut[1:], ortam, kayit, istem,
                                     {"ajan": rol, "tur": tur, "acp_araci": acp_araci},
                                     beklenen_betik=BETIKLER[rol])

            def kayda_yaz(kayit, olay, **alanlar):
                if olay == "zincir_basladi":
                    alanlar.update(mod="yerel_test" if test_araci else "acp", acp_araci=acp_araci)
                olay_yaz(kayit, olay, ortam=ortam, **alanlar)

            python = venv_python()
            if python.is_file():
                python_komutu = "./" + python.relative_to(KOK).as_posix()
            else:
                python = Path(sys.executable)
                python_komutu = sys.executable
            yardim = subprocess.run([str(python), "-B", BETIKLER["ajan3"], "--help"],
                                     cwd=KOK, env=ortam, capture_output=True, encoding="utf-8",
                                     timeout=15)
            if yardim.returncode:
                raise RuntimeError("Ajan 3 komut seçenekleri doğrulanamadı.")
            secenekler = set(yardim.stdout.replace("[", " ").replace("]", " ").split())
            tam_denetim = TAM_DENETIM_SECENEKLERI <= secenekler
            if not tam_denetim:
                if (TAM_DENETIM_SECENEKLERI - {"--azami-yas-gun"}) & secenekler:
                    raise RuntimeError("Ajan 3 tam denetim komut sözleşmesi eksik.")
                print("Ajan 3 temel denetim modunda. Bağımsız tam hesaplama için PR #55 sürümü gerekli.",
                      flush=True)
            esikler, ekler = senaryo(args.senaryo)
            return zinciri_calistir(KOK, is_metni.strip(), ajan_calistir, kayda_yaz,
                                    denetim_red_demosu=args.denetim_red_demosu,
                                    python_komutu=python_komutu, tam_denetim=tam_denetim,
                                    esikler=esikler, ekler=ekler)

        kayit_yolu.parent.mkdir(parents=True, exist_ok=True)
        with kayit_yolu.open("x", encoding="utf-8") as kayit:
            print(f"Oturum kaydı: {kayit_yolu}", flush=True)
            istem = izin_demo_gorevi(os.name == "nt", "codex" in acp_araci.lower()) if args.izin_demosu else (
                DEMO_GOREVI if args.gorev is None else args.gorev
            )
            acp_calistir(program, komut[1:], ortam, kayit, istem, {"acp_araci": acp_araci})
    except (OSError, ValueError, RuntimeError, KeyError, EOFError, subprocess.SubprocessError) as hata:
        print(f"Hata: {kayit_verisini_temizle(str(hata), KOK)}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
