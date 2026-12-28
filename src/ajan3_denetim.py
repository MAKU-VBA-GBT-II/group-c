"""Ajan 2 çıktısını denetler ve onaylanan işlemlerin raporunu üretir."""

import argparse
import csv
import json
import math
import re
import sys
import tempfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

from ajan2_analiz import ISTANBUL, InvalidInput, field, load_transactions, timestamp


LABELS = {
    "piyasa_ile_uyumlu": "piyasa_ile_uyumlu",
    "inceleme_gerekli": "aciklanamayan_islem",
    "yetersiz_veri": "yetersiz_veri",
}

AUDIT_REASONS = {
    "piyasa_ile_uyumlu": "Banka kaydı doğrulandı ve varsa referans kur işlem anında yayımlanmıştı.",
    "aciklanamayan_islem": "Banka kaydı doğrulandı. Ajan 2'nin inceleme bulgusu için işlemle bağı doğrulanmış bir piyasa açıklaması sunulmadı.",
    "yetersiz_veri": "Banka kaydı doğrulandı. Döviz işlemini değerlendirmek için işlem anına ait referans kur eksik.",
}


def amount(record, path):
    value = field(record, "deger", (int, float), path)
    if value <= 0 or isinstance(value, float) and not math.isfinite(value):
        raise InvalidInput(f"{path}.deger", "Değer sonlu ve pozitif olmalı.")
    return value


def market_source(record, path, kind):
    source = field(record, "kaynak", (str,), path)
    try:
        url = urlsplit(source)
        host = url.hostname
    except ValueError:
        host = None
    if not host or url.scheme not in {"http", "https"} or any(c.isspace() for c in source):
        raise InvalidInput(f"{path}.kaynak", "Piyasa kaynağı HTTP(S) adresi olmalı.")
    if kind == "canli" and host.rstrip(".").endswith(".invalid"):
        raise InvalidInput(f"{path}.kaynak", "Canlı veri örnek kaynak adresi içeriyor.")


def check_age(moment, path, kind, today, max_age):
    if kind == "canli" and (today - moment.astimezone(ISTANBUL).date()).days > max_age:
        raise InvalidInput(path, f"Canlı piyasa kaydı {max_age} günden eski.")


def market_records(market, today, max_age):
    kind = field(market, "veri_turu", (str,), "$")
    if kind not in {"ornek", "canli"}:
        raise InvalidInput("$.veri_turu", "Piyasa veri türü geçersiz.")
    rates = defaultdict(dict)
    for index, entry in enumerate(field(market, "kurlar", (list,), "$")):
        path = f"$.kurlar[{index}]"
        day = date.fromisoformat(field(entry, "tarih", (str,), path))
        currency = field(entry, "doviz_cinsi", (str,), path)
        if not re.fullmatch(r"[A-Z]{3}", currency) or day in rates[currency]:
            raise InvalidInput(path, "Kurun döviz kodu geçersiz veya tarih ve döviz çifti yinelenmiş.")
        rate = field(entry, "alis_kuru_try", (dict,), path)
        rate_path = f"{path}.alis_kuru_try"
        amount(rate, rate_path)
        market_source(rate, rate_path, kind)
        published = timestamp(rate, "uretim_zamani", rate_path)
        check_age(published, f"{rate_path}.uretim_zamani", kind, today, max_age)
        rates[currency][day] = (published, rate)
    events = []
    for index, event in enumerate(field(market, "piyasa_olaylari", (list,), "$")):
        path = f"$.piyasa_olaylari[{index}]"
        for key in ("olay_turu", "aciklama"):
            field(event, key, (str,), path)
        market_source(event, path, kind)
        published = timestamp(event, "yayin_zamani", path)
        check_age(published, f"{path}.yayin_zamani", kind, today, max_age)
        events.append((published, event))
    return kind, rates, events


def verify_market(row, path, moment, rates, events, change_limit, checks):
    day = moment.date()
    reference = rates.get(day)
    expected = reference[1] if reference and reference[0] <= moment else None
    actual = row["referans_kur"]
    rate_path = f"{path}.referans_kur"
    if (actual is None) != (expected is None):
        raise InvalidInput(rate_path, "Referans kur işlem günü, döviz cinsi ve yayın anı ile uyuşmuyor.")
    if expected is not None:
        for key in ("deger", "kaynak", "uretim_zamani"):
            if actual[key] != expected[key]:
                raise InvalidInput(f"{rate_path}.{key}", "Referans kur özgün piyasa kaydıyla uyuşmuyor.")
    expected_events = [event for published, event in events if moment - timedelta(hours=24) <= published < moment]
    if row["eslesen_olaylar"] != expected_events:
        raise InvalidInput(f"{path}.eslesen_olaylar", "Aday olaylar özgün piyasa girdisinin 24 saatlik penceresiyle uyuşmuyor.")

    previous_day = max((d for d, (published, _) in rates.items() if d < day and published <= moment), default=None)
    previous = rates[previous_day][1] if previous_day is not None else None
    checks["onceki_kur"] = previous
    checks["mutlak_kur_degisim_orani"] = None
    if expected is None or previous is None:
        checks["kur_degisim_durumu"] = "Referans kur veya işlem anında yayımlanmış önceki kur yok."
        return None
    base = Decimal(str(previous["deger"]))
    difference = abs(Decimal(str(expected["deger"])) - base)
    checks["mutlak_kur_degisim_orani"] = str(difference / base)
    if change_limit is None:
        checks["kur_degisim_durumu"] = "Oran hesaplandı, koşunun oran eşiği sağlanmadı."
        return None
    decimal_signal = difference >= base * change_limit
    checks["kur_degisimi_esige_ulasti"] = decimal_signal
    return decimal_signal


def audit_limits(overrides):
    """Örneklemin her dövizinde P95 sırasını Ajan 2 sonucundan bağımsız bul."""
    samples = defaultdict(list)
    with (Path(__file__).resolve().parents[1] / "data/saml-d-500.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            samples[row["doviz_cinsi"]].append(Decimal(row["doviz_tutari"]))
    limits = {}
    for code, values in samples.items():
        rank = (95 * len(values) + 99) // 100
        limits[code] = sorted(values)[rank - 1]
    limits.update(overrides or {})
    return limits


def verify_threshold(row, path, bank_row, history, fixed_limit, multiplier, checks):
    if history is None:
        checks["islem_esigi_durumu"] = "Banka kaydında müşteri kimliği yok. Geçmiş ve işlem eşiği doğrulanamadı."
        return
    checks["onceki_islem_sayisi"] = len(history)
    middle = median(history) if len(history) >= 3 else None
    native = "doviz_tutari" in bank_row
    checks["gecmis_medyan" if native else "gecmis_medyan_try"] = str(middle) if middle is not None else None
    if fixed_limit is None or multiplier is None:
        return
    limit = max(fixed_limit, middle * multiplier) if middle is not None else fixed_limit
    checks["islem_esigi" if native else "islem_esigi_try"] = str(limit)
    anomaly = Decimal(bank_row["doviz_tutari" if native else "islem_tutari_try"]) >= limit
    if anomaly != (row["analiz_sonucu"] == "inceleme_gerekli"):
        raise InvalidInput(f"{path}.analiz_sonucu", "Analiz kararı yeniden hesaplanan işlem eşiğiyle uyuşmuyor.")


def audit(payload, bank, bank_path, max_age, *, market=None, limits=(None, None, None), complete=False):
    kind = field(payload, "veri_turu", (str,), "$")
    if kind not in {"ornek", "canli"}:
        raise InvalidInput("$.veri_turu", "Değer ornek veya canli olmalı.")

    rows = field(payload, "islemler", (list,), "$")
    if not rows:
        raise InvalidInput("$.islemler", "Nihai denetim raporu için en az bir işlem gerekli.")
    today = datetime.now(ISTANBUL).date()
    fixed_limit, multiplier, change_limit = limits
    if market is not None:
        try:
            market_kind, rates, market_events = market_records(market, today, max_age)
        except (InvalidInput, ValueError) as error:
            raise ValueError(f"Özgün piyasa girdisi geçersiz: {error}") from error
        if kind != market_kind:
            raise InvalidInput("$.veri_turu", "Analiz veri türü özgün piyasa girdisiyle uyuşmuyor.")
    native = bool(bank) and "doviz_tutari" in next(iter(bank.values()))[2]
    if native:
        if fixed_limit is not None and not isinstance(fixed_limit, dict):
            raise ValueError("Döviz denetimi için ayrı eşikler gerekli.")
        fixed_limit = audit_limits(fixed_limit)
    elif isinstance(fixed_limit, dict):
        raise ValueError("Döviz eşikleri için doviz_tutari gerekli.")
    histories = defaultdict(list)
    for bank_time, _, bank_row in bank.values():
        customer = bank_row.get("musteri_id")
        if not customer or not customer.strip():
            if complete or (fixed_limit is not None and multiplier is not None):
                raise ValueError("Banka CSV'si geçersiz: musteri_id boş olamaz.")
        else:
            key = (customer, bank_row["doviz_cinsi"]) if native else customer
            value = bank_row["doviz_tutari" if native else "islem_tutari_try"]
            histories[key].append((bank_time, Decimal(value)))
    seen = set()
    decisions = []
    for index, row in enumerate(rows):
        path = f"$.islemler[{index}]"
        transaction_id = field(row, "islem_id", (str,), path)
        if transaction_id in seen or transaction_id not in bank:
            raise InvalidInput(f"{path}.islem_id", "İşlem kimliği yinelenmiş veya banka CSV'sinde bulunamadı.")
        seen.add(transaction_id)
        bank_time, bank_amount, bank_row = bank[transaction_id]
        moment = timestamp(row, "islem_zamani", path)
        if moment != bank_time:
            raise InvalidInput(f"{path}.islem_zamani", "İşlem zamanı banka CSV'siyle uyuşmuyor.")
        currency = field(row, "doviz_cinsi", (str,), path)
        if not re.fullmatch(r"[A-Z]{3}", currency) or currency != bank_row["doviz_cinsi"]:
            raise InvalidInput(f"{path}.doviz_cinsi", "Döviz kodu veya banka CSV'si ile eşleşmesi geçersiz.")

        amount_key = "doviz_tutari" if native else "tutar_try"
        if native and "tutar_try" in row:
            raise InvalidInput(f"{path}.tutar_try", "Döviz işleminde ikinci bir TL tutarı olamaz.")
        total_path = f"{path}.{amount_key}"
        total = field(row, amount_key, (dict,), path)
        if amount(total, total_path) != bank_amount:
            raise InvalidInput(f"{total_path}.deger", "İşlem tutarı banka CSV'siyle uyuşmuyor.")
        source = field(total, "kaynak", (str,), total_path)
        try:
            matches_bank = Path(source).resolve() == bank_path
        except (OSError, ValueError):
            matches_bank = False
        if not matches_bank:
            raise InvalidInput(f"{total_path}.kaynak", "Tutar kaynağı denetlenen banka CSV'si olmalı.")
        if timestamp(total, "uretim_zamani", total_path) != moment:
            raise InvalidInput(f"{total_path}.uretim_zamani", "Tutarın üretim zamanı işlem zamanıyla uyuşmuyor.")

        rate = field(row, "referans_kur", (dict, type(None)), path)
        if rate is not None:
            rate_path = f"{path}.referans_kur"
            amount(rate, rate_path)
            market_source(rate, rate_path, kind)
            published = timestamp(rate, "uretim_zamani", rate_path)
            time_path = f"{rate_path}.uretim_zamani"
            if published > moment:
                raise InvalidInput(time_path, "Referans kur işlemden sonra yayımlanmış.")
            check_age(published, time_path, kind, today, max_age)

        events = field(row, "eslesen_olaylar", (list,), path)
        for event_index, event in enumerate(events):
            event_path = f"{path}.eslesen_olaylar[{event_index}]"
            for key in ("olay_turu", "aciklama"):
                field(event, key, (str,), event_path)
            market_source(event, event_path, kind)
            published = timestamp(event, "yayin_zamani", event_path)
            time_path = f"{event_path}.yayin_zamani"
            if published >= moment:
                raise InvalidInput(time_path, "Piyasa olayı işlemden önce yayımlanmış olmalı.")
            check_age(published, time_path, kind, today, max_age)

        outcome = field(row, "analiz_sonucu", (str,), path)
        if outcome not in LABELS:
            raise InvalidInput(f"{path}.analiz_sonucu", "Analiz sonucu sözleşmedeki değerlerden biri olmalı.")
        missing_rate = currency != "TRY" and rate is None
        if native and outcome == "yetersiz_veri":
            raise InvalidInput(f"{path}.analiz_sonucu", "Döviz tutarı kararı kur eksikliğine bağlı olamaz.")
        if not native and outcome == "piyasa_ile_uyumlu" and missing_rate:
            raise InvalidInput(f"{path}.analiz_sonucu", "Kur bilgisi eksik döviz işlemi piyasa ile uyumlu olarak işaretlenmiş.")
        if outcome == "yetersiz_veri" and not missing_rate:
            raise InvalidInput(f"{path}.analiz_sonucu", "Yetersiz veri sonucu, Ajan 2'nin eksik döviz kuru kuralıyla uyuşmuyor.")
        reason = field(row, "gerekce", (str,), path)
        checks = {}
        if market is not None:
            upstream_signal = verify_market(
                row, path, bank_time, rates.get(currency, {}), market_events, change_limit, checks,
            )
            if (native or outcome == "inceleme_gerekli") and change_limit is not None:
                if ("kur değişimi" in reason.casefold()) != (upstream_signal is True):
                    raise InvalidInput(
                        f"{path}.gerekce", "Kur değişimi sinyali özgün kurlarla yeniden hesaplanan Ajan 2 sonucuyla uyuşmuyor.",
                    )
        customer = bank_row.get("musteri_id")
        key = (customer, currency) if native else customer
        history = [value for time, value in histories[key] if time < bank_time] if key in histories else None
        effective_limit = fixed_limit[currency] if native else fixed_limit
        verify_threshold(row, path, bank_row, history, effective_limit, multiplier, checks)
        label = LABELS[outcome]
        decisions.append({
            "islem_id": transaction_id,
            "islem_zamani": row["islem_zamani"],
            "doviz_cinsi": currency,
            amount_key: total,
            "referans_kur": rate,
            "eslesen_olaylar": events,
            "analiz_sonucu": outcome,
            "denetim_etiketi": label,
            "denetim_gerekcesi": AUDIT_REASONS[label],
            "gerekce": reason,
            "hesaplama_denetimi": checks,
        })
    if complete and (missing := bank.keys() - seen):
        first = min(missing)
        raise InvalidInput("$.islemler", f"Banka CSV'sindeki {len(missing)} işlem eksik. İlk eksik kimlik: {first}.")
    limitations = []
    if native:
        missing = sum(r["hesaplama_denetimi"].get("mutlak_kur_degisim_orani") is None for r in decisions)
        if missing:
            limitations.append(f"{missing} işlemde kur değişimi hesaplanamadı.")
    if market is None:
        limitations.append("Özgün piyasa girdisi yok. Referans kur, önceki kur, oran ve piyasa kaynakları bağımsız doğrulanamadı.")
    if fixed_limit is None or multiplier is None:
        limitations.append("Koşunun tutar eşiği veya medyan çarpanı yok. İşlem eşiği ve eşik kararı doğrulanamadı.")
    if change_limit is None:
        limitations.append("Koşunun kur değişimi eşiği yok. Kur sinyali doğrulanamadı.")
    if not complete:
        limitations.append("Tam CSV kapsamı belirtilmedi. Eksik işlem kontrolü yapılmadı.")
    return {
        "veri_turu": kind,
        "yorum": "İnceleme etiketi takip gerektirir. Piyasa olayının zamansal yakınlığı nedensellik kanıtı oluşturmaz.",
        "islemler": decisions,
        "hesaplama_sinirlari": limitations,
    }


def write_json(path, payload):
    content = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", newline="\n", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            path.hardlink_to(temporary)
        finally:
            stream.close()
            temporary.unlink(missing_ok=True)


def reject_constant(value):
    raise ValueError(f"Geçersiz JSON sayısı: {value}")


def finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        reject_constant(value)
    return parsed


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Yinelenen JSON anahtarı: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig"),
        parse_constant=reject_constant,
        parse_float=finite_float,
        object_pairs_hook=unique_object,
    )


def positive_decimal(value):
    try:
        number = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("Eşik veya çarpan geçerli bir sayı olmalı.") from error
    if not number.is_finite() or not 0 < float(number) < math.inf:
        raise argparse.ArgumentTypeError("Eşik veya çarpan sonlu ve pozitif olmalı.")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--girdi", type=Path, required=True)
    parser.add_argument("--banka", type=Path, default=Path("data/banka-islemleri.csv"))
    parser.add_argument("--yanit", type=Path, required=True)
    parser.add_argument("--rapor", type=Path, required=True)
    parser.add_argument("--azami-yas-gun", type=int, default=7)
    parser.add_argument("--piyasa", type=Path, help="Ajan 2'nin kullandığı özgün piyasa JSON'u")
    parser.add_argument("--tutar-esigi", type=positive_decimal)
    parser.add_argument("--usd-esigi", type=positive_decimal)
    parser.add_argument("--eur-esigi", type=positive_decimal)
    parser.add_argument("--medyan-carpani", type=positive_decimal)
    parser.add_argument("--kur-degisim-orani", type=positive_decimal)
    parser.add_argument("--tam-csv", action="store_true", help="CSV'deki tüm işlemlerin analizde yer almasını zorunlu tut")
    args = parser.parse_args()
    overrides = {code: value for code, value in (("USD", args.usd_esigi), ("EUR", args.eur_esigi))
                 if value is not None}
    if overrides and args.tutar_esigi is not None:
        parser.error("TL ve döviz eşikleri birlikte kullanılamaz.")
    if args.azami_yas_gun < 0:
        parser.error("Azami yaş negatif olamaz.")
    try:
        input_paths = [args.girdi, args.banka]
        if args.piyasa is not None:
            input_paths.append(args.piyasa)
        paths = [path.resolve() for path in (*input_paths, args.yanit, args.rapor)]
    except (OSError, ValueError) as error:
        print(f"Dosya yolu çözümlenemedi: {error}", file=sys.stderr)
        return 1
    if len(set(paths)) != len(paths):
        print("Girdi ve çıktı yolları birbirinden farklı olmalı.", file=sys.stderr)
        return 1
    if any(path.exists() or path.is_symlink() for path in (args.yanit, args.rapor)):
        print("Yeni yanıt ve rapor yolları seçin. Mevcut dosyalar korunur.", file=sys.stderr)
        return 1

    response = {"durum": "onay", "hedef_ajan": "ajan2", "gerekce": "Girdi denetlendi ve nihai rapor üretildi.", "sorunlu_alanlar": []}
    try:
        try:
            bank = {row["islem_id"]: (moment, value, row) for moment, value, row in load_transactions(args.banka)}
        except InvalidInput as error:
            raise ValueError(f"Banka CSV'si geçersiz: {error}") from error
        market = None
        if args.piyasa is not None:
            try:
                market = read_json(args.piyasa)
                if not isinstance(market, dict):
                    raise ValueError("Piyasa girdisi JSON nesnesi olmalı.")
            except (OSError, ValueError, RecursionError) as error:
                raise ValueError(f"Özgün piyasa girdisi okunamadı: {error}") from error
        try:
            payload = read_json(args.girdi)
        except (FileNotFoundError, UnicodeError, ValueError, RecursionError) as error:
            raise InvalidInput("$", f"Ajan 2 girdisi UTF-8 JSON olarak okunamadı. {error}") from error
        report = audit(
            payload, bank, args.banka.resolve(), args.azami_yas_gun,
            market=market, limits=(overrides or args.tutar_esigi, args.medyan_carpani, args.kur_degisim_orani),
            complete=args.tam_csv,
        )
        write_json(args.rapor, report)
    except InvalidInput as error:
        response.update(durum="red", gerekce=str(error), sorunlu_alanlar=[error.path])
    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"Denetim çalıştırılamadı: {error}", file=sys.stderr)
        return 1

    try:
        write_json(args.yanit, response)
    except OSError as error:
        if response["durum"] == "onay":
            args.rapor.unlink(missing_ok=True)
        print(f"Yanıt yazılamadı: {error}", file=sys.stderr)
        return 1
    return 0 if response["durum"] == "onay" else 2


if __name__ == "__main__":
    sys.exit(main())
