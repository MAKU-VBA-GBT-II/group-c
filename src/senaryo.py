"""Panelden gelen eşikleri ve sentetik ek işlemleri doğrula."""

from decimal import Decimal
import re


def sayi(deger):
    if not re.fullmatch(r"[0-9]{1,10}(?:[.][0-9]{1,2})?", str(deger)) or Decimal(str(deger)) <= 0:
        raise ValueError("En fazla iki ondalık basamaklı pozitif sayı girin.")
    return Decimal(str(deger))


def senaryo(veri):
    if not isinstance(veri, dict):
        raise ValueError("Geçersiz senaryo.")
    if "tutar" in veri:
        raise ValueError("USD ve EUR eşiklerini ayrı girin.")
    esikler = (
        ("--usd-esigi", str(sayi(veri.get("usd", "20981.53")))),
        ("--eur-esigi", str(sayi(veri.get("eur", "22103.20")))),
        ("--medyan-carpani", str(sayi(veri.get("carpan", 3)))),
        ("--kur-degisim-orani", str(sayi(veri.get("oran", 2)) / 100)),
        ("--azami-yas-gun", "7"),
    )
    metin = veri.get("ekler", "")
    if not isinstance(metin, str) or len(metin.splitlines()) > 20:
        raise ValueError("En çok 20 ek işlem girin.")
    ekler = []
    for satir in metin.splitlines():
        if not satir.strip():
            continue
        alanlar = satir.split()
        if len(alanlar) != 2 or alanlar[0] not in ("USD", "EUR"):
            raise ValueError("Her satıra döviz kodunu ve o dövizdeki tutarı girin. Örnek: USD 25000.50")
        ekler.append((alanlar[0], format(sayi(alanlar[1]), ".2f")))
    return esikler, ekler
