"""Gerçek koşunun dosyalarıyla sonuç, hata ve yeni tur görünümünü denetle."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.cekirdek_zincir import banka_uret, tam_rapor_dogrula
from src.senaryo import senaryo

from playwright.sync_api import sync_playwright

RUN = Path("runs/20261222T200813406161Z-72d5b1ab")


def doviz_dosyalari():
    # Arşivdeki eski TL raporunu dönüştürmeden yeni betiklerle döviz raporu üret.
    data = json.loads(Path("reports/ajan1-93/ajan1.json").read_bytes())
    data["veri_turu"] = "ornek"
    with TemporaryDirectory() as folder:
        root = Path(folder)
        market = root / "ajan1-t0.json"
        market.write_text(json.dumps(data), encoding="utf8")
        bank = root / "banka.csv"
        limits, extra = senaryo({"ekler": "\n".join("USD "+str(x) for x in (8000,9000,10000,25000,35000))})
        banka_uret(bank, data, extra)
        args = ["--piyasa", market, "--banka", bank, *(arg for pair in limits for arg in pair)]
        output = root / "ajan2-t0.json"
        subprocess.run([sys.executable, "src/ajan2_analiz.py", "analiz", "--cikti", output, *args], check=True)
        subprocess.run([sys.executable, "src/ajan3_denetim.py", "--girdi", output, "--tam-csv",
                        "--yanit", root / "ajan3-t0.json", "--rapor", root / "rapor-t0.json", *args], check=True)
        files = {p.name: json.loads(p.read_bytes()) for p in root.glob("*.json")}
        tam_rapor_dogrula(files["rapor-t0.json"], bank)
        return files


def kontrol(page):
    olaylar = [json.loads(line) for line in (RUN / "oturum.jsonl").read_text(encoding="utf8").splitlines()]
    assert olaylar[-1]["durum"] == "onay"
    assert next(e for e in olaylar if e["olay"] == "zincir_basladi")["tam_hesaplama_denetimi"]
    assert len({o["beceri"] for o in olaylar if o["olay"]=="beceri_okundu"})==9
    durum = dict(oturum="doviz-panel-testi", tamDenetim=True, calisiyor=False, cikis=0, izin=None, mesajlar=[],izler=olaylar,
                 olaylar=[e for e in olaylar if e["olay"] in ("ajan_basladi","ara_dosya","zincir_bitti")],
                 dosyalar=doviz_dosyalari())
    def goster():
        page.evaluate("s=>guncelle(s)",durum)
    page.click("#bes")
    assert "505" in page.inner_text("#adet")
    page.click(".advanced summary")
    assert page.input_value("#usd") == "20981.53"
    assert page.input_value("#eur") == "22103.20"
    page.fill("#carpan","4")
    assert "4×" in page.inner_text("#limits")
    page.fill("#carpan","3")
    page.click(".advanced summary")
    ekran = Path("docs" if "--ekran" in sys.argv else "runs/panel-test")
    ekran.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=ekran/"web-demo.png")
    page.set_viewport_size(dict(width=390,height=844))
    page.screenshot(path=ekran/"web-demo-390.png",full_page=True)
    assert page.evaluate("document.body.scrollWidth") == 390
    goster()
    assert page.evaluate("document.body.scrollWidth") == 390
    page.select_option("#ajanFiltre","ajan2")
    page.select_option("#olayFiltre","beceri_okundu")
    assert page.locator("#terminal .line").count()==3
    for genislik in (768,1024,1280):
        page.set_viewport_size(dict(width=genislik,height=900))
        assert page.evaluate("document.body.scrollWidth")==genislik
    page.set_viewport_size(dict(width=1440,height=950))
    assert page.is_visible("#nihaiBolum"), page.inner_text("#karar")
    assert "505 / 505" in page.inner_text("#karar")
    page.locator("#ajan2 input").fill("EK-")
    assert page.locator("#ajan2 tbody tr").count() == 5
    page.locator("#akis").screenshot(path=ekran/"web-sonuc.png")
    for key,limit in [("EK-4","27.000,00 USD"),("EK-5","28.500,00 USD")]:
        page.select_option("#karsilastir select",key)
        assert limit in page.inner_text(".audit")
    page.locator("#nihaiBolum").screenshot(path=ekran/"web-denetim.png")
    with page.expect_download() as download:
        page.click("#raporIndir")
    assert json.loads(download.value.path().read_text(encoding="utf8")) == durum["dosyalar"]["rapor-t0.json"]
    item = durum["dosyalar"]["rapor-t0.json"]["islemler"][0]
    checks = item["hesaplama_denetimi"]
    cevap = durum["dosyalar"]["ajan3-t0.json"]

    def engellendi(key):
        goster()
        assert page.is_hidden("#nihaiBolum"), key
        assert "Eksik" in page.inner_text("#ajan3Durum"), key
        assert not page.locator("#raporIndir").get_attribute("href"), key

    for obj, key in [(item, "gerekce"), (item, "denetim_etiketi"),
                     (checks, "gecmis_medyan"), (checks, "onceki_kur"),
                     (checks, "mutlak_kur_degisim_orani"),
                     (item, "islem_zamani"), (item, "eslesen_olaylar"),
                     (item["doviz_tutari"], "kaynak"), (cevap, "hedef_ajan"),
                     (cevap, "gerekce"), (cevap, "sorunlu_alanlar")]:
        original = obj.pop(key)
        engellendi(key)
        obj[key] = original

    for obj, key, bad in [(item["referans_kur"], "deger", 1),
                          (checks, "mutlak_kur_degisim_orani", "9"),
                          (checks, "islem_esigi", "1" if item["analiz_sonucu"] == "piyasa_ile_uyumlu" else "999999999")]:
        original = obj[key]
        obj[key] = bad
        engellendi(key)
        obj[key] = original
    goster()
    assert page.is_visible("#nihaiBolum")
    rows = durum["dosyalar"]["ajan2-t0.json"]["islemler"]
    ilk = rows[0]["islem_id"]
    for kimlik in (rows[1]["islem_id"], "  ", 123):
        rows[0]["islem_id"] = kimlik
        goster()
        assert page.inner_text("#ajan2Durum") == "Hata"
        assert not page.locator("#ajan2 table").count()
        assert page.is_hidden("#nihaiBolum")
        assert not page.locator("#raporIndir").get_attribute("href")
    rows[0]["islem_id"] = ilk
    goster()
    assert page.is_visible("#nihaiBolum")
    durum["tamDenetim"]=False
    goster()
    goster()
    assert page.is_hidden("#nihaiBolum") and "Eksik" in page.inner_text("#ajan3Durum")
    durum["tamDenetim"]=True
    durum["olaylar"].pop()
    durum.update(cikis=None,calisiyor=True)
    durum["dosyalar"]["ajan3-t0.json"]=dict(durum="red",hedef_ajan="ajan2",gerekce="Test",sorunlu_alanlar=["analiz_sonucu"])
    goster()
    assert "analiz_sonucu" in page.inner_text("#karar") and page.is_hidden("#nihaiBolum")
    durum["olaylar"].append(dict(olay="ajan_basladi",ajan="ajan2",tur=1))
    goster()
    assert not page.locator("#ajan2 table").count() and page.is_hidden("#nihaiBolum")
    assert not page.locator("#raporIndir").get_attribute("href")


if __name__ == "__main__":
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH",str(Path(".venv/playwright-browsers").resolve()))
    code="from src.web_demo import sun;from pathlib import Path;import sys,os;sun(Path.cwd(),sys.executable,os.environ,0,False)"
    with subprocess.Popen([sys.executable,"-u","-c",code],stdout=subprocess.PIPE) as server:
        try:
            url=server.stdout.readline().decode("ascii",errors="ignore").split()[-1]
            with sync_playwright() as pw:
                browser=pw.chromium.launch()
                page=browser.new_page(viewport=dict(width=1440,height=950))
                page.set_default_timeout(5000)
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.add_init_script("window.setInterval=()=>0")
                with page.expect_response("**/api/durum"):
                    page.goto(url)
                page.wait_for_function("document.querySelector('#ajan2').children.length>0")
                kontrol(page)
                assert not errors,errors
                browser.close()
                print("Panel OK")
        finally:
            server.terminate()
