"""Run unmodified project code inside the command center's own workspace."""
import json
import os
from pathlib import Path
import sys
import time
import uuid
from datetime import datetime, timezone
from hashlib import sha256
import shutil

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from src import cekirdek as core, cekirdek_zincir as chain
from src.web_demo import GOREV
from src.acp_kurulum import NPM_PAKETLERI, npm_komutu, vibe_komutu, codex_girisi

profiles, target = sys.argv[1:4], sys.argv[4]
sample = ROOT / "data/saml-d-500.csv"


def record(log, event, **fields):
    if event == "zincir_basladi":
        fields.update(orneklem=sample.name, orneklem_sha256=chain.dosya_ozeti(sample), hedef=target, secimler=profiles, mod="acp")
    core.olay_yaz(log, event, **fields)


def role_prompt(name, prompt, docs):
    guidance = ""
    if name == "vibe":
        guidance = (
            f"ACP çalışma dizinin hazır: {ROOT}\n"
            "Güncel rol komutundaki göreli betik, girdi ve çıktı yolları bu dizine göredir. "
            "Mutlak yolları aynen kullan. Dizin değiştirme, ls, find veya pwd ile keşif yapma. "
            "Yalnızca aşağıdaki güncel rol komutunu bir kez, tek seferlik izin isteyerek çalıştır. "
            "Çıktı denetimini çekirdek yapacak. Ek doğrulama komutu çalıştırma.\n"
        )
    return ("Aşağıdaki rol belgelerini oku. Tarihsel komutlar örnektir; yalnızca güncel komutu çalıştır.\n"
            + "\n".join(docs) + "\nGÜNCEL GÖREV\n" + guidance + prompt)


def dispatch(prompt, log, role, turn):
    # Pause at a safe boundary, never interrupt an in-flight financial operation.
    pause = ROOT / "pause"
    if pause.exists():
        record(log, "bekletildi", ajan=role, tur=turn)
        while pause.exists():
            time.sleep(.3)
        record(log, "devam", ajan=role, tur=turn)
    primary = profiles[chain.ROLLER.index(role)]
    for name in dict.fromkeys([primary, sys.argv[5]]):
        if not name:
            break
        ctx = dict(ajan=role, tur=turn, acp_araci=name)
        record(log, "baglanti", **ctx, istem=prompt)
        try:
            cmd, env = core.ayarlari_oku(SOURCE / "config.json", name)
            env["GRUP_C_WEB"] = "1"
            env.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(SOURCE / ".venv/playwright-browsers"))
            if env.get("GRUP_C_ACP_KURULUM") == "1":
                installation = SOURCE / ".venv/acp"
                if cmd[:2] == ["npx", "-y"] and len(cmd) == 3 and cmd[2] in NPM_PAKETLERI:
                    package = cmd[2]
                    cmd = npm_komutu(installation, package, env)
                    if package == "@agentclientprotocol/codex-acp":
                        codex_girisi(installation, env)
                elif cmd == ["vibe-acp"] and not shutil.which(cmd[0], path=env.get("PATH")):
                    cmd = vibe_komutu(installation, env)
            docs = []
            for section in ("alma", "isleme", "teslim"):
                path = f"skills/{role}-{section}/SKILL.md"
                raw = (ROOT / path).read_bytes()
                docs.append(path + "\n" + raw.decode("utf-8-sig").strip())
                record(log, "beceri_okundu", ajan=role, tur=turn, beceri=path, sha256=sha256(raw).hexdigest())
            full_prompt = role_prompt(name, prompt, docs)
            program = core.acp_programini_bul(cmd[0], env.get("PATH"), os.name == "nt")
            return core.acp_calistir(program, cmd[1:], env, log, full_prompt, ctx,
                                     beklenen_betik=chain.BETIKLER[role])
        except (RuntimeError, OSError, ValueError) as exc:
            record(log, "baglanti_hatasi", **ctx, gerekce=str(exc))
            for line in reversed(Path(log.name).read_text(encoding="utf-8").splitlines()):
                action = json.loads(line)["olay"]
                if action == "baglanti":
                    break
                if action in ("izin_istegi", "tool_call", "tool_call_update", "oturum_bitti"):
                    raise
            if not sys.argv[5] or sys.argv[5] == name:
                raise


def terminal(text):
    if not text.lstrip().startswith("{"):
        print(text, flush=True)


def individual(role):
    # A single agent receives only explicitly selected, hash-verified inputs.
    folder = Path("runs") / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ-") + uuid.uuid4().hex[:8])
    folder.mkdir(parents=True)
    with (folder / "oturum.jsonl").open("x", encoding="utf-8") as log:
        print("Oturum kaydı:", folder / "oturum.jsonl", flush=True)
        record(log, "zincir_basladi", oturum=folder.name, kaynak_oturum=sys.argv[6],
               tam_hesaplama_denetimi=role == "ajan3")
        def path(filename):
            return (folder / filename).as_posix()
        try:
            out, report = path(role+"-t0.json"), path("rapor-t0.json")
            inputs = json.loads(Path("inputs.json").read_text(encoding="utf-8"))
            market = inputs.get("ajan1")
            bank = inputs.get("banka")
            data = inputs.get("ajan2", market)
            hashes = {p:chain.dosya_ozeti(Path(p)) for p in (market,bank,data) if p}
            prompt = chain.istek_metni(GOREV, role, 0, out, data, None, report, bank,
                                         sys.executable, market if role == "ajan3" else None)
            record(log, "ajan_basladi", ajan=role, tur=0, girdi=data, banka=bank,
                   beklenen_cikti=out, girdiler=hashes)
            reason, denied, commands = dispatch(prompt, log, role, 0)
            if denied or reason != "end_turn" or not commands:
                raise ValueError("İzinli rol komutu tamamlanmadı.")
            for p, digest in hashes.items():
                if chain.dosya_ozeti(Path(p)) != digest:
                    raise ValueError("Girdi değişti.")
            def output(p):
                link = chain.dosya_arac_baglantisi(p, commands)
                if not link:
                    raise ValueError("İzinli çıktı doğrulanamadı.")
                doc, digest = chain.json_oku(Path(p))
                record(log, "ara_dosya", ajan=role, tur=0, yol=p, sha256=digest, **link)
                return doc
            doc = output(out)
            if role == "ajan1":
                chain.piyasa_dogrula(doc)
                if doc["veri_turu"] != "canli":
                    raise ValueError("Canlı bülten gerekli.")
                csv = path("banka.csv")
                record(log, "sentetik_demo_banka", tur=0, yol=csv, sha256=chain.banka_uret(Path(csv),doc))
            elif doc.get("durum") == "red":
                record(log, "zincir_bitti", ajan=role, tur=0, durum="red", gerekce=doc.get("gerekce"))
                return 2
            elif role == "ajan2":
                chain.analiz_dogrula(doc,chain.json_oku(Path(market))[0])
            else:
                chain.zarf_dogrula(doc,"ajan2")
                chain.analiz_dogrula(output(report),chain.json_oku(Path(market))[0])
            record(log, "zincir_bitti", ajan=role, tur=0, durum="tekil")
            return 0
        except Exception as exc:
            record(log, "zincir_bitti", ajan=role, tur=0, durum="hata", gerekce=str(exc))
            return 1


if __name__ == "__main__":
    if target in chain.ROLLER:
        raise SystemExit(individual(target))
    raise SystemExit(chain.zinciri_calistir(ROOT, GOREV, dispatch, record, ekran=terminal,
                                            python_komutu=sys.executable, tam_denetim=True))
