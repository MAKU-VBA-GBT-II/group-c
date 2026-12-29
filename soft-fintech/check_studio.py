"""Read-only UI checks against completed real ACP sessions."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page()
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.set_default_timeout(9000)
    p.goto("http://127.0.0.1:8795/studio")
    p.locator(".node").first.wait_for()
    for w,h in ((1366,768),(1280,720),(1920,1080),(390,844)):
        p.set_viewport_size({"width":w,"height":h})
        result=p.evaluate("""()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight,
            [...document.querySelectorAll('.stage .panel:not(.stream),.node')].filter(x=>x.scrollHeight>x.clientHeight+2).map(x=>x.className)]""")
        print(w,h,result,flush=True)
        assert result[0]<=w and (w<981 or result[1]<=h)
    p.set_viewport_size({"width":1366,"height":768})
    p.click('[data-tab="history"]')
    p.locator("#other .between").filter(has_text="Onaylandı").first.locator("button").first.click()
    p.locator(".reporthead").wait_for()
    p.screenshot(path="checks/studio-report.png")
    print(p.locator(".reporthead").inner_text())
    p.click('[data-do="rows"]')
    p.locator("dialog tbody tr").first.wait_for()
    assert p.locator("dialog tbody tr").count()==500
    p.click("#close")
    p.click('[data-tab="history"]')
    p.locator("#other .between").filter(has_text="Onaylandı").last.locator("button").last.click()
    p.locator("dialog[open]").wait_for()
    assert p.locator("dialog tbody tr").count()==8
    browser.close()
    assert not errors, errors
