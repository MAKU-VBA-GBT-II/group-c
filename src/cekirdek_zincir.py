"""Hafta 2 için üç ajanlı ACP zinciri."""

import csv
import hashlib
import json
import math
import os
import re
import shlex
import subprocess
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from itertools import groupby
from statistics import median
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4
from zoneinfo import ZoneInfo


ROLLER = ("ajan1", "ajan2", "ajan3")
AZAMI_GERI_GONDERME = 2
BETIKLER = {
    "ajan1": "src/ajan1_topla.py",
    "ajan2": "src/ajan2_analiz.py",
    "ajan3": "src/ajan3_denetim.py",
}


def kosul(gecerli, yol):
    if not gecerli:
        raise ValueError(f"Sözleşmeye uymayan alan: {yol}")


def nesne(deger, yol):
    kosul(isinstance(deger, dict), yol)
    return deger


def alan(veri, ad, tur, yol="$"):
    deger = nesne(veri, yol).get(ad)
    kosul(isinstance(deger, tur), f"{yol}.{ad}")
    if tur is str:
        kosul(bool(deger.strip()), f"{yol}.{ad}")
    return deger


def zaman(metin, yol):
    try:
        deger = datetime.fromisoformat(metin)
    except ValueError:
        raise ValueError(f"Geçersiz zaman: {yol}") from None
    kosul(deger.utcoffset() is not None, yol)
    return deger


def sayisal(veri, yol, pozitif=False):
    deger = alan(veri, "deger", (int, float), yol)
    kosul(type(deger) in (int, float) and math.isfinite(deger), yol + ".deger")
    if pozitif:
        kosul(deger > 0, yol + ".deger")
    alan(veri, "kaynak", str, yol)
    return zaman(alan(veri, "uretim_zamani", str, yol), yol + ".uretim_zamani")


def olay(veri, yol):
    for ad in ("olay_turu", "aciklama", "kaynak"):
        alan(veri, ad, str, yol)
    return zaman(alan(veri, "yayin_zamani", str, yol), yol + ".yayin_zamani")


def doviz(veri, yol):
    kod = alan(veri, "doviz_cinsi", str, yol)
    kosul(len(kod) == 3 and kod.isascii() and kod.isalpha() and kod.isupper(), yol + ".doviz_cinsi")
    return kod


def piyasa_dogrula(veri):
    kosul(alan(veri, "veri_turu", str) in {"canli", "ornek"}, "$.veri_turu")
    gorulen = set()
    for sira, kayit in enumerate(alan(veri, "kurlar", list)):
        yol = f"$.kurlar[{sira}]"
        metin = alan(kayit, "tarih", str, yol)
        kosul(date.fromisoformat(metin).isoformat() == metin, yol + ".tarih")
        anahtar = (metin, doviz(kayit, yol))
        kosul(anahtar not in gorulen, yol)
        gorulen.add(anahtar)
        sayisal(alan(kayit, "alis_kuru_try", dict, yol), yol + ".alis_kuru_try", pozitif=True)
    for sira, kayit in enumerate(alan(veri, "piyasa_olaylari", list)):
        olay(kayit, f"$.piyasa_olaylari[{sira}]")


def analiz_dogrula(veri, piyasa):
    kosul(alan(veri, "veri_turu", str) == piyasa["veri_turu"], "$.veri_turu")
    islemler = alan(veri, "islemler", list)
    kosul(bool(islemler), "$.islemler")
    gorulen = set()
    for sira, kayit in enumerate(islemler):
        yol = f"$.islemler[{sira}]"
        kimlik = alan(kayit, "islem_id", str, yol)
        kosul(kimlik not in gorulen, yol + ".islem_id")
        gorulen.add(kimlik)
        an = zaman(alan(kayit, "islem_zamani", str, yol), yol + ".islem_zamani")
        kod = doviz(kayit, yol)
        kosul(kod in {"USD", "EUR"} and "tutar_try" not in kayit, yol + ".doviz_tutari")
        sayisal(alan(kayit, "doviz_tutari", dict, yol), yol + ".doviz_tutari", pozitif=True)
        kosul("referans_kur" in kayit, yol + ".referans_kur")
        kur = kayit["referans_kur"]
        if kur is not None:
            yayin = sayisal(kur, yol + ".referans_kur", pozitif=True)
            kosul(yayin <= an, yol + ".referans_kur.uretim_zamani")
            tarih = an.astimezone(ZoneInfo("Europe/Istanbul")).date().isoformat()
            kosul(any(
                (tarih, kod, kur) == (girdi["tarih"], girdi["doviz_cinsi"], girdi["alis_kuru_try"])
                for girdi in piyasa["kurlar"]
            ), yol + ".referans_kur")
        for aday in alan(kayit, "eslesen_olaylar", list, yol):
            aday_yolu = yol + ".eslesen_olaylar"
            kosul(olay(aday, aday_yolu) < an and aday in piyasa["piyasa_olaylari"], aday_yolu)
        sonuc = alan(kayit, "analiz_sonucu", str, yol)
        kosul(sonuc in {"piyasa_ile_uyumlu", "inceleme_gerekli", "yetersiz_veri"}, yol + ".analiz_sonucu")
        alan(kayit, "gerekce", str, yol)


def zarf_dogrula(veri, hedef):
    durum = alan(veri, "durum", str)
    kosul(durum in {"onay", "red"}, "$.durum")
    kosul(alan(veri, "hedef_ajan", str) == hedef, "$.hedef_ajan")
    alan(veri, "gerekce", str)
    yollar = alan(veri, "sorunlu_alanlar", list)
    kosul(bool(yollar) == (durum == "red"), "$.sorunlu_alanlar")
    kosul(all(isinstance(yol, str) and (yol == "$" or yol.startswith(("$.", "$[")))
              for yol in yollar), "$.sorunlu_alanlar")
    return durum


def json_oku(yol):
    def benzersiz(ciftler):
        sonuc = {}
        for anahtar, deger in ciftler:
            kosul(anahtar not in sonuc, anahtar)
            sonuc[anahtar] = deger
        return sonuc

    def gecersiz(sabit):
        raise ValueError(f"Geçersiz JSON sayısı: {sabit}")

    ham = yol.read_bytes()
    veri = json.loads(ham.decode("utf-8"), object_pairs_hook=benzersiz, parse_constant=gecersiz)
    return nesne(veri, yol.name), hashlib.sha256(ham).hexdigest()


def denetim_sayisi(deger, yol):
    kosul(type(deger) in (str, int, float), yol)
    try:
        sayi = Decimal(str(deger))
    except InvalidOperation as hata:
        raise ValueError(f"Sözleşmeye uymayan alan: {yol}") from hata
    kosul(sayi.is_finite() and sayi >= 0, yol)
    return sayi


def banka_gecmisi(banka):
    kayitlar = []
    with banka.open(encoding="utf-8-sig", newline="") as dosya:
        reader = csv.DictReader(dosya)
        native = "doviz_tutari" in (reader.fieldnames or [])
        key = "doviz_tutari" if native else "islem_tutari_try"
        for r in reader:
            musteri = alan(r, "musteri_id", str)
            an = datetime.fromisoformat(alan(r, "tarih", str) + "T" + alan(r, "islem_saati", str))
            tutar = denetim_sayisi(r.get(key), key)
            if native:
                musteri = (musteri, alan(r, "doviz_cinsi", str))
            kayitlar.append((musteri, an, alan(r, "islem_id", str), tutar))
    beklenen = {}
    for _, grup in groupby(sorted(kayitlar), key=lambda r: r[0]):
        tutarlar = []
        # Aynı andaki işlemler birbirinin geçmişine dahil değildir.
        for _, eszamanli in groupby(grup, key=lambda r: r[1]):
            ozet = (len(tutarlar), median(tutarlar) if len(tutarlar) >= 3 else None)
            for _, _, kimlik, tutar in eszamanli:
                kosul(kimlik not in beklenen, "tam CSV kapsamı")
                beklenen[kimlik] = ozet
                tutarlar.append(tutar)
    return beklenen, native


def tam_rapor_dogrula(rapor, banka):
    kosul(rapor.get("hesaplama_sinirlari") == [], "hesaplama_sinirlari")
    beklenen, native = banka_gecmisi(banka)
    esik_key = "islem_esigi" if native else "islem_esigi_try"
    medyan_key = "gecmis_medyan" if native else "gecmis_medyan_try"
    kimlikler = [r["islem_id"] for r in rapor["islemler"]]
    kosul(beklenen and len(set(kimlikler)) == len(kimlikler) == len(beklenen)
          and set(kimlikler) == set(beklenen), "tam CSV kapsamı")
    etiketler = {"piyasa_ile_uyumlu": "piyasa_ile_uyumlu",
                 "inceleme_gerekli": "aciklanamayan_islem", "yetersiz_veri": "yetersiz_veri"}
    for i, satir in enumerate(rapor["islemler"]):
        yol = f"$.islemler[{i}]"
        alan(satir, "denetim_gerekcesi", str, yol)
        etiket = alan(satir, "denetim_etiketi", str, yol)
        kosul(etiketler.get(alan(satir, "analiz_sonucu", str, yol)) == etiket,
              yol + ".denetim_etiketi")
        veri = alan(satir, "hesaplama_denetimi", dict, yol)
        yol += ".hesaplama_denetimi"
        sayi = veri.get("onceki_islem_sayisi")
        adet, beklenen_medyan = beklenen[satir["islem_id"]]
        kosul(type(sayi) is int and sayi == adet, yol + ".onceki_islem_sayisi")
        esik_yolu = yol + "." + esik_key
        kosul(denetim_sayisi(veri.get(esik_key), esik_yolu) > 0, esik_yolu)
        # Yetersiz geçmişte alanlar açıkça null olmalı, anahtar atlanamaz.
        kosul(medyan_key in veri, yol + "." + medyan_key)
        medyan = veri[medyan_key]
        if sayi < 3:
            kosul(medyan is None, yol + "." + medyan_key)
        else:
            medyan_yolu = yol + "." + medyan_key
            kosul(isinstance(medyan, str) and denetim_sayisi(medyan, medyan_yolu) == beklenen_medyan,
                  medyan_yolu)
        kosul("onceki_kur" in veri, yol + ".onceki_kur")
        if veri["onceki_kur"] is not None:
            sayisal(veri["onceki_kur"], yol + ".onceki_kur", pozitif=True)
        kosul("referans_kur" in satir, f"$.islemler[{i}].referans_kur")
        if veri["onceki_kur"] is None or satir["referans_kur"] is None:
            kosul(veri.get("kur_degisimi_esige_ulasti") is None, yol + ".kur_degisimi_esige_ulasti")
            kosul("mutlak_kur_degisim_orani" in veri and veri["mutlak_kur_degisim_orani"] is None,
                  yol + ".mutlak_kur_degisim_orani")
            alan(veri, "kur_degisim_durumu", str, yol)
        else:
            oran = alan(veri, "mutlak_kur_degisim_orani", str, yol)
            denetim_sayisi(oran, yol + ".mutlak_kur_degisim_orani")
            alan(veri, "kur_degisimi_esige_ulasti", bool, yol)


def banka_uret(yol, piyasa, ekler=()):
    istanbul = ZoneInfo("Europe/Istanbul")
    kurlar = {}
    for kayit in piyasa["kurlar"]:
        kur = kayit["alis_kuru_try"]
        an = zaman(kur["uretim_zamani"], "$.kurlar.alis_kuru_try.uretim_zamani").astimezone(istanbul)
        adres = urlsplit(kur["kaynak"])
        kosul(adres.scheme == "https" and adres.hostname == "www.tcmb.gov.tr"
              and adres.path == f"/kurlar/{an:%Y%m}/{an:%d%m%Y}.xml"
              and an.date().isoformat() == kayit["tarih"], "TCMB bülteni tarihi ve kaynağı")
        kod = kayit["doviz_cinsi"]
        if kod not in kurlar or an > kurlar[kod]:
            kurlar[kod] = an

    kaynak = Path(__file__).resolve().parents[1] / "data/saml-d-500.csv"
    with kaynak.open(encoding="utf-8", newline="") as dosya:
        islemler = [r for r in csv.DictReader(dosya) if r["doviz_cinsi"] in kurlar]
    kosul(bool(islemler), "SAML-D için USD veya EUR TCMB kuru gerekli")
    satirlar = []
    for sira, islem in enumerate(islemler):
        kod = islem["doviz_cinsi"]
        an = kurlar[kod]
        zaman_damgasi = an + timedelta(seconds=sira)
        kosul(zaman_damgasi.date() == an.date(), "İşlem bülten gününü aşıyor")
        satirlar.append({
            "islem_id": "SAML-" + islem["kaynak_sira"],
            "tarih": an.date().isoformat(),
            "islem_saati": zaman_damgasi.time().isoformat(),
            "doviz_cinsi": kod,
            "musteri_id": islem["musteri_id"],
            "doviz_tutari": islem["doviz_tutari"],
        })
    for i, (kod, tutar) in enumerate(ekler, 1):
        kosul(kod in kurlar, "Ek işlem için TCMB kuru bulunamadı")
        an = kurlar[kod]
        damga = an + timedelta(seconds=len(satirlar))
        kosul(damga.date() == an.date(), "Ek işlem bülten gününü aşıyor")
        satirlar.append({
            "islem_id": f"EK-{i}",
            "tarih": damga.date().isoformat(),
            "islem_saati": damga.time().isoformat(),
            "doviz_cinsi": kod,
            "musteri_id": f"EK-MUSTERI-{kod}",
            "doviz_tutari": tutar,
        })
    with yol.open("x", encoding="utf-8", newline="") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=list(satirlar[0]))
        yazici.writeheader()
        yazici.writerows(satirlar)
    return dosya_ozeti(yol)


def dosya_ozeti(yol):
    return hashlib.sha256(yol.read_bytes()).hexdigest()


HESAPLAMA_ESIKLERI = (
    ("--usd-esigi", "20981.53"),
    ("--eur-esigi", "22103.20"),
    ("--medyan-carpani", "3"),
    ("--kur-degisim-orani", "0.02"),
    ("--azami-yas-gun", "7"),
)
TAM_DENETIM_SECENEKLERI = {"--piyasa", "--tam-csv", *(ad for ad, _ in HESAPLAMA_ESIKLERI)}


def istek_metni(is_metni, rol, tur, cikti, onceki_girdi, red, rapor, banka, python_komutu,
                piyasa=None, esikler=HESAPLAMA_ESIKLERI):
    komutlar = {
        "ajan1": [python_komutu, BETIKLER["ajan1"], "--kaynak", "tcmb", "--cikti", cikti],
        "ajan2": [python_komutu, BETIKLER["ajan2"], "analiz", "--canli-zorunlu",
                  "--piyasa", onceki_girdi, "--banka", banka, "--cikti", cikti],
        "ajan3": [python_komutu, BETIKLER["ajan3"], "--girdi", onceki_girdi, "--banka", banka,
                  "--yanit", cikti, "--rapor", rapor],
    }
    if rol == "ajan1" and red:
        komutlar[rol].extend(["--red", red["yol"]])
    if rol == "ajan2" or (rol == "ajan3" and piyasa):
        komutlar[rol].extend(parca for cift in esikler for parca in cift)
    if rol == "ajan3" and piyasa:
        komutlar[rol].extend(["--piyasa", piyasa, "--tam-csv"])
    parcalar = [
        f"Rol: {rol}. Geri gönderme turu: {tur}. Kullanıcının işi: {is_metni}",
        f"Depo kökünde çalış. Rol sözleşmesi docs/mesaj-bicimi.md, rol talimatları skills/{rol}-*/SKILL.md.",
        "Yalnızca mevcut rol betiğini kullan. Kaynak kodu, tarihleri ve doğrulama eşiklerini değiştirme.",
        "Çıktıları betik üretmeli. JSON'u elle oluşturma veya düzenleme. Örnek çıktı kullanma.",
        "Rol komutunu aracın yerleşik izin mekanizmasıyla çağır. Adaptör session/request_permission "
        "göndermeli ve kullanıcı bu çağrıyı bir defalık onaylamalı. Sohbet metninde izin isteme.",
        "Codex shell_command aracı kullanılıyorsa onay isteyen require_escalated seçeneğini kullan.",
        "İzin reddedilirse komutu yeniden deneme. Çıkış kodu 2 ve red zarfı varsa zarfı koru.",
        (subprocess.list2cmdline if os.name == "nt" else shlex.join)(komutlar[rol]),
    ]
    if os.name == "nt" and parcalar[-1].startswith('"'):
        parcalar.insert(-1, "PowerShell kullanıyorsan tırnaklı yürütücü yolundan önce & ekle.")
    if red:
        parcalar.extend([
            f"Size yöneltilen red zarfı: {red['yol']}",
            f"Önceki kendi çıktınız: {red['onceki_cikti']}",
            f"Önceki girdi: {onceki_girdi or 'kullanıcının işi ve aynı açık kaynak'}",
            f"Gerekçe: {red['gerekce']}",
            f"Sorunlu alanlar: {json.dumps(red['sorunlu_alanlar'], ensure_ascii=False)}",
            "Bu gerekçeyi değerlendir ve rol betiğini yeni çıktı yoluyla yeniden çalıştır.",
        ])
    return "\n".join(parcalar)


def dosya_arac_baglantisi(yol, komutlar):
    # Belirsiz eşleşmelerde dosyaya yanlış bir çağrı kimliği atama.
    desen = re.compile(r"(?:^|[\s\x22\x27])(?:\./)?" + re.escape(yol)
                       + r"(?=$|[\s\x22\x27;])")
    kimlikler = [arac_id for arac_id, komut in komutlar.items() if desen.search(komut)]
    return {"arac_id": kimlikler[0]} if len(kimlikler) == 1 else {}


def hesaplama_secenekleri_dogrula(komut, piyasa=None, esikler=HESAPLAMA_ESIKLERI):
    secenekler = esikler
    if piyasa:
        secenekler += (("--piyasa", piyasa), ("--tam-csv", None))
    sinir = r"(?:^|[\s'\x22])"
    son = r"(?=$|[\s'\x22;])"
    for ad, deger in secenekler:
        desen = sinir + re.escape(ad)
        if len(re.findall(desen + r"(?=$|[\s='\x22;])", komut)) != 1:
            return False
        if deger is not None:
            desen += r"(?:=|[\s'\x22]+)[\x22']*(?:\./)?" + re.escape(deger)
        if not re.search(desen + son, komut):
            return False
    return True


def zinciri_calistir(kok, is_metni, calistir, yaz, ekran=print, *,
                     denetim_red_demosu=False, python_komutu="python", tam_denetim=False,
                     esikler=HESAPLAMA_ESIKLERI, ekler=()):
    zaman_kodu = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    oturum = Path("runs") / f"{zaman_kodu}-{uuid4().hex[:8]}"
    (kok / oturum).mkdir(parents=True, exist_ok=False)
    return _akisi_calistir(kok, oturum, is_metni, calistir, yaz, ekran,
                           denetim_red_demosu, python_komutu, tam_denetim, esikler, ekler)


def _akisi_calistir(kok, oturum, is_metni, calistir, olay_yaz, ekran, denetim_red_demosu,
                    python_komutu, tam_denetim, esikler, ekler):
    with (kok / oturum / "oturum.jsonl").open("x", encoding="utf-8") as kayit:
        def yaz(olay_adi, **alanlar):
            olay_yaz(kayit, olay_adi, **alanlar)

        ekran(f"Oturum kaydı: {oturum / 'oturum.jsonl'}")
        yaz("zincir_basladi", oturum=oturum.name, denetim_red_demosu=denetim_red_demosu,
            tam_hesaplama_denetimi=tam_denetim, esikler=dict(esikler))
        tur, sira = 0, 0
        ciktilar = {}
        red = None
        banka = banka_ozeti = None
        denetim_girdisi = None
        red_demosu_uygulandi = False
        try:
            while True:
                rol = ROLLER[sira]
                cikti = (oturum / f"{rol}-t{tur}.json").as_posix()
                rapor = (oturum / f"rapor-t{tur}.json").as_posix()
                onceki = ROLLER[sira - 1] if sira else None
                girdi, _, girdi_ozeti = ciktilar.get(onceki, (None, None, None))
                if rol == "ajan3" and denetim_girdisi:
                    girdi, girdi_ozeti = denetim_girdisi
                piyasa = piyasa_ozeti = None
                if rol == "ajan3" and tam_denetim:
                    piyasa, _, piyasa_ozeti = ciktilar["ajan1"]
                    kosul(dosya_ozeti(kok / piyasa) == piyasa_ozeti, piyasa)
                ekran(f"\n{rol.upper()} | geri gönderme turu {tur}/{AZAMI_GERI_GONDERME}")
                yaz("ajan_basladi", ajan=rol, tur=tur, girdi=girdi,
                    girdi_sha256=girdi_ozeti, banka=banka if onceki else None,
                    banka_sha256=banka_ozeti if onceki else None,
                    beklenen_betik=BETIKLER[rol], beklenen_cikti=cikti,
                    piyasa=piyasa, piyasa_sha256=piyasa_ozeti)
                istem = istek_metni(is_metni, rol, tur, cikti, girdi, red, rapor, banka,
                                    python_komutu, piyasa, esikler)
                if onceki:
                    kosul(dosya_ozeti(kok / girdi) == girdi_ozeti, girdi)
                    kosul(dosya_ozeti(kok / banka) == banka_ozeti, banka)
                sonuc, izin_reddi, komutlar = calistir(istem, kayit, rol, tur)
                if izin_reddi:
                    raise RuntimeError("Kullanıcı araç iznini reddetti.")
                if sonuc != "end_turn":
                    raise RuntimeError(f"ACP oturumu sona erdi: {sonuc}")
                if not komutlar:
                    raise RuntimeError("ACP adaptörü bu adım için kullanıcı onayı kaydetmedi.")
                if onceki:
                    kosul(dosya_ozeti(kok / girdi) == girdi_ozeti, girdi)
                    kosul(dosya_ozeti(kok / banka) == banka_ozeti, banka)
                    if piyasa:
                        kosul(dosya_ozeti(kok / piyasa) == piyasa_ozeti, piyasa)
                    komutlar = {
                        kimlik: komut for kimlik, komut in komutlar.items()
                        if dosya_arac_baglantisi(girdi, {kimlik: komut})
                        and dosya_arac_baglantisi(banka, {kimlik: komut})
                        and (rol != "ajan2" or re.search(
                            r"(?:^|[\s'\x22])--canli-zorunlu(?=$|[\s'\x22;])", komut))
                        and (rol != "ajan2" and not piyasa
                             or hesaplama_secenekleri_dogrula(komut, piyasa, esikler))
                    }
                    kosul(bool(komutlar), "izinli komutta oturum girdileri ve zorunlu seçenekler")
                veri, ozet = json_oku(kok / cikti)
                cikti_baglantisi = dosya_arac_baglantisi(cikti, komutlar)
                yaz("ara_dosya", ajan=rol, tur=tur, yol=cikti, sha256=ozet, **cikti_baglantisi)
                red = None

                if sira and ("durum" in veri or sira == 2):
                    durum = zarf_dogrula(veri, onceki)
                    if durum == "red":
                        yaz("red_zarfi", ajan=rol, tur=tur, yol=cikti, durum=durum,
                            hedef_ajan=onceki, gerekce=veri["gerekce"],
                            sorunlu_alanlar=veri["sorunlu_alanlar"], **cikti_baglantisi)
                        ekran(f"Red → {onceki}: {veri['gerekce']}")
                        ekran("Sorunlu alanlar: " + ", ".join(veri["sorunlu_alanlar"]))
                        if tur == AZAMI_GERI_GONDERME:
                            yaz("zincir_bitti", durum="tur_siniri", ajan=rol, tur=tur,
                                gerekce=veri["gerekce"], sorunlu_alanlar=veri["sorunlu_alanlar"])
                            ekran("Son durum: iki geri gönderme kullanıldı. Zincir durduruldu.")
                            return 2
                        red = {**veri, "yol": cikti, "onceki_cikti": ciktilar[onceki][0]}
                        sira -= 1
                        tur += 1
                        continue
                    if sira == 1:
                        raise ValueError("Ajan 2 onay zarfı yerine analiz dosyası üretmeli.")
                    kosul(denetim_girdisi is None, "Ajan 3 kontrollü girdiyi reddetmeliydi")
                    nihai, rapor_ozeti = json_oku(kok / rapor)
                    analiz_dogrula(nihai, ciktilar["ajan1"][1])
                    if tam_denetim:
                        tam_rapor_dogrula(nihai, kok / banka)
                    analiz_satirlari = ciktilar["ajan2"][1]["islemler"]
                    rapor_satirlari = nihai["islemler"]
                    kosul(
                        len(rapor_satirlari) == len(analiz_satirlari)
                        and all(all(karar.get(alan) == deger for alan, deger in islem.items())
                                for islem, karar in zip(analiz_satirlari, rapor_satirlari)),
                        "nihai rapor ve Ajan 2 analiz kayıtları",
                    )
                    yaz("ara_dosya", ajan=rol, tur=tur, yol=rapor, sha256=rapor_ozeti,
                        **dosya_arac_baglantisi(rapor, komutlar))
                    yaz("zincir_bitti", durum="onay", ajan=rol, tur=tur, rapor=rapor)
                    ekran(f"Son durum: onay. {veri['gerekce']}\nRapor: {rapor}")
                    ekran(json.dumps(nihai, ensure_ascii=False, indent=2))
                    return 0

                if sira == 0:
                    piyasa_dogrula(veri)
                    kosul(veri["veri_turu"] == "canli", "$.veri_turu")
                    kaynaklar = {kur["alis_kuru_try"]["kaynak"] for kur in veri["kurlar"]}
                    kaynaklar.update(kayit["kaynak"] for kayit in veri["piyasa_olaylari"])
                    kosul(kaynaklar, "canlı piyasa kayıtları")
                    for kaynak in sorted(kaynaklar):
                        adres = urlsplit(kaynak)
                        kosul(adres.scheme in {"http", "https"} and adres.hostname
                              and not adres.hostname.endswith(".invalid")
                              and adres.username is None and adres.password is None,
                              "canlı kaynak adresi")
                        yaz("piyasa_kaynagi", ajan=rol, tur=tur, kaynak=kaynak, dosya=cikti)
                    banka = (oturum / f"sentetik-demo-banka-t{tur}.csv").as_posix()
                    banka_ozeti = banka_uret(kok / banka, veri, ekler)
                    yaz("sentetik_demo_banka", tur=tur, yol=banka, sha256=banka_ozeti,
                        piyasa=cikti, piyasa_sha256=ozet)
                    ekran(f"Sentetik demo CSV: {banka}")
                else:
                    analiz_dogrula(veri, ciktilar["ajan1"][1])
                    eslesmeler = [satir for satir in veri["islemler"] if satir["referans_kur"] is not None]
                    kosul(bool(eslesmeler), "demo referans kur eşleşmesi (0)")
                    kosul(all(satir["doviz_tutari"]["kaynak"] == banka for satir in veri["islemler"]),
                          "analiz tutarlarının banka CSV yolu")
                    yaz("referans_kur_eslesmeleri", ajan=rol, tur=tur, adet=len(eslesmeler))
                    ekran(f"Referans kur eşleşmesi: {len(eslesmeler)}")
                    denetim_girdisi = None
                    if denetim_red_demosu and not red_demosu_uygulandi:
                        satir = eslesmeler[0]
                        kontrollu = {**veri, "islemler": [
                            {**kayit, "analiz_sonucu": "yetersiz_veri"} if kayit is satir else kayit
                            for kayit in veri["islemler"]
                        ]}
                        yol = (oturum / f"kontrollu-denetim-girdisi-t{tur}.json").as_posix()
                        with (kok / yol).open("x", encoding="utf-8") as dosya:
                            json.dump(kontrollu, dosya, ensure_ascii=False)
                        ozet_kontrollu = dosya_ozeti(kok / yol)
                        denetim_girdisi = (yol, ozet_kontrollu)
                        red_demosu_uygulandi = True
                        yaz("kontrollu_denetim_girdisi", tur=tur, yol=yol, sha256=ozet_kontrollu,
                            kaynak=cikti, kaynak_sha256=ozet, islem_id=satir["islem_id"],
                            alan="analiz_sonucu", yeni_deger="yetersiz_veri")
                        ekran(f"Kontrollü red girdisi: {yol}")
                ciktilar[rol] = (cikti, veri, ozet)
                sira += 1
        except KeyboardInterrupt:
            yaz("zincir_bitti", durum="iptal", ajan=rol, tur=tur)
            ekran("Son durum: kullanıcı çalıştırmayı durdurdu.")
            return 130
        except (OSError, ValueError, RuntimeError, KeyError, TypeError, OverflowError, RecursionError) as hata:
            yaz("zincir_bitti", durum="hata", ajan=rol, tur=tur, gerekce=str(hata))
            ekran(f"Son durum: {rol} durdu. {hata}")
            return 1
