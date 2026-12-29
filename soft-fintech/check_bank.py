"""Exercise the browser against an existing approved session only."""
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page(viewport=dict(width=1280,height=720))
    errors=[]
    p.on("pageerror",lambda e:errors.append(str(e)))
    p.goto("http://127.0.0.1:8795/studio")
    p.wait_for_selector(".node")
    p.click('[data-tab="history"]')
    p.locator("#other .between").filter(has_text="Onaylandı").first.locator("button").first.click()
    p.wait_for_selector(".tiles")
    print(p.locator(".tiles").inner_text())
    assert p.evaluate("s.transactions.length===s.summary.amounts.n")
    p.select_option("#reason",index=1)
    p.click("#sortTL")
    p.locator("summary.entry").first.click()
    detail=p.locator(".entries details[open]")
    assert detail.locator(".proofbar").count()==2
    assert all(k in detail.inner_text() for k in ["Eşik aşımı","Ajan 2","Ajan 3","Eksik bilgiler","Nihai değerlendirme"])
    assert p.evaluate("s.transactions.filter(review).every(r=>r.signals && r.final && r.missing && r.pct!=null)")
    assert p.evaluate("document.querySelectorAll('progress').length>0")
    assert p.evaluate("document.querySelector('summary b').textContent===s.transactions.filter(review).filter(r=>r.control===reasonFilter).sort((a,b)=>tl(b)-tl(a))[0].islem_id")
    for kind in ("xlsx","pdf"):
        with p.expect_download(timeout=60000) as d:
            p.click('[data-do="'+kind+'"]')
        path=Path("checks")/d.value.suggested_filename
        d.value.save_as(path)
        print(path,path.stat().st_size)
        assert path.read_bytes().startswith(b'%PDF' if kind=='pdf' else b'PK')
    p.click('nav [data-tab="bank"]')
    p.click("#nextPage")
    assert p.locator(".entries details").count()==25
    assert not errors,errors
    b.close()

