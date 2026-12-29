"""Offline regression of the final browser update using the completed real run."""
from playwright.sync_api import sync_playwright
import json
from pathlib import Path
log=[json.loads(x) for x in Path("checks/live-test.log").read_text(encoding="utf-16").splitlines() if x.startswith("{")]
last=log[-1]
count=next(e["count"] for e in reversed(log) if e["live"] and e["id"]==last["id"])
with sync_playwright() as p:
    b=p.chromium.launch()
    page=b.new_page(viewport=dict(width=1366,height=768))
    page.goto("http://127.0.0.1:8795/studio")
    page.locator(".node").first.wait_for()
    assert page.evaluate("s.session")==last["id"]
    assert page.evaluate("s.summary.complete")
    assert page.evaluate("document.documentElement.scrollHeight")<=768
    page.screenshot(path="checks/sonuc-ekrani.png")
    page.evaluate("""n=>{clearTimeout(timer);lastCount=n;watch=s.session;draw()}""",count)
    packets=page.locator("#routes circle").count()
    assert packets==2,packets
    page.locator(".reporthead").wait_for(timeout=5000)
    print("Verified",last["id"],"final packet count",packets,"report open")
    b.close()
