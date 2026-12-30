"""Read-only joins on the verified session sample."""
import csv
from decimal import Decimal


def project(rows, source, config, market):
    amounts = {(f"SAML-{r['kaynak_sira']}", r["doviz_cinsi"]): r["doviz_tutari"]
               for r in csv.DictReader(source.decode("utf-8-sig").splitlines())}
    for r in rows:
        c = r.get("hesaplama_denetimi") or {}
        reason = r.get("gerekce") or ""
        code = r["doviz_cinsi"]
        reference = r.get("referans_kur") or {}
        rate = reference.get("deger")
        rate = Decimal(str(rate)) if rate is not None else Decimal(1) if code == "TRY" else None
        native = r.get("doviz_tutari")
        def convert(value):
            if value is None or rate is None:
                return None
            return str((Decimal(str(value)) * rate).quantize(Decimal(".01")))
        if native is not None:
            original = native.get("deger")
            value = convert(original)
            # Read-only visual projection, never written back to the source JSON.
            r["tutar_try"] = {"deger": float(value) if value is not None else None}
            fixed_native = config.get("--" + code.lower() + "-esigi")
            limit = convert(c.get("islem_esigi"))
            median = convert(c.get("gecmis_medyan"))
            fixed = convert(fixed_native)
            r["nativeThreshold"] = c.get("islem_esigi")
            r["nativeMedian"] = c.get("gecmis_medyan")
        else:
            original = amounts.get((r["islem_id"], code))
            fixed = config.get("--tutar-esigi")
            limit = c.get("islem_esigi_try")
            if limit is None and "sabit eşiğe" in reason:
                limit = fixed
            median = c.get("gecmis_medyan_try")
        factor = config.get("--medyan-carpani") if median is not None else None
        amount = r["tutar_try"]["deger"]
        diff = Decimal(str(amount)) - Decimal(str(limit)) if amount is not None and limit is not None else None
        change = c.get("mutlak_kur_degisim_orani")
        r.update(original=original,
                 control=reason.partition(". ")[0].rstrip(".") or "Gerekçe kaydı yok",
                 limit=limit, median=median, factor=factor, fixed=fixed,
                 diff=str(diff) if diff is not None else None,
                 change=("Mutlak kur değişim oranı " + str(change) if change is not None else
                         "Kur değişimi hesaplanamadı. " + (c.get("kur_degisim_durumu") or "Veri eksik.")))
        describe(r, market)


def describe(r, market):
    c = r.get("hesaplama_denetimi") or {}
    limit = Decimal(str(r["limit"])) if r["limit"] is not None else None
    delta = Decimal(r["diff"]) if r["diff"] is not None else None
    over = max(delta, Decimal(0)) if delta is not None else None
    pct = (over * 100 / limit).quantize(Decimal("0.01")) if limit and limit > 0 else None
    matches = r.get("eslesen_olaylar")
    def names(items):
        def label(item):
            if not isinstance(item, dict):
                return str(item)
            return " · ".join(str(item[k]) for k in ("olay_id","baslik","tur","tarih","olay_zamani","aciklama") if item.get(k)) or "Adı belirtilmemiş olay"
        return ", ".join(map(label,items)) if items else ("yok" if items == [] else "kayıt yok")
    signals = f"Ajan 1 piyasa olayları — {names(market)}. İşlemle eşleşen — {names(matches)}."
    missing = [name for name,value in [
        ("orijinal tutar",r["original"]),("referans kur",(r.get("referans_kur") or {}).get("deger")),
        ("uygulanan eşik",limit),("önceki kur",c.get("onceki_kur")),
        ("geçmiş işlem sayısı",c.get("onceki_islem_sayisi")),("geçmiş medyanı",r["median"]),
        ("Ajan 2 gerekçesi",r.get("gerekce")),("Ajan 3 gerekçesi",r.get("denetim_gerekcesi")),
        ("piyasa olay listesi",market),("eşleşme kaydı",matches),("denetim kararı",r.get("denetim_etiketi"))
    ] if value is None or value == ""]
    final = {"aciklanamayan_islem":"Denetimde işlem açıklanamadı.",
             "piyasa_ile_uyumlu":"Denetimde piyasayla uyumlu bulundu."}.get(r.get("denetim_etiketi"),r.get("denetim_etiketi") or "Denetim sonucu kayıtta yok.")
    if r["analiz_sonucu"] == "inceleme_gerekli":
        final = "Ajan 2 inceleme istedi. " + final + " İnceleme etiketi işlem reddi anlamına gelmez."
    r.update(over=str(over) if over is not None else None, pct=str(pct) if pct is not None else None,
             signals=signals, missing=", ".join(missing) or "Listelenen alanlar mevcut",
             final=final, previous=c.get("onceki_islem_sayisi"), prior=(c.get("onceki_kur") or {}).get("deger") if isinstance(c.get("onceki_kur"),dict) else c.get("onceki_kur"))

