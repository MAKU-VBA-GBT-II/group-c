"""Kayıtlı iki kurla birleşik panel kontrolü. Depo kökünde python -m tests.pm_panel <ajan1.json>."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from src.cekirdek_zincir import banka_uret
from src.senaryo import senaryo
from tests.ajan2_panel_kontrol import kontrol, oku


def dene(page, piyasa, klasor, ayar):
    esikler, ekler = senaryo(ayar)
    args = [v for pair in esikler for v in pair]
    banka = klasor / "banka.csv"
    analiz = klasor / "analiz.json"
    rapor = klasor / "rapor.json"
    banka_uret(banka, oku(piyasa), ekler)
    ortak = ["--piyasa", piyasa, "--banka", banka, *args]
    subprocess.run([sys.executable, "src/ajan2_analiz.py", "analiz", "--cikti", analiz,
                    "--canli-zorunlu", *ortak], check=True)
    subprocess.run([sys.executable, "src/ajan3_denetim.py", "--girdi", analiz, "--tam-csv",
                    "--rapor", rapor, "--yanit", klasor / "yanit.json", *ortak], check=True)
    veri = oku(analiz)
    assert len(veri["islemler"]) == 500 + len(ekler)
    for row in veri["islemler"]:
        assert row["doviz_tutari"]["kaynak"] == banka.as_posix()
        assert row["doviz_tutari"]["uretim_zamani"]
    kontrol(page, veri, oku(rapor), None)
    if not ayar:
        durum = dict(oturum="prova", cikis=0, calisiyor=False, mesajlar=[], izin=None,
                     olaylar=[dict(olay="ajan_basladi", ajan=a, tur=0) for a in ('ajan1', 'ajan2', 'ajan3')],
                     dosyalar={"ajan1-t0.json": oku(piyasa), "ajan2-t0.json": veri})
        page.evaluate("s => guncelle(s)", durum)
        assert page.locator("#piyasa a").count() == 2
        assert page.locator("#ajan2 tbody tr").count() > 0
        for width in (390, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(path=f"runs/panel-{width}.png", full_page=True)


def main(piyasa):
    kod = ("from src.web_demo import sun;from pathlib import Path;import sys,os;"
           "sun(Path.cwd(),sys.executable,os.environ,0,False)")
    with subprocess.Popen([sys.executable, "-c", kod], stdout=subprocess.PIPE) as sunucu:
        try:
            url = sunucu.stdout.readline().decode("ascii", errors="ignore").split()[-1]
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                errors = []
                page = browser.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.set_default_timeout(6000)
                page.add_init_script("window.setInterval = () => 0")
                for ayar in ({}, {"ekler": "USD 650000.50\nEUR 25000\nUSD 50\nEUR 200\nUSD 100"},
                             {"usd": 300000}, {"eur": 300000}, {"carpan": 2}, {"oran": 1}):
                    with page.expect_response("**/api/durum"):
                        page.goto(url)
                    with TemporaryDirectory() as klasor:
                        print(ayar)
                        dene(page, piyasa, Path(klasor), ayar)
                    assert not errors, errors
                browser.close()
        finally:
            sunucu.terminate()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
