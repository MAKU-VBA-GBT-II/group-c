"""Kurulumu tamamlanmış depo kökünde .venv Python'u ile çalıştır."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

from saat_kontrol import check, run


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    if not __debug__ or Path(sys.prefix).resolve() != Path(".venv").resolve():
        raise SystemExit("Depo kökünde .venv Python'u ile optimizasyonsuz çalıştırın.")
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(Path(".venv/playwright-browsers").resolve())
    folder = Path("runs") / datetime.now(timezone.utc).strftime("ajan1-%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True)
    print(folder, flush=True)
    reject = folder / "red-t0.json"
    market = folder / "ajan1-t1.json"
    result = subprocess.run([sys.executable, "src/ajan2_analiz.py", "dogrula",
                             "--canli-zorunlu", "--piyasa", "data/ornek-ajan1.json",
                             "--cikti", reject])
    assert result.returncode == 2
    envelope = read(reject)
    assert envelope["durum"] == "red" and envelope["hedef_ajan"] == "ajan1"
    assert "$.veri_turu" in envelope["sorunlu_alanlar"]
    run("ajan1_topla", "--kaynak", "tcmb", "--red", reject, "--cikti", market)
    assert read(reject) == envelope
    boundary = folder / "saat"
    boundary.mkdir()
    check(market, boundary)
    rates = {r["doviz_cinsi"]: r["alis_kuru_try"] for r in read(market)["kurlar"]}
    day = read(market)["kurlar"][0]["tarih"]
    bank = folder / "banka.csv"
    run("banka_veri_uret", "--baslangic", day, "--bitis", day, "--doviz-listesi",
        "USD,EUR", "--kayit-sayisi", "500", "--tohum", "42", "--cikti", bank)
    inputs = ["--piyasa", market, "--banka", bank]
    analysis = folder / "ajan2-t1.json"
    reply = folder / "ajan3-t1.json"
    report = folder / "rapor-t1.json"
    run("ajan2_analiz", "analiz", "--canli-zorunlu", *inputs, "--cikti", analysis)
    with bank.open(encoding="utf-8-sig", newline="") as stream:
        expected = {r["islem_id"]: rates[r["doviz_cinsi"]] if r["islem_saati"] >= "15:30:00"
                    else None for r in csv.DictReader(stream)}
    rows = read(analysis)["islemler"]
    assert len(rows) == len(expected) == 500
    assert {r["islem_id"]: r["referans_kur"] for r in rows} == expected
    run("ajan3_denetim", "--tam-csv", *inputs, "--girdi", analysis,
        "--yanit", reply, "--rapor", report, "--tutar-esigi", "500000",
        "--medyan-carpani", "3", "--kur-degisim-orani", "0.02")
    assert read(reply)["durum"] == "onay" and len(read(report)["islemler"]) == 500
    print(day, "500/500 onay, eşleşen kur sayısı", sum(v is not None for v in expected.values()))


if __name__ == "__main__":
    main()
