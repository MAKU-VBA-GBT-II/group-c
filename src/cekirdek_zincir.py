"""Hafta 2 için üç ajanlı ACP zinciri."""

import hashlib
import json
import math
import re
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4


ROLLER = ("ajan1", "ajan2", "ajan3")
AZAMI_GERI_GONDERME = 2
BANKA = "data/banka-islemleri.csv"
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
        doviz(kayit, yol)
        sayisal(alan(kayit, "tutar_try", dict, yol), yol + ".tutar_try")
        kosul("referans_kur" in kayit, yol + ".referans_kur")
        kur = kayit["referans_kur"]
        if kur is not None:
            yayin = sayisal(kur, yol + ".referans_kur", pozitif=True)
            kosul(yayin <= an, yol + ".referans_kur.uretim_zamani")
            kosul(any(kur == girdi["alis_kuru_try"] for girdi in piyasa["kurlar"]), yol + ".referans_kur")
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


def istek_metni(is_metni, rol, tur, cikti, onceki_girdi, red, rapor):
    komutlar = {
        "ajan1": ["python", BETIKLER["ajan1"], "--kaynak", "tcmb",
                  "--tarayici", "msedge", "--cikti", cikti],
        "ajan2": ["python", BETIKLER["ajan2"], "analiz", "--piyasa", onceki_girdi,
                  "--banka", BANKA, "--cikti", cikti],
        "ajan3": ["python", BETIKLER["ajan3"], "--girdi", onceki_girdi, "--banka", BANKA,
                  "--yanit", cikti, "--rapor", rapor],
    }
    if rol == "ajan1" and red:
        komutlar[rol].extend(["--red", red["yol"]])
    parcalar = [
        f"Rol: {rol}. Geri gönderme turu: {tur}. Kullanıcının işi: {is_metni}",
        f"Depo kökünde çalış. Rol sözleşmesi docs/mesaj-bicimi.md, rol talimatları skills/{rol}-*/SKILL.md.",
        "Yalnızca mevcut rol betiğini kullan. Kaynak kodu, tarihleri ve doğrulama eşiklerini değiştirme.",
        "Çıktıları betik üretmeli. JSON'u elle oluşturma veya düzenleme. Örnek çıktı kullanma.",
        "Komut için çalıştırmadan önce kullanıcıdan bir defalık ACP izni iste.",
        "Codex shell_command aracı kullanılıyorsa onay isteyen require_escalated seçeneğini kullan.",
        "İzin reddedilirse komutu yeniden deneme. Çıkış kodu 2 ve red zarfı varsa zarfı koru.",
        subprocess.list2cmdline(komutlar[rol]),
    ]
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


def zinciri_calistir(kok, is_metni, calistir, yaz, ekran=print):
    zaman_kodu = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    oturum = Path("runs") / f"{zaman_kodu}-{uuid4().hex[:8]}"
    (kok / oturum).mkdir(parents=True, exist_ok=False)
    return _akisi_calistir(kok, oturum, is_metni, calistir, yaz, ekran)


def _akisi_calistir(kok, oturum, is_metni, calistir, olay_yaz, ekran):
    with (kok / oturum / "oturum.jsonl").open("x", encoding="utf-8") as kayit:
        def yaz(olay_adi, **alanlar):
            olay_yaz(kayit, olay_adi, **alanlar)

        ekran(f"Oturum kaydı: {oturum / 'oturum.jsonl'}")
        yaz("zincir_basladi", oturum=oturum.name)
        tur, sira = 0, 0
        ciktilar = {}
        red = None
        try:
            while True:
                rol = ROLLER[sira]
                cikti = (oturum / f"{rol}-t{tur}.json").as_posix()
                rapor = (oturum / f"rapor-t{tur}.json").as_posix()
                onceki = ROLLER[sira - 1] if sira else None
                girdi = ciktilar[onceki][0] if onceki else None
                ekran(f"\n{rol.upper()} | geri gönderme turu {tur}/{AZAMI_GERI_GONDERME}")
                yaz("ajan_basladi", ajan=rol, tur=tur, girdi=girdi,
                    girdi_sha256=ciktilar[onceki][2] if onceki else None,
                    banka=BANKA if onceki else None, beklenen_betik=BETIKLER[rol], beklenen_cikti=cikti)
                istem = istek_metni(is_metni, rol, tur, cikti, girdi, red, rapor)
                if onceki:
                    kosul(json_oku(kok / girdi)[1] == ciktilar[onceki][2], girdi)
                sonuc, izin_reddi, komutlar = calistir(istem, kayit, rol, tur)
                if izin_reddi:
                    raise RuntimeError("Kullanıcı araç iznini reddetti.")
                if sonuc != "end_turn":
                    raise RuntimeError(f"ACP oturumu sona erdi: {sonuc}")
                if not komutlar:
                    raise RuntimeError("ACP adaptörü bu adım için kullanıcı onayı kaydetmedi.")
                if onceki:
                    kosul(json_oku(kok / girdi)[1] == ciktilar[onceki][2], girdi)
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
                        red = {**veri, "yol": cikti, "onceki_cikti": girdi}
                        sira -= 1
                        tur += 1
                        continue
                    if sira == 1:
                        raise ValueError("Ajan 2 onay zarfı yerine analiz dosyası üretmeli.")
                    nihai, rapor_ozeti = json_oku(kok / rapor)
                    analiz_dogrula(nihai, ciktilar["ajan1"][1])
                    kosul(
                        [kayit["islem_id"] for kayit in nihai["islemler"]]
                        == [kayit["islem_id"] for kayit in ciktilar["ajan2"][1]["islemler"]],
                        "nihai rapor işlem kimlikleri",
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
                else:
                    analiz_dogrula(veri, ciktilar["ajan1"][1])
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
