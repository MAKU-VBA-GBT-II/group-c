"""Depo kökünde python tests/tcmb_tarayici.py ile çalıştırın."""
import json
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright


def kontrol(page):
    p = Path("runs/20261215T083641670214Z-a7564349/ajan1-t0.json")
    veri = json.loads(p.read_text(encoding="utf-8"))
    veri["veri_turu"] = "ornek"
    usd, eur = veri["kurlar"]
    durum = dict(oturum="ornek", olaylar=[], dosyalar={}, mesajlar=[], izin=None, cikis=None, calisiyor=False)
    panel = page.locator("#piyasa")

    def goster(baslik, adet):
        page.evaluate("s => guncelle(s)", durum)
        assert page.inner_text("#ajan1Durum") == baslik, panel.inner_text()
        assert panel.locator("a").count() == adet
        if not adet:
            assert "51,1383" not in panel.inner_text()

    goster("Bekliyor", 0)
    durum["calisiyor"] = True
    durum["olaylar"].append(dict(olay="ajan_basladi", ajan="ajan1", tur=0))
    goster("Yükleniyor", 0)
    durum["dosyalar"]["ajan1-t0.json"] = veri
    goster("Hazır", 2)
    assert panel.locator("strong").all_text_contents() == ["51,1383 TL", "55,0530 TL"]
    assert panel.inner_text().count("14.12.2026 · 15:30 TSİ") == 2
    for link in panel.locator("a").all():
        assert link.get_attribute("href") == usd["alis_kuru_try"]["kaynak"]
    klasor = Path("docs/issue-80")
    klasor.mkdir(parents=True, exist_ok=True)
    for w in (390, 1440):
        page.set_viewport_size({"width": w, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        panel.evaluate("el => el.scrollIntoView({block:'center'})")
        box = panel.bounding_box()
        page.screenshot(path=klasor / f"tcmb-{w}.png",
                        clip=dict(x=0, y=box["y"]-10, width=w, height=box["height"]+20))
    veri["kurlar"] = [usd]
    goster("Eksik kur", 1)
    assert "55,0530" not in panel.inner_text()
    veri["kurlar"] = []
    goster("Veri yok", 0)
    veri["kurlar"] = [eur]
    eur["alis_kuru_try"]["kaynak"] = "https://www.tcmb.gov.tr.example.org/kurlar/202612/14122026.xml"
    goster("Hata", 0)
    veri["kurlar"] = [usd]
    durum["olaylar"].append(dict(olay="ajan_basladi", ajan="ajan2", tur=1))
    goster("Eksik kur", 1)
    durum["olaylar"].append(dict(olay="red_zarfi", ajan="ajan2", hedef_ajan="ajan1", tur=1))
    goster("Reddedildi", 0)
    durum["olaylar"].append(dict(olay="ajan_basladi", ajan="ajan1", tur=2))
    goster("Yükleniyor", 0)
    durum["dosyalar"]["ajan1-t2.json"] = {"durum": "red"}
    goster("Reddedildi", 0)


if __name__ == "__main__":
    kod = "from src.web_demo import sun;from pathlib import Path;import sys,os;sun(Path.cwd(),sys.executable,os.environ,0,False)"
    with subprocess.Popen([sys.executable, "-c", kod], stdout=subprocess.PIPE) as sunucu:
        try:
            adres = sunucu.stdout.readline().decode("ascii", errors="ignore").split()[-1]
            with sync_playwright() as pw:
                tarayici = pw.chromium.launch()
                sayfa = tarayici.new_page()
                sayfa.add_init_script("window.setInterval = () => 0")
                with sayfa.expect_response("**/api/durum"):
                    sayfa.goto(adres)
                kontrol(sayfa)
                tarayici.close()
                print("TCMB OK")
        finally:
            sunucu.terminate()
