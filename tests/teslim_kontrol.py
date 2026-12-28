"""Normal ACP koşusu için PM kanıt kontrolü. python -m tests.teslim_kontrol runs/<oturum>"""
import argparse
from collections import Counter
import json
from pathlib import Path

from src.cekirdek_zincir import dosya_ozeti, tam_rapor_dogrula


def dogrula(klasor):
    def gerekli(kosul, alan):
        if not kosul:
            raise ValueError(f"Eksik veya tutarsız kanıt: {alan}")

    olaylar = [json.loads(s) for s in (klasor / "oturum.jsonl").read_bytes().splitlines()]
    gerekli(olaylar, "oturum")
    ilk, son = olaylar[0], olaylar[-1]
    gerekli(ilk.get("olay") == "zincir_basladi" and ilk.get("mod") == "acp"
            and ilk.get("oturum") == klasor.name and ilk.get("tam_hesaplama_denetimi") is True,
            "tam hesaplama")
    gerekli(son.get("olay") == "zincir_bitti" and son.get("durum") == "onay"
            and son.get("tur") == 0 and son.get("ajan") == "ajan3", "ilk tur onayı")
    roller = {"ajan1", "ajan2", "ajan3"}
    for olay in ("session/prompt", "izin_karari"):
        kayitlar = [o for o in olaylar if o["olay"] == olay]
        gerekli(len(kayitlar) == 3 and {o["ajan"] for o in kayitlar} == roller, olay)
    gerekli(all(o.get("karar") == "izin" for o in kayitlar), "izinler")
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
