"""Ajan 2 veri doğrulama ve piyasa eşleştirmesi."""

import argparse
from decimal import Decimal
import csv
import json
import math
import re
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit


ISTANBUL = timezone(timedelta(hours=3))


class InvalidInput(ValueError):
    def __init__(self, path, reason):
        super().__init__(reason)
        self.path = path


def field(record, key, expected, path):
    location = f"{path}.{key}"
    if not isinstance(record, dict) or key not in record:
        raise InvalidInput(location, "Zorunlu alan eksik.")
    value = record[key]
    if type(value) not in expected or isinstance(value, str) and not value.strip():
        raise InvalidInput(location, "Alan türü veya değeri geçersiz.")
    return value


def timestamp(record, key, path):
    value = field(record, key, (str,), path)
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise InvalidInput(f"{path}.{key}", "ISO 8601 zaman damgası geçersiz.") from error
    if parsed.utcoffset() is None:
        raise InvalidInput(f"{path}.{key}", "Zaman damgasında saat dilimi zorunlu.")
    return parsed


def source(record, path, require_live):
    value = field(record, "kaynak", (str,), path)
    if not require_live:
        return
    try:
        url = urlsplit(value)
        valid = url.scheme in {"http", "https"} and url.hostname and not url.hostname.rstrip(".").endswith(".invalid")
    except ValueError:
        valid = False
    if not valid:
        raise InvalidInput(f"{path}.kaynak", "Canlı kayıt geçerli bir HTTP(S) kaynak URL'si taşımalı.")


def load_market(path, max_age_days, *, require_live=False):
    try:
        market = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError) as error:
        raise InvalidInput("$", f"JSON girdi okunamadı: {error}") from error

    kind = field(market, "veri_turu", (str,), "$")
    if kind not in {"ornek", "canli"}:
        raise InvalidInput("$.veri_turu", "Değer ornek veya canli olmalı.")
    if require_live and kind != "canli":
        raise InvalidInput("$.veri_turu", "Ajan 1'in canlı çıktısı gerekli.")
    rates = {}
    events = []
    published = []
    for index, row in enumerate(field(market, "kurlar", (list,), "$")):
        location = f"$.kurlar[{index}]"
        raw_date = field(row, "tarih", (str,), location)
        try:
            day = date.fromisoformat(raw_date)
            if day.isoformat() != raw_date:
                raise ValueError(raw_date)
        except ValueError as error:
            raise InvalidInput(f"{location}.tarih", "Tarih YYYY-MM-DD olmalı.") from error
        currency = field(row, "doviz_cinsi", (str,), location)
        if re.fullmatch(r"[A-Z]{3}", currency) is None:
            raise InvalidInput(f"{location}.doviz_cinsi", "Döviz cinsi üç büyük harfli ISO 4217 biçiminde olmalı.")
        rate = field(row, "alis_kuru_try", (dict,), location)
        rate_path = f"{location}.alis_kuru_try"
        amount = field(rate, "deger", (int, float), rate_path)
        if not 0 < amount or isinstance(amount, float) and not math.isfinite(amount):
            raise InvalidInput(f"{rate_path}.deger", "Kur sonlu ve pozitif olmalı.")
        source(rate, rate_path, require_live)
        moment = timestamp(rate, "uretim_zamani", rate_path)
        if require_live and moment.astimezone(ISTANBUL).date() != day:
            raise InvalidInput(f"{rate_path}.uretim_zamani", "Yayın günü kur tarihiyle uyuşmuyor.")
        key = (day, currency)
        if key in rates:
            raise InvalidInput(location, "Tarih ve döviz cinsi çifti yinelenmiş.")
        rates[key] = (moment, rate)
        published.append((moment, f"{rate_path}.uretim_zamani"))

    for index, event in enumerate(field(market, "piyasa_olaylari", (list,), "$")):
        location = f"$.piyasa_olaylari[{index}]"
        for key in ("olay_turu", "aciklama"):
            field(event, key, (str,), location)
        source(event, location, require_live)
        moment = timestamp(event, "yayin_zamani", location)
        events.append((moment, event))
        published.append((moment, f"{location}.yayin_zamani"))

    if kind == "canli":
        if require_live and not published:
            raise InvalidInput("$", "Canlı girdide en az bir kur veya piyasa olayı gerekli.")
        now = datetime.now(ISTANBUL)
        for moment, location in published:
            if require_live and moment > now:
                raise InvalidInput(location, "Piyasa kaydının yayın zamanı gelecekte.")
            if (now.date() - moment.astimezone(ISTANBUL).date()).days > max_age_days:
                raise InvalidInput(location, f"Piyasa kaydı {max_age_days} günden eski.")
    return kind, rates, events


def currency_limits():
    """SAML-D sabit örnekleminde en yakın sıra ile P95."""
    groups = defaultdict(list)
    sample = Path(__file__).resolve().parents[1] / "data/saml-d-500.csv"
    with sample.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            groups[row["doviz_cinsi"]].append(Decimal(row["doviz_tutari"]))
    return {code: sorted(values)[math.ceil(len(values) * 95 / 100) - 1]
            for code, values in groups.items()}


def load_transactions(path):
    transactions = []
    ids = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        native = "doviz_tutari" in fields
        if len(fields & {"doviz_tutari", "islem_tutari_try"}) != 1 or len(fields) != len(reader.fieldnames or []):
            raise ValueError("Tek bir tutar sütunu gerekli.")
        for index, row in enumerate(reader, start=2):
            try:
                moment = datetime.fromisoformat(f"{row['tarih']}T{row['islem_saati']}")
                if native and (row["doviz_cinsi"] not in ("USD", "EUR") or not (row["musteri_id"] or "").strip()):
                    raise ValueError("USD veya EUR ve müşteri kimliği gerekli.")
                amount = float(row["doviz_tutari" if native else "islem_tutari_try"])
                transaction_id = row["islem_id"]
                if not math.isfinite(amount) or amount <= 0 or not transaction_id or transaction_id in ids:
                    raise ValueError("Geçersiz tutar veya işlem kimliği.")
                ids.add(transaction_id)
                transactions.append((moment.replace(tzinfo=ISTANBUL), amount, row))
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"Banka CSV satırı {index}: {error}") from error
    return sorted(transactions, key=lambda entry: entry[0])


def classify(anomaly, basis, currency, reference, market_move, events, *, native=False):
    if anomaly:
        signals = []
        if market_move:
            signals.append("kur değişimi")
        if events:
            signals.append("işlem öncesi piyasa olayı")
        detail = (
            f"Aday sinyal: {', '.join(signals)}. İşlemle bağı doğrulanmadı."
            if signals else "Eşleşen piyasa sinyali bulunamadı."
        )
        return "inceleme_gerekli", f"Tutar {basis} ulaştı. {detail}"
    if not native and currency != "TRY" and reference is None:
        return "yetersiz_veri", "İşlem anında yayımlanmış aynı gün ve döviz cinsine ait kur yok."
    return "piyasa_ile_uyumlu", f"İşlem tutarı {basis} ulaşmadı."


def rate_signal(current, previous, threshold):
    base = Decimal(str(previous))
    return abs(Decimal(str(current)) - base) >= base * Decimal(str(threshold))


def analyse(bank_path, market, threshold, multiplier, rate_threshold):
    kind, rates, events = market
    transactions = load_transactions(bank_path)
    if not transactions:
        raise ValueError("Banka dosyası boş.")
    native = "doviz_tutari" in transactions[0][2]
    if native:
        if threshold is not None and not isinstance(threshold, dict):
            raise ValueError("Döviz tutarları için ayrı USD ve EUR eşikleri kullanın.")
        limits = currency_limits()
        for code, value in (threshold or {}).items():
            if code not in limits or not math.isfinite(value) or value <= 0:
                raise ValueError("Geçersiz döviz eşiği.")
            limits[code] = Decimal(str(value))
    else:
        # Eski Çekirdek ve Ajan 3 ile ortak tarihsel testler.
        if threshold is None or isinstance(threshold, dict):
            raise ValueError("Döviz eşikleri için doviz_tutari sütunu gerekli.")
        threshold = Decimal(str(threshold))
    multiplier = Decimal(str(multiplier))
    history = defaultdict(list)
    results = []
    for moment, amount, row in transactions:
        currency = row["doviz_cinsi"]
        if native:
            threshold = limits[currency]
        exact_amount = Decimal(row["doviz_tutari" if native else "islem_tutari_try"])
        customer_history = history[(row["musteri_id"], currency) if native else row["musteri_id"]]
        earlier = [value for time, value in customer_history if time < moment]
        limit = max(threshold, median(earlier) * multiplier) if len(earlier) >= 3 else threshold
        basis = "müşteri geçmişine dayalı eşiğe" if limit > threshold else "sabit eşiğe"
        publication, rate = rates.get((moment.date(), currency), (None, None))
        reference = rate if publication is not None and publication <= moment else None
        previous = [
            (day, value["deger"])
            for (day, code), (time, value) in rates.items()
            if code == currency and day < moment.date() and time <= moment
        ]
        market_move = bool(
            reference and previous
            and rate_signal(reference["deger"], max(previous)[1], rate_threshold)
        )
        candidates = [event for time, event in events if moment - timedelta(hours=24) <= time < moment]
        outcome, reason = classify(exact_amount >= limit, basis, currency, reference, market_move, candidates, native=native)
        if native:
            reason += f" Uygulanan eşik {limit} {currency}."
            if not reference or not previous:
                reason += " Karşılaştırma için iki uygun kur bulunamadı."
            elif market_move and exact_amount < limit:
                reason += " Kur değişimi sinyali var."
        results.append({
            "islem_id": row["islem_id"],
            "islem_zamani": moment.isoformat(),
            "doviz_cinsi": currency,
            ("doviz_tutari" if native else "tutar_try"): {
                "deger": amount,
                "kaynak": bank_path.as_posix(),
                "uretim_zamani": moment.isoformat(),
            },
            "referans_kur": reference,
            "eslesen_olaylar": candidates,
            "analiz_sonucu": outcome,
            "gerekce": reason,
        })
        customer_history.append((moment, exact_amount))
    return {"veri_turu": kind, "islemler": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dogrula", "analiz"))
    parser.add_argument("--piyasa", type=Path, required=True)
    parser.add_argument("--banka", type=Path, default=Path("data/banka-islemleri.csv"))
    parser.add_argument("--cikti", type=Path, required=True)
    parser.add_argument("--canli-zorunlu", action="store_true", help="Yalnız Ajan 1'in canlı çıktısını kabul et.")
    parser.add_argument("--azami-yas-gun", type=int, default=7)
    parser.add_argument("--tutar-esigi", type=float, help="Eski CSV şeması")
    parser.add_argument("--usd-esigi", type=float)
    parser.add_argument("--eur-esigi", type=float)
    parser.add_argument("--medyan-carpani", type=float, default=3)
    parser.add_argument("--kur-degisim-orani", type=float, default=0.02)
    args = parser.parse_args()
    overrides = {code: value for code, value in (("USD", args.usd_esigi), ("EUR", args.eur_esigi))
                 if value is not None}
    if overrides and args.tutar_esigi is not None:
        parser.error("Tek tutar eşiği ve döviz eşikleri birlikte kullanılamaz.")
    limits = [args.medyan_carpani, args.kur_degisim_orani, *overrides.values()]
    if args.tutar_esigi is not None:
        limits.append(args.tutar_esigi)
    if args.azami_yas_gun < 0 or any(not math.isfinite(value) or value <= 0 for value in limits):
        parser.error("Azami yaş negatif olamaz ve eşikler sonlu, pozitif olmalı.")
    if args.cikti.resolve() in {args.piyasa.resolve(), args.banka.resolve()}:
        parser.error("Çıktı yolu girdi dosyalarından farklı olmalı.")
    code = 0
    try:
        market = load_market(args.piyasa, args.azami_yas_gun, require_live=args.canli_zorunlu)
    except InvalidInput as error:
        result = {
            "durum": "red", "hedef_ajan": "ajan1",
            "gerekce": str(error), "sorunlu_alanlar": [error.path],
        }
        code = 2
    else:
        if args.mode == "dogrula":
            result = {"durum": "onay", "hedef_ajan": "ajan1", "gerekce": "Girdi doğrulandı.", "sorunlu_alanlar": []}
        else:
            try:
                result = analyse(args.banka, market, overrides or args.tutar_esigi,
                                 args.medyan_carpani, args.kur_degisim_orani)
            except (OSError, UnicodeError, ValueError, csv.Error) as error:
                print(error, file=sys.stderr)
                return 1
    try:
        args.cikti.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except OSError as error:
        print(f"Çıktı yazılamadı: {error}", file=sys.stderr)
        return 1
    return code


if __name__ == "__main__":
    sys.exit(main())
