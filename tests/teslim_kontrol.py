"""Normal ACP koşusu için PM kanıt kontrolü. python -m tests.teslim_kontrol runs/<oturum>"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from src.cekirdek_zincir import BETIKLER, dosya_ozeti, tam_rapor_dogrula


def gerekli(kosul, alan):
    if not kosul:
        raise ValueError(f"Eksik veya tutarsız kanıt: {alan}")


def izinleri_dogrula(olaylar, oturum):
    # Yardımcı çağrı sayısı değişebilir. Her rol çıktısı kendi onaylı
    # çağrısına bağlanmalı; Ajan 3 aynı çağrıda yanıt ve rapor üretir.
    beklenen = {f"runs/{oturum}/{rol}-t0.json": (rol, "--yanit" if rol=="ajan3" else "--cikti")
                for rol in BETIKLER}
    beklenen[f"runs/{oturum}/rapor-t0.json"] = ("ajan3", "--rapor")
    profiller, cagrilar, istekler = {}, {}, {}
    onaylar, tamamlanan, roller = set(), set(), {}
    for o in olaylar:
        olay, rol = o["olay"], o.get("ajan")
        if olay == "session/prompt":
            gerekli(rol in BETIKLER and rol not in profiller and o.get("tur")==0
                    and o.get("acp_araci"), "session/prompt")
            profiller[rol] = o["acp_araci"]
            continue
        if olay not in ("tool_call", "izin_istegi", "izin_karari", "tool_call_update", "ara_dosya"):
            continue
        kimlik = o.get("arac_id")
        gerekli(rol in profiller and o.get("tur")==0 and isinstance(kimlik, str) and kimlik,
                "ajan ve araç kimliği")
        anahtar = (rol, kimlik)
        if olay == "ara_dosya":
            yol = o["yol"]
            gerekli(yol in beklenen and anahtar in tamamlanan and anahtar in onaylar,
                    "izinli çıktı")
            sahip, bayrak = beklenen.pop(yol)
            gerekli(sahip == rol and roller.setdefault(rol, kimlik) == kimlik, "çıktı sahibi")
            komut = cagrilar[anahtar]
            gerekli(re.search(r"(?:^|\s)" + bayrak + r"""\s+['"]?(?:\./)?""" +
                              re.escape(yol) + r"""['"]?(?=$|[\s;])""", komut), "çıktı yolu")
            continue
        gerekli(o.get("acp_araci")==profiller[rol], "ACP profili")
        if olay == "tool_call":
            gerekli(anahtar not in cagrilar, "yinelenen çağrı")
            komut = o.get("komut", "")
            gerekli(isinstance(komut, str), "komut biçimi")
            cagrilar[anahtar] = komut.replace("\\", "/")
        elif olay == "izin_istegi":
            gerekli(anahtar in cagrilar and anahtar not in istekler and anahtar not in tamamlanan
                    and isinstance(o.get("secenekler"), list)
                    and "allow_once" in o["secenekler"], "izin isteği")
            istekler[anahtar] = o
        elif olay == "izin_karari":
            gerekli(anahtar in istekler and anahtar not in onaylar and anahtar not in tamamlanan
                    and o.get("karar")=="izin" and o.get("outcome")=="selected"
                    and o.get("optionId")=="allow_once", "tek seferlik izin")
            onaylar.add(anahtar)
        elif o.get("durum") == "completed":
            tamamlanan.add(anahtar)

    gerekli(profiller.keys()==BETIKLER.keys() and not beklenen, "eksik ajan veya çıktı")
    gerekli(istekler.keys()==onaylar, "yanıtsız izin")
    for (rol, kimlik), komut in cagrilar.items():
        # ls de betiği listeleyebilir. Komut başındaki Python yürütücüsünü
        # (veya kayıtta maskelenmiş yolunu) ve betiği birlikte kontrol et.
        betik = re.escape(BETIKLER[rol])
        rol_komutu = re.search(
            r"(?:^|[;&|\n])\s*(?:\w+=\S+\s+)*"
            r"(?:\S*/python(?:3)?(?:\.exe)?|python3?|\[yerel-yol\])\s+(?:\./)?"
            + betik + r"(?=\s|$)", komut)
        if rol_komutu or kimlik == roller[rol]:
            izin = istekler.get((rol, kimlik), {}).get("komut", "")
            gerekli(rol_komutu and kimlik == roller[rol] and isinstance(izin, str)
                    and izin.replace("\\", "/") in (komut, f"[yerel-yol] -Command '{komut}'"),
                    "izinli rol komutu")


def dogrula(klasor):

    olaylar = [json.loads(s) for s in (klasor / "oturum.jsonl").read_bytes().splitlines()]
    gerekli(olaylar, "oturum")
    ilk, son = olaylar[0], olaylar[-1]
    gerekli(ilk.get("olay") == "zincir_basladi" and ilk.get("mod") == "acp"
            and ilk.get("oturum") == klasor.name and ilk.get("tam_hesaplama_denetimi") is True,
            "tam hesaplama")
    gerekli(son.get("olay") == "zincir_bitti" and son.get("durum") == "onay"
            and son.get("tur") == 0 and son.get("ajan") == "ajan3", "ilk tur onayı")
    izinleri_dogrula(olaylar, klasor.name)
    gerekli(len({o["beceri"] for o in olaylar if o["olay"] == "beceri_okundu"}) == 9, "beceriler")
    yollar = {o["yol"]: o["sha256"] for o in olaylar
              if o["olay"] in ("ara_dosya", "sentetik_demo_banka")}
    for ad in ("ajan1-t0.json", "ajan2-t0.json", "ajan3-t0.json", "rapor-t0.json",
               "sentetik-demo-banka-t0.csv"):
        gerekli(yollar.get(f"runs/{klasor.name}/{ad}") == dosya_ozeti(klasor / ad), ad)
    analiz = json.loads((klasor / "ajan2-t0.json").read_bytes())["islemler"]
    rapor = json.loads((klasor / "rapor-t0.json").read_bytes())
    tam_rapor_dogrula(rapor, klasor / "sentetik-demo-banka-t0.csv")
    veriler = {i["islem_id"]: i for i in analiz}
    gerekli(len(veriler) == len(analiz) == len(rapor["islemler"]), "kimlikler")
    tutar = "doviz_tutari" if "--usd-esigi" in ilk.get("esikler", {}) else "tutar_try"
    for satir in rapor["islemler"]:
        kimlik = satir["islem_id"]
        gerekli(kimlik in veriler, kimlik)
        for alan in ("analiz_sonucu", "gerekce", tutar, "doviz_cinsi", "referans_kur"):
            gerekli(veriler[kimlik][alan] == satir[alan], f"{kimlik} {alan}")
    return Counter(i["analiz_sonucu"] for i in analiz)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oturum", type=Path)
    print(dogrula(parser.parse_args().oturum))
