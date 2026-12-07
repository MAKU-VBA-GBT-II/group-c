"""TCMB tarihli bültenlerini özgün banka işlemleriyle analiz için toplar."""

import argparse
from datetime import date, timedelta
from pathlib import Path
import sys
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from xml.etree.ElementTree import ParseError

from ajan1_topla import TCMB, USER_AGENT, normalize_tcmb, publish


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baslangic", type=date.fromisoformat, required=True)
    parser.add_argument("--bitis", type=date.fromisoformat, required=True)
    parser.add_argument("--cikti", type=Path, required=True)
    parser.add_argument("--kayit", type=Path, required=True)
    args = parser.parse_args()
    if args.baslangic > args.bitis or args.cikti.resolve() == args.kayit.resolve():
        parser.error("Tarih aralığı geçerli ve çıktı yolları farklı olmalı.")

    last_request = monotonic()
    delay = 0

    def read(url):
        nonlocal last_request
        sleep(max(0, last_request + delay - monotonic()))
        last_request = monotonic()
        with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=20) as response:
            return response.read()

    robots_url = f"{TCMB}/robots.txt"
    robots = RobotFileParser(robots_url)
    try:
        robots.parse(read(robots_url).decode("utf-8").splitlines())
    except HTTPError as error:
        if error.code != 404:
            raise
    delay = max(5, robots.crawl_delay(USER_AGENT) or 0)
    payload = {"veri_turu": "canli", "kurlar": [], "piyasa_olaylari": []}
    log = {"bulten_tarihleri": [], "bulten_bulunamayan_gunler": [], "okuma_hatalari": []}
    for offset in range((args.bitis - args.baslangic).days + 1):
        day = args.baslangic + timedelta(days=offset)
        url = f"{TCMB}/kurlar/{day:%Y%m}/{day:%d%m%Y}.xml"
        if robots.last_checked and not robots.can_fetch(USER_AGENT, url):
            raise ValueError(f"TCMB robots.txt bülten yoluna izin vermiyor: {url}")
        try:
            rates = normalize_tcmb(read(url), enforce_freshness=False)["kurlar"]
            if any(rate["tarih"] != day.isoformat() for rate in rates):
                raise ValueError("Bülten tarihi istenen tarihle uyuşmuyor.")
        except HTTPError as error:
            if error.code == 404:
                log["bulten_bulunamayan_gunler"].append(day.isoformat())
            else:
                log["okuma_hatalari"].append({"tarih": day.isoformat(), "hata": str(error)})
        except (OSError, ValueError, KeyError, ParseError) as error:
            log["okuma_hatalari"].append({"tarih": day.isoformat(), "hata": str(error)})
        else:
            log["bulten_tarihleri"].append(day.isoformat())
            payload["kurlar"].extend(rates)
    publish(args.kayit, log)
    if log["okuma_hatalari"] or not payload["kurlar"]:
        print(f"Arşiv toplama tamamlanamadı. Kontrol kaydı: {args.kayit}", file=sys.stderr)
        return 1
    publish(args.cikti, payload)
    print(f"{len(log['bulten_tarihleri'])} bülten, {len(payload['kurlar'])} kur")
    return 0


if __name__ == "__main__":
    sys.exit(main())
