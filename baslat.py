"""Grup C terminal arayüzü için izole Python ve Chromium kurulumu."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import venv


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
    ortam = os.environ.copy()
    for anahtar in ("PYTHONHOME", "PYTHONPATH", "PYTHONUSERBASE", "PIP_TARGET", "PIP_PREFIX", "PIP_USER"):
        ortam.pop(anahtar, None)
    ortam["PYTHONUTF8"] = "1"
    ortam["PLAYWRIGHT_BROWSERS_PATH"] = str(ORTAM / "playwright-browsers")
    return ortam


def python_calistir(ortam, *argumanlar, **secenekler):
    return subprocess.run([str(PYTHON), *argumanlar], cwd=KOK, env=ortam, **secenekler)


def hazirla(ortam):
    if not (ORTAM / "pyvenv.cfg").is_file() or not PYTHON.is_file():
        print("İzole Python ortamı oluşturuluyor…", flush=True)
        venv.EnvBuilder(with_pip=True).create(ORTAM)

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
        if python_calistir(ortam, "-I", "-m", "pip", "--version", capture_output=True).returncode:
            python_calistir(ortam, "-I", "-m", "ensurepip", "--upgrade", check=True)
        python_calistir(ortam, "-I", "-m", "pip", "--isolated", "install", "--require-virtualenv",
                        "--force-reinstall", "-r", str(GEREKSINIMLER), check=True)
        python_calistir(ortam, "-I", "-m", "pip", "check", check=True)
        python_calistir(ortam, "-I", "-c", PAKET_KONTROLU, check=True)

    if python_calistir(ortam, "-I", "-c", TARAYICI_KONTROLU, capture_output=True).returncode:
        KURULUM_KAYDI.unlink(missing_ok=True)
        print("Playwright Chromium kuruluyor…", flush=True)
        python_calistir(ortam, "-I", "-m", "playwright", "install", "chromium", check=True)
        python_calistir(ortam, "-I", "-c", TARAYICI_KONTROLU, check=True)

    if KURULUM_KAYDI.is_file() and onceki_imza == imza:
        return
    KURULUM_KAYDI.write_text(imza, encoding="utf-8")


def main():
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sadece-kur", action="store_true", help="Kurulumu doğrula ve çık")
    args, cekirdek_argumanlari = parser.parse_known_args()
    if args.sadece_kur and cekirdek_argumanlari:
        parser.error("--sadece-kur ile Çekirdek seçenekleri kullanılamaz.")
    if sys.version_info < (3, 10):
        print("Python 3.10 veya üzeri gerekli.", file=sys.stderr)
        return 1
    try:
        ortam = kurulum_ortami()
        hazirla(ortam)
        if args.sadece_kur:
            print("Kurulum hazır.")
            return 0
        arayuz = cekirdek_argumanlari or ["--arac-sec", "--zincir"]
        return python_calistir(ortam, str(KOK / "src" / "cekirdek.py"), *arayuz).returncode
    except (OSError, ValueError, subprocess.CalledProcessError) as hata:
        print(f"Kurulum veya başlatma hatası: {hata}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
