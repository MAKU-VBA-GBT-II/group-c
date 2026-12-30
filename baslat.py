"""Grup C terminal arayüzü için izole Python ve Chromium kurulumu."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen
import venv

from src.kayit_gizlilik import guvenli_ortam
from src.acp_kurulum import codex_kurulumunu_dogrula


KOK = Path(__file__).resolve().parent
ORTAM = KOK / ".venv"
GEREKSINIMLER = KOK / "requirements.txt"
KURULUM_KAYDI = ORTAM / ".grup-c-kurulum"
PYTHON = ORTAM / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

PAKET_KONTROLU = """
from zoneinfo import ZoneInfo
import matplotlib
import pandas
import playwright
import tzdata
ZoneInfo("Europe/Istanbul")
"""
TARAYICI_KONTROLU = """
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as playwright:
    if not Path(playwright.chromium.executable_path).is_file():
        raise SystemExit("Playwright Chromium yürütülebilir dosyası eksik.")
    browser = playwright.chromium.launch()
    browser.close()
"""


def kurulum_ortami():
    ortam = guvenli_ortam(os.environ)
    for anahtar in ("PYTHONHOME", "PYTHONPATH", "PYTHONUSERBASE", "PIP_TARGET", "PIP_PREFIX", "PIP_USER"):
        ortam.pop(anahtar, None)
    ortam["PYTHONUTF8"] = "1"
    ortam["PLAYWRIGHT_BROWSERS_PATH"] = str(ORTAM / "playwright-browsers")
    return ortam


def python_calistir(ortam, *argumanlar, **secenekler):
    # -I yalnız kurulum ve doğrulama komutlarında kullanılır.
    if argumanlar and argumanlar[0] == "-I":
        uzun = any(a in ("install", "install-deps", "ensurepip") for a in argumanlar)
        secenekler.setdefault("timeout", 600 if uzun else 90)
    return subprocess.run([str(PYTHON), *argumanlar], cwd=KOK, env=ortam, **secenekler)


def chromium_dogrula(ortam):
    kontrol = ("-I", "-c", TARAYICI_KONTROLU)
    if sys.platform == "linux":
        sonuc = python_calistir(ortam, *kontrol, capture_output=True)
        if sonuc.returncode == 0:
            return
        deps = ("-I", "-m", "playwright", "install-deps", "chromium")
        hata = sonuc.stderr.decode("utf-8", errors="replace")
        kutuphane_hatasi = any(imza in hata.lower() for imza in (
            "missing libraries", "missing dependencies", "error while loading shared libraries",
        ))
        if kutuphane_hatasi or python_calistir(ortam, *deps, "--dry-run", capture_output=True).returncode:
            print("Playwright, Chromium için Linux sistem paketlerini paket yöneticisiyle kuracak. "
                  "Bu işlem yönetici izni gerektirebilir.", flush=True)
            otomatik_izin = ortam.get("GRUP_C_LINUX_DEPS_ONAY") == "1"
            izin = otomatik_izin or (
                sys.stdin.isatty() and input("Sistem paketleri kurulsun mu? [e/H] ").strip().lower() == "e"
            )
            if not izin:
                raise ValueError("Linux sistem paketi kurulumu onaylanmadı. Etkileşimli terminalde tekrar çalıştırın.")
            if os.geteuid() != 0:
                sudo = shutil.which("sudo", path=ortam.get("PATH"))
                if not sudo:
                    raise ValueError("Linux sistem paketi kurulumu için sudo veya yönetici desteği gerekli.")
                denetim = [sudo, *(["-n"] if otomatik_izin else []), "-v"]
                if subprocess.run(denetim, env=ortam, timeout=90).returncode:
                    raise ValueError("Linux sistem paketi kurulumu için sudo yetkisi doğrulanamadı.")
            python_calistir(ortam, *deps, check=True)
        else:
            raise ValueError("Chromium açılamadı. Playwright sistem paketi eksikliği bildirmedi.\n" + hata)
    python_calistir(ortam, *kontrol, check=True)


def pip_hazirla(ortam):
    if python_calistir(ortam, "-I", "-m", "pip", "--version", capture_output=True).returncode == 0:
        return
    sonuc = python_calistir(ortam, "-I", "-m", "ensurepip", "--upgrade", capture_output=True)
    if sonuc.returncode == 0:
        return

    print("pip izole Python ortamına indiriliyor…", flush=True)
    with urlopen("https://pypi.org/pypi/pip/25.2/json", timeout=30) as yanit:
        paket = next((dosya for dosya in json.load(yanit)["urls"]
                      if dosya["filename"] == "pip-25.2-py3-none-any.whl"), None)
    if paket is None or not paket["url"].startswith("https://files.pythonhosted.org/"):
        raise ValueError("pip için resmi PyPI paketi bulunamadı.")
    with urlopen(paket["url"], timeout=30) as yanit:
        veri = yanit.read()
    if hashlib.sha256(veri).hexdigest() != paket["digests"]["sha256"]:
        raise ValueError("pip paketinin SHA-256 özeti eşleşmedi.")
    with tempfile.TemporaryDirectory(dir=ORTAM) as gecici:
        paket_yolu = Path(gecici) / paket["filename"]
        paket_yolu.write_bytes(veri)
        python_calistir(
            ortam, "-I", "-c",
            "import runpy, sys; sys.path.insert(0, sys.argv[1]); "
            "sys.argv = ['pip', '--isolated', 'install', '--require-virtualenv', '--no-index', sys.argv[1]]; "
            "runpy.run_module('pip', run_name='__main__', alter_sys=True)",
            str(paket_yolu), check=True,
        )


def hazirla(ortam):
    if not (ORTAM / "pyvenv.cfg").is_file() or not PYTHON.is_file():
        print("İzole Python ortamı oluşturuluyor…", flush=True)
        venv.EnvBuilder(with_pip=False).create(ORTAM)

    surum = python_calistir(
        ortam, "-I", "-c",
        "import sys; assert sys.prefix != sys.base_prefix; "
        "assert sys.version_info >= (3, 10); print(sys.version)",
        check=True, capture_output=True,
    ).stdout
    imza = hashlib.sha256(GEREKSINIMLER.read_bytes() + surum).hexdigest()
    onceki_imza = KURULUM_KAYDI.read_text(encoding="utf-8") if KURULUM_KAYDI.is_file() else None
    paketler_hazir = (
        onceki_imza == imza
        and python_calistir(ortam, "-I", "-m", "pip", "check", capture_output=True).returncode == 0
        and python_calistir(ortam, "-I", "-c", PAKET_KONTROLU, capture_output=True).returncode == 0
    )
    if not paketler_hazir:
        KURULUM_KAYDI.unlink(missing_ok=True)
        print("Python bağımlılıkları kuruluyor…", flush=True)
        pip_hazirla(ortam)
        python_calistir(ortam, "-I", "-m", "pip", "--isolated", "install", "--require-virtualenv",
                        "--force-reinstall", "-r", str(GEREKSINIMLER), check=True)
        python_calistir(ortam, "-I", "-m", "pip", "check", check=True)
        python_calistir(ortam, "-I", "-c", PAKET_KONTROLU, check=True)

    if python_calistir(ortam, "-I", "-c", TARAYICI_KONTROLU, capture_output=True).returncode:
        KURULUM_KAYDI.unlink(missing_ok=True)
        print("Playwright Chromium kuruluyor…", flush=True)
        python_calistir(ortam, "-I", "-m", "playwright", "install", "chromium", check=True)
        chromium_dogrula(ortam)

    if KURULUM_KAYDI.is_file() and onceki_imza == imza:
        return
    KURULUM_KAYDI.write_text(imza, encoding="utf-8")


def main():
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sadece-kur", "--setup-only", action="store_true", help="Kurulumu doğrula ve çık")
    arayuz_secimi = parser.add_mutually_exclusive_group()
    arayuz_secimi.add_argument("--web", action="store_true", help="Canlı ders demosunu tarayıcıda aç")
    arayuz_secimi.add_argument("--eski-panel", action="store_true", help="Arşivlenmiş eski paneli aç")
    arayuz_secimi.add_argument("--terminal", action="store_true", help="Terminal arayüzünü aç")
    parser.add_argument("--port", type=int, default=8766, help="Web demosunun yerel portu")
    parser.add_argument("--tarayici-acma", action="store_true", help="Web adresini otomatik açma")
    args, cekirdek_argumanlari = parser.parse_known_args()
    if args.sadece_kur and (args.web or args.eski_panel or args.terminal or cekirdek_argumanlari):
        parser.error("--sadece-kur ile Çekirdek seçenekleri kullanılamaz.")
    if (args.web or args.eski_panel) and cekirdek_argumanlari:
        parser.error("--web kullanırken ACP aracını sayfada seçin.")
    if sys.version_info < (3, 10):
        print("Python 3.10 veya üzeri gerekli.", file=sys.stderr)
        return 1
    try:
        ortam = kurulum_ortami()
        hazirla(ortam)
        if args.sadece_kur:
            codex_kurulumunu_dogrula(ORTAM / "acp", ortam)
            print("Kurulum hazır.")
            return 0
        ortam["GRUP_C_ACP_KURULUM"] = "1"
        if args.eski_panel:
            from src.web_demo import sun
            sun(KOK, PYTHON, ortam, args.port, tarayici=not args.tarayici_acma)
            return 0
        if args.web or (not args.terminal and not cekirdek_argumanlari):
            secenekler = ["--port", str(args.port)]
            if args.tarayici_acma:
                secenekler.append("--no-browser")
            return python_calistir(ortam, "-B", str(KOK / "soft-fintech" / "server.py"), *secenekler).returncode
        arayuz = cekirdek_argumanlari or ["--arac-sec", "--zincir"]
        return python_calistir(ortam, str(KOK / "src" / "cekirdek.py"), *arayuz).returncode
    except subprocess.TimeoutExpired as hata:
        print(f"Kurulum veya doğrulama {hata.timeout} saniyede tamamlanamadı. Ağ ve izinleri kontrol edin.", file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.SubprocessError) as hata:
        print(f"Kurulum veya başlatma hatası: {hata}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
