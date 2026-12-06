"""ECB karar arşivinden Ajan 2 için canlı piyasa olayları toplar."""

import argparse
import asyncio
from datetime import date, datetime, time, timezone
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from time import monotonic
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo

ORIGIN = "https://www.ecb.europa.eu"
ARCHIVE = f"{ORIGIN}/press/govcdec/mopo/html/index.en.html"
USER_AGENT = "VBA-Bankacilik-Ajan1"


async def collect(channel, timeout_ms):
    from playwright.async_api import Error, TimeoutError, async_playwright

    try:
        return await collect_ecb(async_playwright, Error, TimeoutError, channel, timeout_ms)
    except TimeoutError as error:
        raise RuntimeError("ECB sayfası zamanında yüklenmedi veya dinamik listede karar kaydı bulunamadı.") from error
    except Error as error:
        raise RuntimeError(f"ECB tarayıcı çalıştırması başarısız: {error}") from error


async def collect_ecb(async_playwright, browser_error, timeout_error, channel, timeout_ms):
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
                try:
                    response = await route.fetch(max_redirects=0, timeout=15000)
                except (OSError, RuntimeError, browser_error):
                    await route.abort()
                    return
                await route.fulfill(response=response)

        await context.route("**/*", limit_request)
        page = await context.new_page()
        response = await page.goto(ARCHIVE, wait_until="commit", timeout=timeout_ms)
        if response is None or not response.ok:
            raise RuntimeError("ECB karar listesi açılamadı.")
        archive = page.locator("#lazyload-container")
        await archive.evaluate("element => element.scrollIntoView()", timeout=timeout_ms)
        link = archive.locator("dd .title a").first
        try:
            await link.wait_for(state="attached", timeout=min(timeout_ms, 20000))
            record = await link.evaluate("""link => ({
                date: link.closest('dd')?.previousElementSibling?.getAttribute('isoDate'),
                url: link.href
            })""", timeout=timeout_ms)
        except timeout_error:
            record = await archive.evaluate("""async (element, timeout) => {
                const list = element.dataset.snippets?.split(',')[0]?.trim();
                if (!list) return null;
                const response = await fetch(list, {signal: AbortSignal.timeout(timeout)});
                if (!response.ok) throw new Error('ECB liste HTTP ' + response.status);
                const listDocument = new DOMParser().parseFromString(await response.text(), 'text/html');
                const link = listDocument.querySelector('dd .title a');
                if (!link) return null;
                return {
                    date: link.closest('dd')?.previousElementSibling?.getAttribute('isoDate'),
                    url: new URL(link.getAttribute('href'), response.url).href
                };
            }""", timeout_ms, timeout=timeout_ms)
        await context.unroute_all(behavior="ignoreErrors")
        await browser.close()
    return record


def normalize(record):
    if not record:
        raise ValueError("ECB karar listesinde kayıt bulunamadı.")
    if not record.get("date") or not record.get("url"):
        raise ValueError("ECB karar kaydının tarihi veya bağlantısı eksik.")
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


def read_rejection(path):
    rejection = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(rejection, dict) or rejection.get("durum") != "red" or rejection.get("hedef_ajan") != "ajan1":
        raise ValueError("Yeniden toplama girdisi Ajan 1'e yöneltilmiş bir red zarfı olmalı.")
    reason = rejection.get("gerekce")
    fields = rejection.get("sorunlu_alanlar")
    if not isinstance(reason, str) or not reason.strip() or not isinstance(fields, list) or not fields or any(
        not isinstance(field, str) or not field.strip() for field in fields
    ):
        raise ValueError("Red zarfında gerekçe ve en az bir sorunlu alan gerekli.")
    return reason, fields


def publish(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as stream:
        pending = Path(stream.name)
    try:
        pending.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cikti", type=Path, default=Path("data/canli-ajan1.json"))
    parser.add_argument("--tarayici", choices=["msedge", "chrome"], help="Kurulu tarayıcı kanalı")
    parser.add_argument("--red", type=Path, help="Ajan 1'e yöneltilmiş red zarfı")
    parser.add_argument("--bekleme-sn", type=int, default=120, help="Sayfa ve liste adımı için bekleme sınırı")
    args = parser.parse_args()
    if args.bekleme_sn <= 0:
        parser.error("--bekleme-sn pozitif olmalı.")
    try:
        if args.red:
            if args.red.resolve() == args.cikti.resolve():
                raise ValueError("Red zarfı ve çıktı farklı dosyalarda olmalı.")
            reason, fields = read_rejection(args.red)
            print(json.dumps({"yeniden_toplama": True, "gerekce": reason, "sorunlu_alanlar": fields},
                             ensure_ascii=False), flush=True)
        payload = normalize(asyncio.run(collect(args.tarayici, args.bekleme_sn * 1000)))
        publish(args.cikti, payload)
    except (ImportError, OSError, RuntimeError, ValueError, KeyError) as error:
        print(f"Ajan 1 başarısız: {error}", file=sys.stderr)
        return 1
    print(f"{datetime.now(timezone.utc).isoformat()} | ECB | 1 olay | {args.cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
