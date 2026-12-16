"""Depo kökünden çalıştır. İlk argüman canlı Ajan 1 JSON dosyasıdır."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run(script, *args):
    subprocess.run([sys.executable, f"src/{script}.py", *args], check=True)


def check(market, folder):
    data = json.loads(market.read_text(encoding="utf-8"))
    assert data["veri_turu"] == "canli" and data["piyasa_olaylari"] == []
    rates = {r["doviz_cinsi"]: r["alis_kuru_try"] for r in data["kurlar"]}
    assert set(rates) == {"USD", "EUR"} and len(data["kurlar"]) == 2
    day, = {r["tarih"] for r in data["kurlar"]}
    year, month, date = day.split("-")
    for rate in rates.values():
        assert rate["deger"] > 0
        assert rate["uretim_zamani"] == f"{day}T15:30:00+03:00"
        assert rate["kaynak"] == f"https://www.tcmb.gov.tr/kurlar/{year}{month}/{date}{month}{year}.xml"
    bank = folder / "banka.csv"
    expected = {}
    with bank.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["islem_id", "tarih", "islem_saati", "musteri_id", "doviz_cinsi", "islem_tutari_try"])
        for currency, rate in rates.items():
            for time in ("15:29:59", "15:30:00", "15:30:01"):
                key = str(len(expected) + 1)
                writer.writerow([key, day, time, "M" + key, currency, "100.00"])
                expected[key] = None if time < "15:30:00" else rate
    analysis = folder / "analiz.json"
    reply = folder / "yanit.json"
    report = folder / "rapor.json"
    inputs = ["--piyasa", market, "--banka", bank]
    run("ajan2_analiz", "analiz", "--canli-zorunlu", *inputs, "--cikti", analysis)
    rows = json.loads(analysis.read_text(encoding="utf-8"))["islemler"]
    assert len(rows) == 6
    assert {r["islem_id"]: r["referans_kur"] for r in rows} == expected
    run("ajan3_denetim", "--tam-csv", *inputs, "--girdi", analysis,
        "--yanit", reply, "--rapor", report, "--tutar-esigi", "500000",
        "--medyan-carpani", "3", "--kur-degisim-orani", "0.02")
    assert json.loads(reply.read_text(encoding="utf-8"))["durum"] == "onay"
    assert len(json.loads(report.read_text(encoding="utf-8"))["islemler"]) == 6
    print(day, "USD ve EUR 6/6, tam CSV onay")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Kontroller için Python optimizasyonunu kapatın.")
    with tempfile.TemporaryDirectory(dir=".") as temp:
        check(Path(sys.argv[1]), Path(temp))
