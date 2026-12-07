"""Zed ACP terminal istemcisi ve üç ajanlı iş zinciri."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


KOK = Path(__file__).resolve().parents[1]
DEMO_GOREVI = (
    "Depo kökündeki data/ornek-ajan1.json dosyasını terminal komutuyla oku. "
    "Dosyadaki veri türünü, döviz kodlarını ve piyasa olaylarının sayısını "
    "Türkçe özetle. Yalnızca bu dosyayı oku, hiçbir dosyaya yazma. "
    "Komut için izin reddedilirse tekrar deneme ve bunu bildir."
)
IZIN_DEMO_GOREVI = (
    "Bu bir ACP izin ekranı demosu. İlk ve tek araç çağrısında shell_command "
    "aracını sandbox_permissions=require_escalated ve gerekçe olarak "
    "'ACP izin ekranı testi' ile çağır. Yalnızca "
    "Get-Content -Raw -LiteralPath data/ornek-ajan1.json komutunu çalıştır. "
    "İzin verilirse veri türünü, döviz kodlarını ve piyasa olayı sayısını Türkçe yaz. "
    "İzin reddedilirse tekrar deneme ve bildir. Hiçbir dosyaya yazma."
)


def yerel_yollari_kisalt(metin):
    return metin.replace(str(KOK), ".").replace(KOK.as_posix(), ".")


def ayarlari_oku(yol):
    ayar = json.loads(yol.read_text(encoding="utf-8-sig"))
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
    ortam = {**os.environ, **ortam}
    for anahtar in tuple(ortam):
        if anahtar.upper() in {"OPENAI_API_KEY", "CODEX_API_KEY"}:
            del ortam[anahtar]
    return [komut, *argumanlar], ortam


def izin_karari(secenekler, izin_ver):
    tur = "allow_once" if izin_ver else "reject_once"
    for secenek in secenekler:
        if secenek["kind"] == tur:
            return {"outcome": "selected", "optionId": secenek["optionId"]}
    return {"outcome": "cancelled"}


def olay_yaz(kayit, olay, **alanlar):
    satir = dict(zaman=datetime.now(timezone.utc).isoformat(), olay=olay, **alanlar)
    print(json.dumps(satir, ensure_ascii=False), file=kayit, flush=True)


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
    def __init__(self, surec, kayit, oku=input, ekran=sys.stdout, baglam=None):
        self.surec = surec
        self.kayit = kayit
        self.oku = oku
        self.ekran = ekran
        self.son_id = 0
        self.baglam = baglam or {}
        self.izin_reddi = False
        self.arac_izleri = {}
        self.onaylanan_araclar = set()

    def yaz(self, olay, **alanlar):
        olay_yaz(self.kayit, olay, **{**self.baglam, **alanlar})

    def gonder(self, mesaj):
        print(json.dumps({"jsonrpc": "2.0", **mesaj}), file=self.surec.stdin, flush=True)

    def istek(self, metot, parametreler):
        self.son_id += 1
        istek_id = self.son_id
        self.gonder({"id": istek_id, "method": metot, "params": parametreler})
        for satir in self.surec.stdout:
            mesaj = json.loads(satir)
            if "method" in mesaj:
                self.gelen_mesaj(mesaj)
            elif mesaj.get("id") == istek_id:
                if "error" in mesaj:
                    raise RuntimeError(f"{metot} başarısız: {mesaj['error'].get('message')}")
                return mesaj["result"]
        raise RuntimeError(f"Adaptör {metot} yanıtından önce bağlantıyı kapattı.")

    def gelen_mesaj(self, mesaj):
        metot = mesaj["method"]
        parametreler = mesaj.get("params", {})
        if metot == "session/request_permission" and "id" in mesaj:
            arac = parametreler["toolCall"]
            baslik = arac.get("title", "Araç çağrısı")
            arac_id = arac["toolCallId"]
            print(f"\nİzin isteği: {baslik}", file=self.ekran, flush=True)
            ham_girdi = arac.get("rawInput")
            if ham_girdi is not None:
                print(json.dumps(ham_girdi, ensure_ascii=False), file=self.ekran, flush=True)
            iz = {"arac_id": arac_id, "baslik": yerel_yollari_kisalt(baslik)}
            iz.update(arac_ayrintilari(arac))
            if self.baglam:
                self.arac_izleri.setdefault(arac_id, {}).update(iz)
            self.yaz("izin_istegi", **iz)
            try:
                izin_ver = self.oku("Bir kez izin ver? [e/H] ").strip().lower() == "e"
            except EOFError:
                izin_ver = False
            karar = izin_karari(parametreler["options"], izin_ver)
            self.gonder({"id": mesaj["id"], "result": {"outcome": karar}})
            sonuc = "iptal" if karar["outcome"] == "cancelled" else (
                "izin" if izin_ver else "red"
            )
            self.izin_reddi |= sonuc != "izin"
            if sonuc == "izin":
                self.onaylanan_araclar.add(arac_id)
            self.yaz("izin_karari", arac_id=arac_id, karar=sonuc, **karar)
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
                print(icerik["text"], end="", file=self.ekran, flush=True)
        elif tur in {"tool_call", "tool_call_update"}:
            alanlar = {"arac_id": guncelleme["toolCallId"], **arac_ayrintilari(guncelleme)}
            for anahtar, etiket in (("title", "baslik"), ("kind", "arac_turu"), ("status", "durum")):
                if anahtar in guncelleme:
                    alanlar[etiket] = guncelleme[anahtar]
            if "baslik" in alanlar:
                print(f"\n[Araç] {alanlar['baslik']}", file=self.ekran, flush=True)
                alanlar["baslik"] = yerel_yollari_kisalt(alanlar["baslik"])
            if self.baglam:
                self.arac_izleri.setdefault(alanlar["arac_id"], {}).update(alanlar)
            self.yaz(tur, **alanlar)

    def onaylanan_betik_komutlari(self, betik):
        komutlar = {}
        for arac_id in self.onaylanan_araclar:
            komut = self.arac_izleri.get(arac_id, {}).get("komut", "")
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
        oturum = AcpOturumu(surec, kayit, baglam=baglam)
        sonuc = None
        try:
            sonuc = oturum.calistir(gorev)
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
            zaman_asimi = False
            try:
                surec.wait(timeout=5)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ayar", type=Path, default=KOK / "config.json")
    gorev = parser.add_mutually_exclusive_group()
    gorev.add_argument("--gorev", help="Kullanıcının tek işi")
    gorev.add_argument("--izin-demosu", action="store_true", help="Windows'ta Codex izin demosu")
    parser.add_argument("--zincir", action="store_true", help="Üç ACP ajanını sırayla çalıştır")
    parser.add_argument("--denetim-red-demosu", action="store_true",
                        help="Ajan 3'e bir defalık kontrollü red girdisi gönder")
    parser.add_argument("--kayit", type=Path, help="Yeni JSONL dosyasının yolu")
    args = parser.parse_args()
    if args.denetim_red_demosu and not args.zincir:
        parser.error("--denetim-red-demosu için --zincir gerekir.")
    if args.zincir and (args.izin_demosu or args.kayit):
        parser.error("--zincir kendi oturum kaydını açar ve izin demosuyla birlikte kullanılamaz.")

    zaman = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    kayit_yolu = args.kayit or KOK / "logs" / f"yerel-{zaman}.jsonl"
    try:
        komut, ortam = ayarlari_oku(args.ayar)
        program = shutil.which(komut[0], path=ortam.get("PATH"))
        if program is None:
            raise FileNotFoundError(f"ACP programı bulunamadı: {komut[0]}. Kurulum belgesine bak.")
        if args.zincir:
            if __package__:
                from .cekirdek_zincir import BETIKLER, zinciri_calistir
            else:
                from cekirdek_zincir import BETIKLER, zinciri_calistir

            is_metni = args.gorev if args.gorev is not None else input("İş: ")
            if not is_metni.strip():
                raise ValueError("İş metni boş olamaz.")
            print(f"ACP aracı: {komut[0]} | Ayar: {args.ayar}", flush=True)

            def ajan_calistir(istem, kayit, rol, tur):
                return acp_calistir(program, komut[1:], ortam, kayit, istem,
                                     {"ajan": rol, "tur": tur, "acp_araci": komut[0]},
                                     beklenen_betik=BETIKLER[rol])

            return zinciri_calistir(KOK, is_metni.strip(), ajan_calistir, olay_yaz,
                                    denetim_red_demosu=args.denetim_red_demosu)

        kayit_yolu.parent.mkdir(parents=True, exist_ok=True)
        with kayit_yolu.open("x", encoding="utf-8") as kayit:
            print(f"Oturum kaydı: {kayit_yolu}", flush=True)
            istem = IZIN_DEMO_GOREVI if args.izin_demosu else (
                DEMO_GOREVI if args.gorev is None else args.gorev
            )
            acp_calistir(program, komut[1:], ortam, kayit, istem, {"acp_araci": komut[0]})
    except (OSError, ValueError, RuntimeError, KeyError, EOFError) as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
