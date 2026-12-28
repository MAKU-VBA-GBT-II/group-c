"""Read-only verification using real demo records; never starts a financial task."""
from pathlib import Path
from playwright.sync_api import sync_playwright

dest=Path(__file__).parent/"checks"
dest.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":1020})
    page.set_default_timeout(15000)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:8790/")
    page.wait_for_timeout(2000)
    print(errors,page.inner_text("body")[:550],flush=True)
    page.wait_for_selector(".agent",timeout=3000)
    print(page.inner_text("#context"),flush=True)
    page.screenshot(path=dest/"overview.png",full_page=True)
    page.locator("nav a").nth(4).click()
    page.locator(".entry").filter(has_text="Onaylandı").first.locator("button").click()
    page.locator("#context").filter(has_text="Onaylandı").wait_for()
    for kind in ["xlsx","pdf"]:
        with page.expect_download(timeout=45000) as received:
            page.locator('[data-act="'+kind+'"]').click()
        received.value.save_as(dest/("report."+kind))
    page.locator('[data-act="rows"]').click()
    page.wait_for_selector("dialog table")
    assert page.locator("dialog tbody tr").count()==500
    page.locator("#close").click()
    for i in (1,2,3,6,0):
        page.locator("nav a").nth(i).click()
        page.wait_for_timeout(150)
    page.locator('[data-card="1"]').click()
    assert "ACP oturumu" in page.inner_text("#content")
    print(page.inner_text("#content")[:150])
    page.locator("#close").click()
    for w in (1440,1024,768,390):
        page.set_viewport_size({"width":w,"height":1040})
        print(w,page.evaluate("document.documentElement.scrollWidth"))
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        if w in (390,1440):
            page.screenshot(path=dest/f"report-{w}.png",full_page=True)
    browser.close()
    assert not errors,errors
