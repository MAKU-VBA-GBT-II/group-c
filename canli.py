"""Bağımsız canlı ACP gözlemcisi. Depo kökünde python canli.py."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from src import cekirdek as core
from src import cekirdek_zincir as chain
from src.web_demo import Demo, GOREV
from src.kayit_gizlilik import kayit_verisini_temizle

ROOT = Path(__file__).resolve().parent
PROFILES = ("codex", "vibe", "claude")
SAMPLE = ROOT / "data/saml-d-500.csv"


def adapter(name):
    cmd, env = core.ayarlari_oku(ROOT / "config.json", name)
    cache = ROOT / ".venv/acp"
    if name == "vibe" and not shutil.which(cmd[0], path=env.get("PATH")):
        from src.acp_kurulum import vibe_komutu
        if not (cache / "vibe-bin").exists() and not core.venv_python().exists():
            raise FileNotFoundError("Mistral Vibe bulunamadı. vibe-acp kurulumu ve Mistral oturumu gerekli.")
        cmd = vibe_komutu(cache, env)
    elif cmd[:2] == ["npx", "-y"] and core.venv_python().is_file():
        from src.acp_kurulum import npm_komutu
        cmd = npm_komutu(cache, cmd[2], env)
    program = core.acp_programini_bul(cmd[0], env.get("PATH"), os.name == "nt")
    return program, cmd[1:], env


def run(profiles, fallback):
    def dispatch(prompt, log, role, turn):
        primary = profiles[chain.ROLLER.index(role)]
        for name in dict.fromkeys([primary, fallback] if fallback else [primary]):
            context = dict(ajan=role, tur=turn, acp_araci=name)
            core.olay_yaz(log, "baglanti", **context, istem=prompt)
            try:
                program, args, env = adapter(name)
                return core.acp_calistir(program, args, env, log, prompt, context,
                                         beklenen_betik=chain.BETIKLER[role])
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as exc:
                core.olay_yaz(log, "baglanti_hatasi", **context, gerekce=str(exc))
                history = Path(log.name).read_text(encoding="utf-8").splitlines()
                # Never repeat a tool request or bypass a permission decision.
                for line in reversed(history):
                    event = json.loads(line)["olay"]
                    if event == "baglanti":
                        break
                    if event in ("izin_istegi", "tool_call", "tool_call_update", "oturum_bitti"):
                        raise RuntimeError(str(exc)) from exc
                if not fallback or name == fallback:
                    raise RuntimeError(str(exc)) from exc

    def record(log, event, **fields):
        if event == "zincir_basladi":
            fields.update(orneklem=SAMPLE.name, orneklem_sha256=chain.dosya_ozeti(SAMPLE))
        core.olay_yaz(log, event, **fields)

    def terminal(message):
        # The panel already exposes the verified report. Keep it out of the
        # rolling terminal so thousands of JSON lines do not erase ACP replies.
        if not message.lstrip().startswith("{"):
            print(message, flush=True)

    python = core.venv_python()
    exe = "./" + python.relative_to(ROOT).as_posix() if python.is_file() else sys.executable
    return chain.zinciri_calistir(ROOT, GOREV, dispatch, record,
                                  ekran=terminal, python_komutu=exe, tam_denetim=True)


def verified(folder, event):
    path = ROOT / event["yol"]
    if path.parent != folder or path.resolve().parent != folder or path.is_symlink():
        raise ValueError("Oturum dışı dosya")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != event["sha256"]:
        raise ValueError("Dosya özeti çekirdek kaydıyla eşleşmiyor.")
    if path.suffix == ".csv":
        rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
        return {"adet": len(rows), "ilk_kayitlar": rows[:3]}
    data = json.loads(raw)
    if isinstance(data.get("islemler"), list):
        rows = data["islemler"]
        field = "denetim_etiketi" if path.name.startswith("rapor-") else "analiz_sonucu"
        return {"adet": len(rows), "dagilim": dict(Counter(r.get(field, "eksik") for r in rows)),
                "ilk_kayitlar": rows[:2], "hesaplama_sinirlari": data.get("hesaplama_sinirlari")}
    return data


class Live(Demo):
    def start(self, profiles, fallback):
        if not isinstance(profiles, list) or len(profiles) != 3 or any(
            p not in PROFILES for p in profiles) or fallback not in (*PROFILES, ""):
            raise ValueError("Üç rol için geçerli profil seçin.")
        with self.kilit:
            if self.surec and self.cikis is None:
                raise ValueError("Bir koşu zaten açık.")
            worker = subprocess.Popen(
                [str(self.python), "-u", str(Path(__file__).resolve()), "--worker", *profiles,
                 "--yedek", fallback], cwd=ROOT, env=self.ortam, start_new_session=os.name != "nt",
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                encoding="utf-8", errors="replace")
            self.surec, self.oturum, self.cikis = worker, None, None
            self.yanitlanan, self.mesajlar, self.cache = 0, [], {}
            self.started = time.time()
            Thread(target=self.oku, args=(worker,), daemon=True).start()

    def snapshot(self):
        with self.kilit:
            events = self.olaylar()
            files = {}
            for e in events:
                if e["olay"] not in ("ara_dosya", "sentetik_demo_banka"):
                    continue
                path = ROOT / e["yol"]
                try:
                    stamp = (path.stat().st_mtime_ns, e["sha256"])
                    if self.cache.get(path, (None,))[0] != stamp:
                        self.cache[path] = (stamp, kayit_verisini_temizle(verified(self.oturum, e), ROOT))
                    files[path.name] = self.cache[path][1]
                except (ValueError, OSError, KeyError) as exc:
                    files[path.name] = {"hata": str(exc)}
            return dict(events=[e for e in events if e["olay"] != "adaptor_stderr"],
                        files=files, lines=self.mesajlar[:], permission=self.bekleyen_izin(events),
                        running=self.surec is not None and self.cikis is None, code=self.cikis,
                        session=self.oturum.name if self.oturum else None,
                        now=time.time(), start=getattr(self, "started", None))


def serve(port, open_browser):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    live = Live(ROOT, sys.executable, env)
    token = secrets.token_hex(32)
    html = (ROOT / "canli.html").read_text(encoding="utf-8").replace("__TOKEN__", token).encode()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, data, status=200):
            page = isinstance(data, bytes)
            body = data if page else json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", ("text/html" if page else "application/json") + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.send_error(403)
            if self.path == "/":
                return self.reply(html)
            if self.headers.get("X-Demo") != token:
                return self.send_error(403)
            if self.path == "/state":
                return self.reply(live.snapshot())
            if self.path.startswith("/file/"):
                name = self.path[6:]
                with live.kilit:
                    if live.oturum:
                        path = live.oturum / name
                        if path.name == name and path in live.cache and path.suffix == ".json":
                            if not path.is_symlink() and path.resolve().parent == live.oturum:
                                raw = path.read_bytes()
                                if hashlib.sha256(raw).hexdigest() == live.cache[path][0][1]:
                                    return self.reply(kayit_verisini_temizle(json.loads(raw), ROOT))
            self.send_error(404)

        def do_POST(self):
            if self.headers.get("Host") != host or self.headers.get("X-Demo") != token:
                return self.send_error(403)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 1024:
                    raise ValueError("İstek boyutu geçersiz.")
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError("İstek geçersiz.")
                if self.path == "/start":
                    live.start(data["profiles"], data["fallback"])
                elif self.path == "/allow" and isinstance(data.get("allow"), bool):
                    if not live.oturum or data["session"] != live.oturum.name:
                        raise ValueError("Oturum değişti.")
                    live.izin_ver(data["seq"], data["allow"])
                elif self.path == "/stop":
                    live.durdur()
                else:
                    return self.send_error(404)
            except (KeyError, ValueError, OSError, subprocess.SubprocessError) as exc:
                return self.reply({"error": kayit_verisini_temizle(str(exc), ROOT)}, 400)
            self.reply({"ok": True})

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        host = "127.0.0.1:" + str(server.server_port)
        print("http://" + host + "/", flush=True)
        if open_browser:
            webbrowser.open("http://" + host + "/")
        try:
            server.serve_forever()
        finally:
            live.durdur()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", choices=PROFILES, nargs=3)
    parser.add_argument("--yedek", choices=(*PROFILES, ""), default="")
    parser.add_argument("--port", type=int, default=8791)
    parser.add_argument("--tarayici-acma", action="store_true")
    args = parser.parse_args()
    if args.worker:
        raise SystemExit(run(args.worker, args.yedek))
    serve(args.port, not args.tarayici_acma)
