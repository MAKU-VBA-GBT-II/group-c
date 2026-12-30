"""ACP araçlarını proje sanal ortamı altında hazırlar."""

import hashlib
import json
import os
from pathlib import Path
import platform
from queue import Empty, Queue
import shutil
import subprocess
import sys
import tempfile
from threading import Thread
from urllib.error import URLError
from urllib.request import urlopen


NODE = "22.24.0"
NPM_PAKETLERI = {
    "@agentclientprotocol/codex-acp": ("2.13.0", "codex-acp"),
    "@agentclientprotocol/claude-agent-acp": ("0.90.0", "claude-agent-acp"),
    "@openai/codex": ("0.172.0", "codex"),
}


def node_arsivi(sistem, mimari):
    isletim = {"Windows": "win", "Darwin": "darwin", "Linux": "linux"}.get(sistem)
    mimari = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(mimari.lower())
    if not isletim or not mimari:
        raise ValueError("Yerel ACP kurulumu Windows, macOS ve Linux üzerinde x64 ve ARM64 destekler.")
    kok = f"node-v{NODE}-{isletim}-{mimari}"
    uzanti = "zip" if isletim == "win" else "tar.gz"
    return kok, f"{kok}.{uzanti}"


def node_indir(adres, hedef):
    """Zaman aşımında kısmi dosyayı baştan yaz. Diğer hataları gizleme."""
    for sure in (60, 120):
        try:
            with urlopen(adres, timeout=sure) as yanit, hedef.open("wb") as cikti:
                shutil.copyfileobj(yanit, cikti)
            return
        except (TimeoutError, URLError) as hata:
            if sure == 120 or not isinstance(getattr(hata, "reason", hata), TimeoutError):
                raise
            print(f"{hedef.name} indirmesi zaman aşımına uğradı. Bir kez daha deneniyor.", flush=True)


def node_hazirla(kurulum):
    kok, arsiv = node_arsivi(platform.system(), platform.machine())
    hedef = kurulum / kok
    windows = os.name == "nt"
    node = hedef / ("node.exe" if windows else "bin/node")
    npm = hedef / ("node_modules/npm/bin/npm-cli.js" if windows else "lib/node_modules/npm/bin/npm-cli.js")
    if node.is_file() and npm.is_file():
        return node, npm

    kurulum.mkdir(parents=True, exist_ok=True)
    print(f"Proje için Node.js {NODE} hazırlanıyor…", flush=True)
    adres = f"https://nodejs.org/dist/v{NODE}/"
    with tempfile.TemporaryDirectory(dir=kurulum) as dizin:
        gecici = Path(dizin)
        liste = gecici / "SHASUMS256.txt"
        node_indir(adres + liste.name, liste)
        ozetler = {ad: ozet for ozet, ad in
                   (satir.split() for satir in liste.read_text(encoding="ascii").splitlines())}
        dosya = gecici / arsiv
        node_indir(adres + arsiv, dosya)
        if hashlib.sha256(dosya.read_bytes()).hexdigest() != ozetler.get(arsiv):
            raise ValueError("Node.js arşivinin SHA-256 özeti eşleşmedi.")
        shutil.unpack_archive(dosya, gecici)
        try:
            (gecici / kok).rename(hedef)
        except OSError:
            if not node.is_file() or not npm.is_file():
                raise
    return node, npm


def npm_komutu(kurulum, paket, ortam):
    surum, program = NPM_PAKETLERI[paket]
    node, npm = node_hazirla(kurulum)
    yollar = [yol for yol in ortam.get("PATH", "").split(os.pathsep)
              if yol and yol != str(node.parent)]
    if yollar and yollar[0] == str(Path(sys.executable).parent):
        yollar.insert(1, str(node.parent))
    else:
        yollar.insert(0, str(node.parent))
    ortam["PATH"] = os.pathsep.join(yollar)
    hedef = kurulum / f"{program}-{surum}"
    paket_koku = hedef / "node_modules" / paket
    bildirim = paket_koku / "package.json"

    def giris():
        bilgi = json.loads(bildirim.read_text(encoding="utf-8"))
        bin_alani = bilgi["bin"]
        yol = paket_koku / (bin_alani if isinstance(bin_alani, str) else bin_alani[program])
        if bilgi["version"] != surum or not yol.is_file():
            raise ValueError(f"{paket} kurulumu doğrulanamadı.")
        return yol

    if not bildirim.is_file():
        print(f"{paket}@{surum} proje içinde kuruluyor…", flush=True)
        with tempfile.TemporaryDirectory(dir=kurulum) as dizin:
            yukleme = Path(dizin) / "paket"
            subprocess.run([str(node), str(npm), "install", "--prefix", str(yukleme),
                            "--cache", str(kurulum / "npm-cache"), "--no-audit", "--no-fund",
                            "--registry", "https://registry.npmjs.org", f"{paket}@{surum}"],
                           env=ortam, check=True, timeout=300)
            try:
                yukleme.rename(hedef)
            except OSError:
                if not bildirim.is_file():
                    raise
    return [str(node), str(giris())]


def vibe_komutu(kurulum, ortam):
    uv = Path(sys.executable).with_name("uv.exe" if os.name == "nt" else "uv")
    vibe_ortami = {**ortam, "UV_TOOL_DIR": str(kurulum / "vibe-tools"),
                   "UV_TOOL_BIN_DIR": str(kurulum / "vibe-bin"),
                   "UV_PYTHON_INSTALL_DIR": str(kurulum / "vibe-python"),
                   "UV_CACHE_DIR": str(kurulum / "uv-cache")}
    program = Path(vibe_ortami["UV_TOOL_BIN_DIR"]) / ("vibe-acp.exe" if os.name == "nt" else "vibe-acp")
    if not program.is_file():
        if not uv.is_file():
            subprocess.run([sys.executable, "-I", "-m", "pip", "--isolated", "install",
                            "--require-virtualenv", "uv==0.11.4"], env=ortam, check=True, timeout=180)
        subprocess.run([str(uv), "tool", "install", "--python", "3.14", "mistral-vibe==3.2.3"],
                       env=vibe_ortami, check=True, timeout=600)
    if not program.is_file():
        raise ValueError("Mistral Vibe ACP çalıştırılabilir dosyası bulunamadı.")
    return [str(program)]


def codex_girisi(kurulum, ortam):
    komut = npm_komutu(kurulum, "@openai/codex", ortam)
    durum = subprocess.run([*komut, "login", "status"], env=ortam, timeout=30,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if durum.returncode:
        web = ortam.get("GRUP_C_WEB") == "1" and not ortam.get("CI")
        if not web and not sys.stdin.isatty():
            raise ValueError("Codex hesabına giriş için başlatıcıyı etkileşimli terminalde çalıştırın.")
        print("Codex hesabınıza açılan tarayıcıdan giriş yapın.", flush=True)
        gizli = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL) if web else {}
        subprocess.run([*komut, "login"], env=ortam, check=True, timeout=180, **gizli)


def codex_kurulumunu_dogrula(kurulum, ortam):
    adaptor = npm_komutu(kurulum, "@agentclientprotocol/codex-acp", ortam)
    cli = npm_komutu(kurulum, "@openai/codex", ortam)
    subprocess.run([*cli, "--version"], env=ortam, check=True, timeout=30)
    istek = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": 1, "clientCapabilities": {}}}
    yanitlar = Queue()
    with subprocess.Popen(adaptor, env=ortam, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          encoding="utf-8") as surec:
        try:
            surec.stdin.write(json.dumps(istek) + "\n")
            surec.stdin.flush()
            Thread(target=lambda: yanitlar.put(surec.stdout.readline()), daemon=True).start()
            satir = yanitlar.get(timeout=30)
            yanit = json.loads(satir) if satir else {}
            if yanit.get("id") != 1 or yanit.get("result", {}).get("protocolVersion") != 1:
                raise ValueError("Codex ACP başlangıç yanıtı doğrulanamadı.")
        except Empty as hata:
            raise ValueError("Codex ACP başlangıç yanıtı zamanında gelmedi.") from hata
        finally:
            surec.stdin.close()
            try:
                surec.wait(timeout=5)
            except subprocess.TimeoutExpired:
                surec.kill()
