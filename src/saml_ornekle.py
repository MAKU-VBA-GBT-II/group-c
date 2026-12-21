"""Kaggle SAML-D.zip arşivinden canlı demo örneklemini oluşturur."""
import csv
import io
import sys
import zipfile
from pathlib import Path


def ornekle(kaynak):
    kodlar = {"Euro": "EUR", "US dollar": "USD"}
    kalan = {"EUR": 250, "USD": 250}
    musteriler = {}
    for no, satir in enumerate(csv.DictReader(kaynak), 1):
        kod = kodlar.get(satir["Payment_currency"])
        if not kalan.get(kod):
            continue
        musteri = musteriler.setdefault(satir["Sender_account"], f"M{len(musteriler)+1:03}")
        yield no, musteri, kod, satir["Amount"]
        kalan[kod] -= 1
        if not any(kalan.values()):
            return
    raise ValueError("Her döviz için 250 kayıt gerekli.")


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[1]) as arsiv, arsiv.open("SAML-D.csv") as veri:
        satirlar = list(ornekle(io.TextIOWrapper(veri, encoding="utf-8-sig")))
    hedef = Path(__file__).resolve().parents[1] / "data/saml-d-500.csv"
    with hedef.open("w", encoding="utf-8", newline="") as dosya:
        yazici = csv.writer(dosya, lineterminator="\n")
        yazici.writerow(["kaynak_sira", "musteri_id", "doviz_cinsi", "doviz_tutari"])
        yazici.writerows(satirlar)
