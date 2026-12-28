"""Run against the local web panel using saved Ajan 2 / Ajan 3 outputs."""

import argparse
from collections import Counter
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def oku(yol):
    return json.loads(yol.read_text(encoding="utf-8"))


def kontrol(page, analiz, rapor, ekran):
    rows = analiz["islemler"]
    ids = [r["islem_id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert Counter(ids) == Counter(r["islem_id"] for r in rapor["islemler"])
    sayi = Counter(i["analiz_sonucu"] for i in rows)
    durum = dict(oturum="prova", cikis=0, calisiyor=False, mesajlar=[], izin=None,
                 olaylar=[dict(olay="ajan_basladi", ajan="ajan2", tur=0)],
                 dosyalar={"ajan2-t0.json": analiz})
    page.evaluate("s => guncelle(s)", durum)
    panel = page.locator("#ajan2")
    assert list(map(int, panel.locator(".a2-kartlar strong").all_inner_texts())) == [
        len(rows), sayi["piyasa_ile_uyumlu"], sayi["inceleme_gerekli"], sayi["yetersiz_veri"]]
    assert page.evaluate("""() => {
        const graph = document.querySelector('.a2-grafik');
        return Math.abs([...graph.children].reduce((sum, n) => sum + parseFloat(n.style.width), 0) - 100) < .001;
    }""")
    if ekran:
        ekran.mkdir(exist_ok=True, parents=True)
        for width in (1440, 390):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator(".a2-genis").screenshot(path=ekran / f"ajan2-{width}.png")
    assert panel.evaluate("""(root, amounts) => {
        const fmt = new Intl.NumberFormat("tr-TR", {minimumFractionDigits:2,maximumFractionDigits:2});
        const ids = [];
        const next = root.querySelector('.a2-alt button:last-child');
        for (let n = 0; n < 200; n++) {
            for (const row of root.querySelectorAll('tbody tr')) {
                if (row.cells[2].textContent !== fmt.format(amounts[ids.length][0]) + " " + amounts[ids.length][1]) return false;
                ids.push(row.cells[0].textContent);
            }
            if (next.disabled) return ids;
            next.click();
        }
    }""", [[r["doviz_tutari"]["deger"],r["doviz_cinsi"]] for r in rows]) == ids
    panel.locator(".incele:is(button)").click()
    hedef = next(r for r in rows if r["analiz_sonucu"] == "inceleme_gerekli")
    panel.locator("select").select_option(hedef["doviz_cinsi"])
    panel.locator("input").fill(hedef["islem_id"])
    assert panel.locator("tbody th").first.inner_text() == hedef["islem_id"]
    panel.locator("tbody summary").first.click()
    assert panel.locator("tbody details p").first.inner_text() == hedef["gerekce"]
    panel.locator("input").fill("eslesmeyen-kimlik")
    assert panel.locator("tbody tr").count() == 0
    durum["olaylar"][0]["tur"] = 1
    durum["calisiyor"] = True
    page.evaluate("s => guncelle(s)", durum)
    assert "analiz ediliyor" in panel.inner_text() and not panel.locator("table").count()
    for deger, mesaj in [([], "gösterilecek işlem yok"), ([{}], "geçersiz")]:
        durum["dosyalar"]["ajan2-t1.json"] = {"islemler": deger}
        page.evaluate("s => guncelle(s)", durum)
        assert mesaj in panel.inner_text()
    print(len(ids), sayi)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("analiz", type=Path)
    parser.add_argument("rapor", type=Path)
    parser.add_argument("--ekran", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("**/api/durum", lambda route: route.abort())
        page.goto(args.url)
        kontrol(page, oku(args.analiz), oku(args.rapor), args.ekran)
        assert not errors, errors
        browser.close()
