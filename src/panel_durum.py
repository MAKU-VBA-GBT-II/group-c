"""Canlı panel için yerel doğrulamalar. Test kayıtlarını canlı görev sayısına katmaz."""
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sys

ROLLER = ("ajan1","ajan2","ajan3")
ARACLAR = {"codex": "codex-acp", "claude": "claude-agent-acp", "vibe": "vibe-acp"}


def beceriler(kok):
    envanter = kok / "AGENTS.md"
    belge = envanter.read_text(encoding="utf-8") if envanter.is_file() else ""
    sonuc = {}
    for rol in ROLLER:
        for ad in ("alma","isleme","teslim"):
            yol = f"skills/{rol}-{ad}/SKILL.md"
            dosya = kok / yol
            sonuc[yol] = yol in belge and dosya.is_file() and bool(dosya.read_text(encoding="utf8").strip())
    return sonuc


def kurulu(kok, arac):
    program = ARACLAR[arac]
    yer = kok / ".venv/acp"
    if shutil.which(program):
        return True
    if arac == "vibe":
        return any((yer / "vibe-bin" / (program + uzanti)).is_file() for uzanti in ("", ".exe"))
    return any(yer.glob(f"{program}-*/node_modules/@agentclientprotocol/{program}/package.json"))


def kanit(klasor):
    """Bilinen teslim kanıtının bütünlüğünü ve gerçek araç izini yerinde denetle."""
    try:
        log = (klasor / "oturum.jsonl").read_text(encoding="utf8")
        olaylar = [json.loads(s) for s in log.splitlines() if s]
        def sec(ad):
            return [o for o in olaylar if o.get("olay")==ad]
        dosyalar = sec("ara_dosya")
        if not dosyalar or olaylar[-1].get("durum")!="onay" or olaylar[-1].get("olay")!="zincir_bitti":
            return None
        baslangic = sec("zincir_basladi")[0]
        if not baslangic.get("tam_hesaplama_denetimi") or baslangic.get("mod")=="yerel_test":
            return None
        if any("sahte" in str(o.get("adaptor","")).lower() for o in sec("initialize")):
            return None
        izinler = {o["arac_id"] for o in sec("izin_karari") if o.get("karar")=="izin"}
        for o in dosyalar:
            dosya = klasor / Path(o["yol"]).name
            if o.get("arac_id") not in izinler or sha256(dosya.read_bytes()).hexdigest()!=o["sha256"]:
                return None
        rapor = json.loads((klasor / Path(olaylar[-1]["rapor"]).name).read_text(encoding="utf8"))
        rows = rapor["islemler"]
        if not rows or rapor["hesaplama_sinirlari"] or not all(i["hesaplama_denetimi"] for i in rows):
            return None
        if {e["ajan"] for e in sec("session/new")}!=set(ROLLER):
            return None
        return {"islem":len(rows),"izin":len(izinler),"red":len(sec("red_zarfi")),
                "beceri":len({e["beceri"] for e in sec("beceri_okundu")}),
                "tarih":olaylar[0]["zaman"][:10],"oturum":klasor.name,
                "arac":sec("session/new")[0].get("acp_araci")}
    except (KeyError,OSError,ValueError,IndexError,TypeError,AttributeError):
        return None


def denetle(kok):
    # Ana süreç sistem Python'u ile çalışır. Bağımlılık kontrolü başlatıcının
    # başarıyla doğruladığı izole ortam üzerinden ayrıca tanımlanır.
    return {"beceriler":beceriler(kok), "python":sys.version.split()[0],
            "kurulum":(kok / ".venv/.grup-c-kurulum").is_file(),
            "araclar":{ad:kurulu(kok,ad) for ad in ARACLAR},
            "kanitlar":[k for ad in ("20261222T200813406161Z-72d5b1ab","20261222T123430931529Z-c309636d")
                        if (k:=kanit(kok / "runs" / ad))]}


def baglanti(olaylar, mesajlar, calisiyor, cikis):
    hata = " ".join([str(o.get("gerekce","")) for o in olaylar[-5:]]+mesajlar[-6:]).lower()
    if re.search(r"missing api key|invalid api key|unauthenticated|unauthorized|not authenticated|"
                 r"authentication (?:required|failed)|login required|not logged in|please run /login|"
                 r"giriş için|hesabına giriş|kimlik doğrulama gerekli", hata):
        return "Kimlik doğrulama gerekli"
    if "programı bulunamadı" in hata or "çalıştırılabilir dosyası bulunamadı" in hata:
        return "Araç bulunamadı"
    if calisiyor:
        for olay in reversed(olaylar):
            if olay.get("olay")=="session/new":
                return "Bağlandı"
            if olay.get("olay") in ("adaptor_kapandi","ajan_basladi","initialize"):
                break
        return "Bağlanıyor"
    if any(o.get("olay")=="acp_zaman_asimi" for o in olaylar):
        return "Bağlantı hatası"
    if cikis and not any(o.get("olay")=="session/new" for o in olaylar):
        return "Bağlantı hatası"
    return "Hazır"


def izler(olaylar):
    # Boş akış parçaları yerine gerçek başlangıçlar ve sonuçlar.
    alanlar = ("zaman","olay","ajan","tur","durum","arac_id","arac_turu","komut","baslik","yol",
               "acp_araci","adaptor","girdi","banka","beklenen_cikti","gerekce","hedef_ajan",
               "sorunlu_alanlar","karar","neden","arac_cikis_kodu","surec_cikis_kodu","metot",
               "saniye","rapor","beceri","islem_id","alan","yeni_deger","konumlar","kaynak","mod")
    return [{k:o[k] for k in alanlar if k in o} for o in olaylar
            if o.get("olay")!="tool_call_update" or any(k in o for k in ("durum","komut","arac_cikis_kodu","yol"))]
