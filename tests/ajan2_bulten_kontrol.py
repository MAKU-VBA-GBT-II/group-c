"""Ajan 1 bültenlerini özgün SAML-D tutarlarıyla dene. ACP oturumu oluşturmaz."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ajan2_analiz import ISTANBUL, analyse, load_market, load_transactions
from ajan3_denetim import audit, market_records, verify_market


def kontrol(path, age, bank):
    market = load_market(path, age, require_live=True)
    _, rates, _ = market
    days = {code: sorted(day for day, currency in rates if code == currency)
            for code in ("USD", "EUR")}
    if len(days["USD"]) < 5 or days["USD"] != days["EUR"]:
        raise ValueError("En az beş ortak USD ve EUR bülteni bekleniyor.")
    last = days["USD"][-1]
    start = max(rates[last, code][0] for code in days).astimezone(ISTANBUL)
    with (ROOT / "data/saml-d-500.csv").open(encoding="utf-8-sig") as stream:
        sample = list(csv.DictReader(stream))
    with bank.open("x", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow("islem_id tarih islem_saati musteri_id doviz_cinsi doviz_tutari".split())
        for i, r in enumerate(sample):
            moment = start + timedelta(seconds=i)
            writer.writerow(["SAML-" + r["kaynak_sira"], moment.date(), moment.time(),
                             r["musteri_id"], r["doviz_cinsi"], r["doviz_tutari"]])
    result = analyse(bank, market, None, 3, .02)
    _, audit_rates, events = market_records(json.loads(path.read_text(encoding="utf-8-sig")),
                                            datetime.now(ISTANBUL).date(), age)
    totals = Counter()
    ratios = {}
    if len(sample) != 500 or len(result["islemler"]) != len(sample):
        raise ValueError("500 işlem bekleniyor.")
    for original, row in zip(sample, result["islemler"]):
        code = row["doviz_cinsi"]
        if (row["islem_id"] != "SAML-" + original["kaynak_sira"] or code != original["doviz_cinsi"]
                or Decimal(str(row["doviz_tutari"]["deger"])) != Decimal(original["doviz_tutari"])
                or "tutar_try" in row):
            raise ValueError(row["islem_id"])
        checks = {}
        signal = verify_market(row, row["islem_id"], datetime.fromisoformat(row["islem_zamani"]),
                               audit_rates[code], events, Decimal("0.02"), checks)
        if (signal is None or checks["onceki_kur"] is None
                or signal != ("kur değişimi" in row["gerekce"].lower())):
            raise ValueError("Kur sinyali doğrulanamadı " + row["islem_id"])
        ratios[code] = checks["mutlak_kur_degisim_orani"]
        totals[code, row["analiz_sonucu"]] += 1
    records = {r["islem_id"]: (t, v, r) for t, v, r in load_transactions(bank)}
    report = audit(result, records, bank.resolve(), age, complete=True,
                   market=json.loads(path.read_text(encoding="utf-8-sig")),
                   limits=(None, Decimal("3"), Decimal("0.02")))
    if report["hesaplama_sinirlari"] or len(report["islemler"]) != len(sample):
        raise ValueError("Denetim eksik.")
    print(days, totals, ratios)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("piyasa", type=Path)
    parser.add_argument("--azami-yas-gun", type=int, default=7)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        kontrol(args.piyasa, args.azami_yas_gun, Path(folder) / "banka.csv")
