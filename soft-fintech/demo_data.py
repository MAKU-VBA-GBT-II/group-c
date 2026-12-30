"""30 Aralık sunum örneği; gerçek ACP oturumu veya kanıt dosyası değildir.

Kullanıcının ilettiği iki kur ve eski TL eşik kuralı kullanılarak depodaki
500 SAML-D satırından yeniden hesaplanır. Zamanlar sunum senaryosuna aittir.
Yeni koşular, güncel çekirdeğin ayrı USD/EUR eşiklerini kullanır.
"""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import hashlib
from statistics import median

DEMO_ID = "20261230T175802913635Z-26274d7f"
RATES = {"USD": Decimal("51.6080"), "EUR": Decimal("54.7771")}
PUBLISHED = datetime.fromisoformat("2026-12-30T15:30:00+03:00")
BEGIN = datetime.fromisoformat("2026-12-30T20:58:02.913635+03:00")
DURATIONS = (77.5, 55.2, 69.0)
LATENCIES = (65.6, 46.0, 59.7)
SAMPLE_HASH = "e315912a7b6f404dbb18c941b360a61d1e0a9e644e1d8e6ed1f61d48df7da99e"
FIXED = Decimal(500000)


def demo(source):
    rates = [{"doviz_cinsi": code, "tarih": PUBLISHED.date().isoformat(),
              "alis_kuru_try": {"deger": float(value), "uretim_zamani": PUBLISHED.isoformat(),
                                "kaynak": "https://www.tcmb.gov.tr/kurlar/202612/30122026.xml"}}
             for code, value in RATES.items()]
    refs = {r["doviz_cinsi"]: r["alis_kuru_try"] for r in rates}
    rows, histories = [], defaultdict(list)
    counts = Counter()
    for i, item in enumerate(csv.DictReader(source.decode("utf-8-sig").splitlines())):
        code = item["doviz_cinsi"]
        value = (Decimal(item["doviz_tutari"]) * RATES[code]).quantize(Decimal(".01"), ROUND_HALF_UP)
        history = histories[item["musteri_id"]]
        middle = median(history) if len(history) >= 3 else None
        limit = max(FIXED, middle * 3) if middle is not None else FIXED
        basis = "müşteri geçmişine dayalı eşiğe" if limit > FIXED else "sabit eşiğe"
        flagged = value >= limit
        label = "inceleme_gerekli" if flagged else "piyasa_ile_uyumlu"
        counts[label] += 1
        when = (PUBLISHED + timedelta(seconds=i)).isoformat()
        rows.append({
            "islem_id": "SAML-" + item["kaynak_sira"], "islem_zamani": when,
            "doviz_cinsi": code, "tutar_try": {"deger": float(value), "uretim_zamani": when},
            "referans_kur": refs[code], "eslesen_olaylar": [], "analiz_sonucu": label,
            "gerekce": (f"Tutar {basis} ulaştı. Eşleşen piyasa sinyali bulunamadı." if flagged
                        else f"İşlem tutarı {basis} ulaşmadı."),
            "denetim_etiketi": "aciklanamayan_islem" if flagged else "piyasa_ile_uyumlu",
            "denetim_gerekcesi": ("Demo kuralı: işlemle bağı doğrulanmış piyasa açıklaması yok." if flagged
                                  else "Demo kuralı: işlem tutarı uygulanan eşiğin altında."),
            "hesaplama_denetimi": {"onceki_islem_sayisi": len(history),
                                   "gecmis_medyan_try": str(middle) if middle is not None else None,
                                   "islem_esigi_try": str(limit)}
        })
        history.append(value)
    # Bu olaylar, yalnızca iletilen toplam süreleri ve işlem aşamalarını
    # açıklayan örnek akıştır. Hiçbiri gerçek araç çağrısı/izin kanıtı değildir.
    events = []
    def event(offset, kind, **fields):
        events.append(dict(zaman=(BEGIN + timedelta(seconds=offset)).isoformat(),
                           olay=kind, demo=True, **fields))
    digest = hashlib.sha256(source).hexdigest()
    windows_digest = hashlib.sha256(source.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()
    expected = SAMPLE_HASH if SAMPLE_HASH in (digest, windows_digest) else digest
    event(0, "zincir_basladi", oturum=DEMO_ID, orneklem_sha256=expected, hedef="all",
          secimler=["codex"] * 3, esikler={"--tutar-esigi": "500000", "--medyan-carpani": "3"},
          aciklama="Verilen bilgilerden yeniden oluşturulan sunum örneği")
    pos = 0.1
    agents = []
    for index, (duration, latency, calls) in enumerate(zip(DURATIONS, LATENCIES, (4, 3, 3)), 1):
        role = "ajan" + str(index)
        base = f"runs/{DEMO_ID}/"
        girdi = None if index == 1 else base + f"ajan{index-1}-t0.json"
        output = base + ("rapor-t0.json" if index == 3 else f"ajan{index}-t0.json")
        event(pos, "ajan_basladi", ajan=role, tur=0, girdi=girdi)
        event(pos + .1, "baglanti", ajan=role, acp_araci="codex", tur=0)
        event(pos + 1, "initialize", ajan=role, acp_araci="codex", tur=0)
        event(pos + 2, "session/new", ajan=role, tur=0)
        prompt_at = pos + duration - latency - .3
        event(prompt_at, "session/prompt", ajan=role, tur=0)
        event(prompt_at + .1, "izin_istegi", ajan=role, tur=0)
        event(prompt_at + .2, "izin_karari", ajan=role, karar="izin", tur=0)
        for j in range(calls):
            event(prompt_at + 1 + j, "tool_call", ajan=role, tur=0,
                  baslik=f"Örnek araç çağrısı {j+1}")
        event(pos + duration - .3, "oturum_bitti", ajan=role, tur=0, neden="end_turn")
        event(pos + duration, "ara_dosya", ajan=role, tur=0, yol=output)
        agents.append(dict(role=role, status="Tamamlandı", connected=False, active=False,
                           profile="codex", chosen="codex", used="codex", adapter="Codex (demo)",
                           task="", start=BEGIN.timestamp()+pos, finish=BEGIN.timestamp()+pos+duration,
                           reply=BEGIN.timestamp()+pos+duration-.3, latency=latency, input=girdi,
                           output=output, calls=calls, session=None, error=None, turn=0))
        pos += duration
    # Üç isteğin, çıktıların ve girdilerin toplamı (sunumda verilen 9 aktarım).
    event(201.85, "ara_dosya", ajan="ajan3", tur=0, yol=f"runs/{DEMO_ID}/ajan3-t0.json")
    event(201.9, "zincir_bitti", durum="onay")
    events.sort(key=lambda e: e["zaman"])
    end = BEGIN.timestamp() + 201.9
    terminal = [
        [BEGIN.timestamp(), "DEMO · 30.12.2026 sunum örneği; gerçek terminal kaydı değildir."],
        [BEGIN.timestamp()+.1, f"Oturum kaydı: runs/{DEMO_ID}/oturum.jsonl"],
        [BEGIN.timestamp()+1, "AJAN1 | Codex / ACP · TCMB verisi"],
        [BEGIN.timestamp()+12, "Örnek komut: python src/ajan1_topla.py --kaynak tcmb --cikti ajan1-t0.json"],
        [BEGIN.timestamp()+77.5, "TCMB USD alış: 51.608 TRY | EUR alış: 54.7771 TRY"],
        [BEGIN.timestamp()+77.5, "Yayın: 2026-12-30T15:30:00+03:00"],
        [BEGIN.timestamp()+77.6, f"Çıktı: runs/{DEMO_ID}/ajan1-t0.json"],
        [BEGIN.timestamp()+78, "AJAN2 | 500 işlemin eski TL eşikleriyle demo analizi"],
        [BEGIN.timestamp()+132.8, f"Çıktı: runs/{DEMO_ID}/ajan2-t0.json"],
        [BEGIN.timestamp()+133, "AJAN3 | Bağımsız denetim (demo)"],
        [end, f"Çıktı: runs/{DEMO_ID}/rapor-t0.json · örnek onay"],
    ]
    return rows, rates, events, agents, terminal, dict(counts), expected
