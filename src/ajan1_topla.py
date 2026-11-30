"""ECB karar arşivinden Ajan 2 için canlı piyasa olayları toplar."""

import argparse
import asyncio
from datetime import date, datetime, time, timezone
import json
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo

from playwright.async_api import async_playwright


ORIGIN = "https://www.ecb.europa.eu"
ARCHIVE = f"{ORIGIN}/press/govcdec/mopo/html/index.en.html"
USER_AGENT = "VBA-Bankacilik-Ajan1"


async def collect(channel):
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(channel=channel)
        context = await browser.new_context(user_agent=USER_AGENT, service_workers="block")
        robots_url = f"{ORIGIN}/robots.txt"
        response = await context.request.get(robots_url, max_redirects=0, timeout=15000)
        if not response.ok:
            raise RuntimeError(f"robots.txt okunamadı (HTTP {response.status}).")
        robots = RobotFileParser(robots_url)
        robots.parse((await response.text()).splitlines())
        delay = max(5, robots.crawl_delay(USER_AGENT) or 0)
        last_request = monotonic()
        request_lock = asyncio.Lock()

        async def limit_request(route):
            nonlocal last_request
            request = route.request
            url = urlsplit(request.url)
            if (
                url.scheme != "https"
                or url.netloc != "www.ecb.europa.eu"
                or request.resource_type not in {"document", "script", "stylesheet", "xhr", "fetch"}
                or not robots.can_fetch(USER_AGENT, request.url)
            ):
                await route.abort()
                return
            async with request_lock:
                await asyncio.sleep(max(0, last_request + delay - monotonic()))
                last_request = monotonic()
                response = await route.fetch(max_redirects=0, timeout=15000)
                await route.fulfill(response=response)

        await context.route("**/*", limit_request)
        page = await context.new_page()
        response = await page.goto(ARCHIVE, wait_until="commit", timeout=120000)
        if response is None or not response.ok:
            raise RuntimeError("ECB karar listesi açılamadı.")
        archive = page.locator("#lazyload-container")
        await archive.evaluate("element => element.scrollIntoView()")
        link = archive.locator("dd .title a").first
        await link.wait_for(state="attached", timeout=120000)
        record = await link.evaluate("""link => ({
            date: link.closest('dd').previousElementSibling.getAttribute('isoDate'),
            url: link.href
        })""")
        await context.unroute_all(behavior="ignoreErrors")
        await browser.close()
    return record


def normalize(record):
    publication_date = date.fromisoformat(record["date"])
    url = urlsplit(record["url"])
    if url.scheme != "https" or url.netloc != "www.ecb.europa.eu" or not url.path.startswith("/press/pr/date/"):
        raise ValueError("ECB duyuru bağlantısı geçersiz.")
    # ECB arşivi kararların yayımlanma saatini 14.15 Frankfurt saati olarak belirtir.
    published = datetime.combine(publication_date, time(14, 15), ZoneInfo("Europe/Berlin"))
    return {
        "veri_turu": "canli",
        "kurlar": [],
        "piyasa_olaylari": [{
            "olay_turu": "faiz_karari",
            "yayin_zamani": published.isoformat(),
            "aciklama": "Avrupa Merkez Bankası para politikası kararlarını yayımladı.",
            "kaynak": url.geturl(),
        }],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cikti", type=Path, default=Path("data/canli-ajan1.json"))
    parser.add_argument("--tarayici", choices=["msedge", "chrome"], help="Kurulu tarayıcı kanalı")
    args = parser.parse_args()
    payload = normalize(asyncio.run(collect(args.tarayici)))
    args.cikti.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{datetime.now(timezone.utc).isoformat()} | ECB | 1 olay | {args.cikti}")


if __name__ == "__main__":
    main()
