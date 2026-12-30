"""Normal ACP koşusu için PM kanıt kontrolü. python -m tests.teslim_kontrol runs/<oturum>"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from src.cekirdek_zincir import BETIKLER, dosya_ozeti, json_oku, tam_rapor_dogrula, zarf_dogrula


def gerekli(kosul, alan):
    if not kosul:
        raise ValueError(f"Eksik veya tutarsız kanıt: {alan}")


def oturumlari_dogrula(olaylar):
    ilk = olaylar[0]
    secimler = ilk.get("secimler", [ilk.get("acp_araci")] * 3)
    gerekli(isinstance(secimler, list) and len(secimler) == 3, "ACP seçimleri")
    sira = ("ajan_basladi", "initialize", "session/new", "session/prompt",
            "oturum_bitti", "adaptor_kapandi")
    beklenen = [(rol, olay) for rol in BETIKLER for olay in sira]
    gerekli([(o.get("ajan"), o["olay"]) for o in olaylar if o["olay"] in sira] == beklenen,
            "ACP oturum sırası")
    rol = asama = profil = None
    rol_cagrilari = {o.get("arac_id") for o in olaylar if o["olay"] == "ara_dosya"}
    for o in olaylar[1:-1]:
        olay = o["olay"]
        gerekli(olay not in ("baglanti_hatasi", "acp_zaman_asimi", "izin_zaman_asimi",
                              "red_zarfi", "zincir_bitti", "zincir_basladi")
                and o.get("durum") not in ("hata", "iptal")
                and not (o.get("durum") == "failed" and
                         (olay != "tool_call" or o.get("arac_id") in rol_cagrilari)), "ACP hatası")
        if olay == "ajan_basladi":
            rol = o["ajan"]
            profil = secimler[list(BETIKLER).index(rol)]
            gerekli(isinstance(profil, str) and profil.strip(), "ACP profili")
        if olay in sira:
            asama = olay
        if olay not in sira and olay not in ("baglanti", "ara_dosya", "adaptor_stderr",
                "tool_call", "tool_call_update", "izin_istegi", "izin_karari"):
            continue
        gerekli(rol and o.get("ajan") == rol and o.get("tur") == 0, "ACP rol ve tur")
        if olay not in ("ajan_basladi", "ara_dosya"):
            gerekli(o.get("acp_araci") == profil, "ACP profili")
        if olay == "baglanti":
            gerekli(asama == "ajan_basladi", "bağlantı sırası")
        elif olay == "initialize":
            arac = str(o.get("adaptor") or "").lower()
            adlar = ("codex", "vibe", "claude")
            secilen = [ad for ad in adlar if ad in profil.lower()]
            gerekli(o.get("protokol") == 1 and len(secilen) == 1
                    and secilen == [ad for ad in adlar if ad in arac], "ACP adaptörü")
        elif olay == "session/new":
            gerekli(isinstance(o.get("acp_oturum"), str) and o["acp_oturum"].strip(), "ACP oturumu")
        elif olay == "oturum_bitti":
            gerekli(o.get("neden") == "end_turn", "end_turn")
        elif olay == "adaptor_kapandi":
            gerekli(o.get("acp_bitis_nedeni") == "end_turn" and o.get("normal_kapanis") is True
                    and o.get("zaman_asimi") is False and type(o.get("surec_cikis_kodu")) is int
                    and o["surec_cikis_kodu"] == 0, "ACP kapanışı")
        elif olay == "ara_dosya":
            gerekli(asama == "adaptor_kapandi", "çıktı sırası")
        elif olay in ("tool_call", "tool_call_update", "izin_istegi", "izin_karari"):
            gerekli(asama == "session/prompt", "araç sırası")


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
    oturumlari_dogrula(olaylar)
    izinleri_dogrula(olaylar, klasor.name)
    gerekli(len({o["beceri"] for o in olaylar if o["olay"] == "beceri_okundu"}) == 9, "beceriler")
    yollar = {o["yol"]: o["sha256"] for o in olaylar
              if o["olay"] in ("ara_dosya", "sentetik_demo_banka")}
    for ad in ("ajan1-t0.json", "ajan2-t0.json", "ajan3-t0.json", "rapor-t0.json",
               "sentetik-demo-banka-t0.csv"):
        gerekli(yollar.get(f"runs/{klasor.name}/{ad}") == dosya_ozeti(klasor / ad), ad)
    zarf, _ = json_oku(klasor / "ajan3-t0.json")
    gerekli(zarf_dogrula(zarf, "ajan2") == "onay", "Ajan 3 onayı")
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
