"""İnşa Haftası 1 için tek oturumluk Zed ACP terminal istemcisi."""

import argparse
import json
import os
import shutil
import subprocess
import sys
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


class AcpOturumu:
    def __init__(self, surec, kayit, oku=input, ekran=sys.stdout):
        self.surec = surec
        self.kayit = kayit
        self.oku = oku
        self.ekran = ekran
        self.son_id = 0

    def yaz(self, olay, **alanlar):
        satir = dict(zaman=datetime.now(timezone.utc).isoformat(), olay=olay, **alanlar)
        print(json.dumps(satir, ensure_ascii=False), file=self.kayit, flush=True)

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
            if isinstance(ham_girdi, dict) and isinstance(ham_girdi.get("command"), str):
                iz["komut"] = yerel_yollari_kisalt(ham_girdi["command"])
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
            self.yaz("izin_karari", arac_id=arac_id, karar=sonuc, **karar)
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
            alanlar = {"arac_id": guncelleme["toolCallId"]}
            for anahtar, etiket in (("title", "baslik"), ("kind", "tur"), ("status", "durum")):
                if anahtar in guncelleme:
                    alanlar[etiket] = guncelleme[anahtar]
            if "baslik" in alanlar:
                print(f"\n[Araç] {alanlar['baslik']}", file=self.ekran, flush=True)
                alanlar["baslik"] = yerel_yollari_kisalt(alanlar["baslik"])
            self.yaz(tur, **alanlar)

    def calistir(self, gorev):
        tanitim = self.istek("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        if tanitim["protocolVersion"] != 1:
            raise RuntimeError("Adaptör ACP protokol sürümü 1'i kabul etmedi.")
        bilgi = tanitim.get("agentInfo") or {}
        self.yaz("initialize", protokol=1, ajan=bilgi.get("name"), surum=bilgi.get("version"))
        oturum = self.istek("session/new", {"cwd": str(KOK), "mcpServers": []})
        oturum_id = oturum["sessionId"]
        self.yaz("session/new")
        self.yaz("session/prompt")
        sonuc = self.istek("session/prompt", {
            "sessionId": oturum_id,
            "prompt": [{"type": "text", "text": gorev}],
        })
        self.yaz("oturum_bitti", neden=sonuc["stopReason"])
        print(f"\nOturum sonucu: {sonuc['stopReason']}", file=self.ekran, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ayar", type=Path, default=KOK / "config.json")
    gorev = parser.add_mutually_exclusive_group()
    gorev.add_argument("--gorev", default=DEMO_GOREVI)
    gorev.add_argument("--izin-demosu", action="store_true", help="Windows'ta Codex izin demosu")
    parser.add_argument("--kayit", type=Path, help="Yeni JSONL dosyasının yolu")
    args = parser.parse_args()

    zaman = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    kayit_yolu = args.kayit or KOK / "logs" / f"yerel-{zaman}.jsonl"
    try:
        komut, ortam = ayarlari_oku(args.ayar)
        program = shutil.which(komut[0], path=ortam.get("PATH"))
        if program is None:
            raise FileNotFoundError(f"ACP programı bulunamadı: {komut[0]}. Kurulum belgesine bak.")
        kayit_yolu.parent.mkdir(parents=True, exist_ok=True)
        with kayit_yolu.open("x", encoding="utf-8") as kayit:
            print(f"Oturum kaydı: {kayit_yolu}", flush=True)
            with subprocess.Popen(
                [program, *komut[1:]], cwd=KOK, env=ortam,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                encoding="utf-8", bufsize=1,
            ) as surec:
                oturum = AcpOturumu(surec, kayit)
                try:
                    oturum.calistir(IZIN_DEMO_GOREVI if args.izin_demosu else args.gorev)
                finally:
                    surec.stdin.close()
                    try:
                        surec.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        surec.kill()
    except (OSError, ValueError, RuntimeError, KeyError) as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
