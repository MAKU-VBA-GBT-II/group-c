"""Loopback-only, read-only access to the original bank project."""
import sys
import argparse
from http.client import HTTPConnection, HTTPException
import csv
import hashlib
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent
STORE = BASE / "sessions"
SAMPLE = SOURCE / "data/saml-d-500.csv"
sys.path.append(str(SOURCE))
from src.kayit_gizlilik import kayit_verisini_temizle as clean, guvenli_ortam
from src.web_demo import windows_is_grubu
from src.panel_durum import baglanti
from src.cekirdek_zincir import zarf_dogrula, tam_rapor_dogrula
from demo_data import DEMO_ID, BEGIN, demo
demo_begin = BEGIN.timestamp
from bank import project
from reports import export
from insights import analyze

ROLES = ("ajan1","ajan2","ajan3")
PROFILES = ("codex","vibe","claude")
LOCK = threading.RLock()
TOKEN = secrets.token_hex(32)
job = None


def read_events(folder):
    path = folder / "oturum.jsonl"
    if not path.is_file() or path.is_symlink():
        return []
    return [json.loads(line) for line in path.read_bytes().split(b"\n")[:-1] if line.strip()]


def sessions():
    found = {}
    for root in [SOURCE] + list(STORE.glob("*/runtime")):
        for log in (root/"runs").glob("*/oturum.jsonl"):
            if log.resolve() != log or not re.fullmatch(r"\d{8}T\d+Z-[a-f0-9]{8}", log.parent.name):
                continue
            with log.open(encoding="utf-8") as f:
                line = f.readline()
            try:
                start = json.loads(line)
            except ValueError:
                continue
            if start.get("olay") == "zincir_basladi" and start.get("mod") != "yerel_test":
                found[log.parent.name] = log.parent
    return dict(sorted(found.items(), reverse=True))


def artifact(folder, e):
    path = folder.parent.parent / e["yol"]
    if path.resolve() != path or path.parent != folder:
        raise ValueError("Oturum dışı dosya")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != e["sha256"]:
        raise ValueError("Dosya değişti: " + path.name)
    return raw


def immutable_copy(src, dst):
    if src.is_symlink() or not src.is_file():
        raise ValueError("Kaynak doğrulanamadı.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("xb") as f:
        f.write(src.read_bytes())


def prepare(root, target, parent):
    for item in ["AGENTS.md","data/saml-d-500.csv","docs/mesaj-bicimi.md","docs/kaynak-kontrolu-ajan1.md"]:
        immutable_copy(SOURCE/item, root/item)
    for pattern in ("src/*.py","skills/ajan*/SKILL.md"):
        for src in SOURCE.glob(pattern):
            immutable_copy(src, root/src.relative_to(SOURCE))
    inputs = {}
    if target in ("ajan2","ajan3"):
        folder = sessions().get(parent)
        if not folder:
            raise ValueError("Demo örneği gerçek ajan girdisi olamaz. Önce tamamlanmış bir canlı veri oturumu seçin.")
        events = read_events(folder)
        if events[-1].get("durum") not in ("onay","tekil"):
            raise ValueError("Girdi oturumu tamamlanmamış.")
        required = ["ajan1","banka"] + (["ajan2"] if target == "ajan3" else [])
        for key in required:
            event = next((e for e in reversed(events) if
                          (key=="banka" and e["olay"]=="sentetik_demo_banka") or
                          (e["olay"]=="ara_dosya" and e.get("ajan")==key)), None)
            if not event:
                raise ValueError("Eksik girdi: "+key+" · Tam zincir oturumu seçin.")
            raw = artifact(folder,event)
            dest = root / event["yol"]
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open("xb") as f:
                f.write(raw)
            inputs[key] = event["yol"]
    (root/"inputs.json").write_text(json.dumps(inputs),encoding="utf-8")


class Job:
    def __init__(self, data):
        profiles = data["profiles"]
        target = data["target"]
        fallback = data["fallback"]
        if not isinstance(profiles,list) or len(profiles)!=3 or any(p not in PROFILES for p in profiles):
            raise ValueError("Geçerli ACP profilleri gerekli.")
        if target not in ("all",*ROLES) or fallback not in ("",*PROFILES):
            raise ValueError("Geçersiz görev.")
        parent = data.get("parent","") if target in ("ajan2","ajan3") else ""
        self.id = secrets.token_hex(10)
        self.root = STORE/self.id/"runtime"
        prepare(self.root,target,parent)
        self.folder = None
        self.answered = 0
        self.stopped = False
        self.errors = []
        self.process = subprocess.Popen([sys.executable,"-B","-u",str(BASE/"worker.py"),
                                         *profiles,target,fallback,parent],cwd=self.root,
            env=dict(guvenli_ortam(os.environ),PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",PYTHONIOENCODING="utf-8",GRUP_C_WEB="1"),
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
            encoding="utf-8",errors="replace",start_new_session=os.name!="nt")
        self.group = windows_is_grubu(self.process) if os.name == "nt" else None
        threading.Thread(target=self.read,daemon=True).start()

    def read(self):
        with self.process.stdout, (self.root.parent/"terminal.jsonl").open("x",encoding="utf-8") as f:
            for line in self.process.stdout:
                if line.startswith("Oturum kaydı: ") and not self.folder:
                    log = (self.root/line.split(": ",1)[1].strip()).resolve()
                    if log.parent.parent == self.root/"runs" and log.name=="oturum.jsonl":
                        self.folder=log.parent
                text = clean(line.rstrip(),self.root)
                if text:
                    self.errors = (self.errors + [text])[-5:]
                    print(json.dumps([time.time(),text],ensure_ascii=False),file=f,flush=True)
        self.process.wait()
        self.process.stdin.close()
        if self.group:
            self.group[0].CloseHandle(self.group[1])
            self.group = None

    def running(self):
        return self.process.poll() is None

    def pending(self, events):
        requests = [e for e in events if e["olay"]=="izin_istegi"]
        replies = sum(e["olay"]=="izin_karari" for e in events)
        if self.running() and len(requests)>max(self.answered,replies):
            return dict(requests[-1],seq=len(requests))

    def stop(self):
        if self.running():
            if self.group:
                self.group[0].TerminateJobObject(self.group[1], 1)
            elif os.name=="nt":
                subprocess.run(["taskkill","/PID",str(self.process.pid),"/T","/F"],
                               capture_output=True,timeout=12)
            else:
                os.killpg(self.process.pid,signal.SIGTERM)
            self.process.wait(timeout=10)
            self.stopped=True
            (self.root.parent/"stopped").touch()


def control(action,data):
    global job
    with LOCK:
        if action not in ("start","restart","pause","resume","allow","stop"):
            raise ValueError("Bilinmeyen eylem")
        if action!="start" and (not job or job.id!=data.get("id")):
            raise ValueError("Oturum değişti. Ekranı yenileyin.")
        if action in ("start","restart"):
            if job and job.running():
                if action=="start":
                    raise ValueError("Bir demo zaten çalışıyor.")
                job.stop()
            job=Job(data)
        elif action=="stop":
            job.stop()
        elif not job.running():
            raise ValueError("Oturum kapandı.")
        elif action=="allow":
            p=job.pending(read_events(job.folder)) if job.folder else None
            if not p or p["seq"]!=data.get("seq") or type(data.get("allow"))!=bool:
                raise ValueError("İzin artık geçerli değil.")
            if data["allow"] and "secenekler" in p and "allow_once" not in p["secenekler"]:
                raise ValueError("Araç tek kullanımlık izin sunmadı.")
            job.process.stdin.write("e\n" if data["allow"] else "h\n")
            job.process.stdin.flush()
            job.answered=p["seq"]
        elif action=="pause":
            (job.root/"pause").touch()
        else:
            (job.root/"pause").unlink(missing_ok=True)


def ts(e):
    return datetime.fromisoformat(e["zaman"]).timestamp()


LOGIN_STEPS = {
    "codex": "Terminalde codex login komutunu çalıştırıp tarayıcıda oturum açın.",
    "claude": "Claude Code içinde /login komutunu çalıştırıp oturum açın.",
    "vibe": "Terminalde vibe komutunu çalıştırıp Mistral hesabınızla oturum açın.",
}


def login_step(stage, profile, failure):
    if not failure or profile not in LOGIN_STEPS or failure.get("durum")=="iptal":
        return None
    if any(e["olay"] in ("izin_zaman_asimi","acp_zaman_asimi","oturum_bitti") or
           e["olay"]=="izin_karari" and e.get("karar")!="izin" or
           e["olay"]=="adaptor_kapandi" and e.get("zaman_asimi") for e in stage):
        return None
    errors=[e for e in stage if e["olay"] in ("baglanti_hatasi","zincir_bitti")]
    diagnostics=[e.get("metin","") for e in stage if e["olay"]=="adaptor_stderr"
                 and e.get("asama")=="calisma"]
    if baglanti(errors,diagnostics,False,1)=="Kimlik doğrulama gerekli":
        return LOGIN_STEPS[profile]


def measures(events, running):
    result=[]
    for role in ROLES:
        own=[e for e in events if e.get("ajan")==role]
        offset=max((i for i,e in enumerate(own) if e["olay"]=="ajan_basladi"),default=0)
        stage=own[offset:]
        def last(kind):
            return next((e for e in reversed(stage) if e["olay"]==kind),None)
        start=last("ajan_basladi")
        # Yedek profil başladığında önceki denemenin hatasını ve oturumunu taşıma.
        stage=stage[max((i for i,e in enumerate(stage) if e["olay"]=="baglanti"),default=0):]
        call=last("baglanti")
        profile=(call or last("initialize") or {}).get("acp_araci")
        prompt=last("session/prompt")
        reply=last("oturum_bitti")
        output=last("ara_dosya")
        error=last("baglanti_hatasi")
        failed=last("zincir_bitti")
        failed=failed if failed and failed.get("durum") not in ("onay","tekil") else error
        active=bool(running and start and not output and not failed and stage[-1]["olay"]!="bekletildi")
        connected=bool(active and last("initialize") and not last("adaptor_kapandi"))
        status=("Hata" if failed else "Geri gönderildi" if last("red_zarfi") else
                "Tamamlandı" if output else "Bekletildi" if running and last("bekletildi") and not last("devam")
                else "İzin bekliyor" if active and stage[-1]["olay"]=="izin_istegi"
                else "Çalışıyor" if active and connected else "Bağlanıyor" if active else
                "Kesildi" if start else "Bekliyor")
        stop=output or failed or (None if active else stage[-1] if stage else None)
        result.append(dict(role=role,status=status,connected=connected,active=active,
            profile=profile,task=(call or {}).get("istem",""),
            login=login_step(stage,profile,error or failed),
            error=(failed or {}).get("gerekce") or ("Zaman aşımı" if last("acp_zaman_asimi") else None),
            start=ts(start) if start else None,finish=ts(stop) if stop else None,
            reply=ts(reply) if reply else None,
            latency=round(ts(reply)-ts(prompt),2) if reply and prompt and ts(reply)>=ts(prompt) else None,
            input=(start or {}).get("girdi"),output=(output or {}).get("yol"),
            calls=sum(e["olay"]=="tool_call" for e in own),
            session=(last("session/new") or {}).get("acp_oturum")))
    return result


def verify_approval(folder, events, evidence):
    final = events[-1]
    turn = final["tur"]
    analysis, entries = evidence["ajan2"]
    envelope, decision = evidence["ajan3"]
    report, result = evidence["rapor"]
    bank, _ = evidence["banka"]
    audit = next((e for e in reversed(events) if e["olay"]=="ajan_basladi"
                  and e["ajan"]=="ajan3"), {})
    if (final["ajan"] != "ajan3" or audit["tur"] != turn
            or analysis["ajan"] != "ajan2" or analysis["yol"] != audit["girdi"]
            or analysis["sha256"] != audit["girdi_sha256"]
            or bank["yol"] != audit["banka"] or bank["sha256"] != audit["banka_sha256"]
            or envelope["yol"] != audit["beklenen_cikti"] or report["yol"] != final["rapor"]
            or any(e["ajan"]!="ajan3" or e["tur"]!=turn for e in (envelope, report))
            or zarf_dogrula(decision, "ajan2") != "onay"):
        raise ValueError("Ajan 3 onayı ve son tur kanıtları uyuşmuyor.")
    tam_rapor_dogrula(result, folder / Path(bank["yol"]).name)
    by_id = {r["islem_id"]: r for r in entries["islemler"]}
    if not len(by_id) == len(entries["islemler"]) == len(result["islemler"]):
        raise ValueError("Analiz ve rapor kapsamı uyuşmuyor.")
    amount = "doviz_tutari" if "--usd-esigi" in events[0].get("esikler", {}) else "tutar_try"
    for row in result["islemler"]:
        original = by_id[row["islem_id"]]
        if any(original[k] != row[k] for k in ("analiz_sonucu", "gerekce", amount,
                   "doviz_cinsi", "referans_kur", "islem_zamani", "eslesen_olaylar")):
            raise ValueError("Ajan 2 analizi ve nihai rapor uyuşmuyor.")


def snapshot(selected="",full=False):
    folders=sessions()
    running=bool(job and job.running())
    current=job.folder.name if job and job.folder else ""
    identity=selected or (current if job else DEMO_ID)
    if selected == "__blank__":
        identity = DEMO_ID
    if identity and identity not in folders and identity not in (DEMO_ID,current):
        raise ValueError("Oturum bulunamadı.")
    folder=folders.get(identity)
    own=bool(identity and current==identity)
    ext={}
    external_id=ext.get("session") if ext.get("running") else None
    active=bool((running and own) or (external_id and external_id==identity))
    events=read_events(folder) if folder else []
    data,errors,rows,terminal={ },[],[],[]
    history=[]
    for name,f in folders.items():
        hist=events if name==identity else read_events(f)
        if not hist:
            continue
        final=hist[-1]
        status="Çalışıyor" if (name==current and running) or name==external_id else final.get("durum") if final["olay"]=="zincir_bitti" else "Sonuç yok"
        if f.is_relative_to(STORE) and (f.parents[2]/"stopped").exists():
            status="Durduruldu"
        if name != identity and status=="onay":
            status="Doğrulama bekliyor"
        history.append(dict(id=name,start=ts(hist[0]),status=status,target=hist[0].get("hedef","all")))
    if folder:
        evidence={}
        term=folder.parents[2]/"terminal.jsonl"
        if folder.is_relative_to(STORE) and term.is_file() and not term.is_symlink():
            terminal=[json.loads(l) for l in term.read_text(encoding="utf-8").split("\n")[:-1] if l]
        for e in events:
            if e["olay"]=="ajan_basladi":
                if e["ajan"]=="ajan1":
                    data.clear()
                    evidence.clear()
                if e["ajan"] in ("ajan1","ajan2"):
                    data.pop("ajan2",None)
                    evidence.pop("ajan2",None)
                    rows=[]
                evidence.pop("ajan3",None)
                evidence.pop("rapor",None)
                data.pop("ajan3",None)
                data.pop("rapor",None)
            if e["olay"] not in ("ara_dosya","sentetik_demo_banka"):
                continue
            try:
                raw=artifact(folder,e)
                if e["olay"]=="sentetik_demo_banka":
                    data["bank"]=len(list(csv.DictReader(raw.decode("utf-8-sig").splitlines())))
                    evidence["banka"]=(e,None)
                    continue
                obj=json.loads(raw)
                key=Path(e["yol"]).stem.split("-")[0]
                if not isinstance(obj,dict) or key not in (*ROLES,"rapor"):
                    raise ValueError("Geçersiz ajan çıktısı.")
                if key in ("ajan2","ajan3","rapor"):
                    if key in evidence:
                        raise ValueError("Yinelenen ajan çıktısı.")
                    evidence[key]=(e,obj)
                if key=="ajan1":
                    data["rates"]=obj.get("kurlar",[])
                    data["marketType"]=obj.get("veri_turu")
                if obj.get("islemler"):
                    rows=obj["islemler"]
                data[key]={k:v for k,v in obj.items() if k not in ("islemler","kurlar")}
            except (ValueError, OSError, KeyError, TypeError) as exc:
                data["invalid"]=True
                errors.append(str(exc))
        if events and events[-1]["olay"]=="zincir_bitti" and events[-1].get("durum")=="onay":
            try:
                verify_approval(folder, events, evidence)
                data["verified"]=not data.get("invalid")
            except (ValueError, OSError, KeyError, TypeError, AttributeError, ArithmeticError) as exc:
                data["invalid"]=True
                errors.append("Onay kanıtı eksik veya tutarsız: "+str(exc))
            if data.get("invalid"):
                rows=[]
                data.pop("ajan3",None)
                data.pop("rapor",None)
                # Yalnızca panel görünümünü değiştir, diskteki olay kaydı korunur.
                events=[*events[:-1],dict(events[-1],durum="hata",gerekce="Kanıt doğrulanamadı")]
                for entry in history:
                    if entry["id"]==identity:
                        entry["status"]="Kanıt doğrulanamadı"
    if job and not current and not running:
        errors.extend(job.errors)
    if job and job.stopped and own:
        errors.append("Demo oturumu kullanıcı tarafından durduruldu.")
    elif job and own and not running and job.process.returncode and not any(e["olay"]=="zincir_bitti" for e in events):
        errors.extend(job.errors)
    for e in events:
        if e["olay"] in ("baglanti_hatasi","acp_zaman_asimi","red_zarfi") or (
                e["olay"]=="zincir_bitti" and e.get("durum") not in ("onay","tekil")):
            errors.append(e.get("gerekce") or e.get("durum") or e["olay"])
    source=SAMPLE.read_bytes() if SAMPLE.is_file() else b""
    is_demo = identity == DEMO_ID and not folder
    if DEMO_ID not in folders:
        history.insert(0, dict(id=DEMO_ID, start=demo_begin(), status="onay", target="all", demo=True))
    if is_demo:
        rows, rates, events, demo_agents, terminal, _, demo_digest = demo(source)
        data = {"bank": len(rows), "rates": rates, "marketType": "demo",
                "ajan1": {"piyasa_olaylari": []}, "ajan2": {},
                "ajan3": {"durum": "onay", "gerekce": "Sunum örneği; gerçek ACP denetim kanıtı değildir."},
                "rapor": {"hesaplama_sinirlari": []}}
    if rows:
        config = events[0].get("esikler", {}) if events else {}
        project(rows, source, config, data.get("ajan1", {}).get("piyasa_olaylari"))
    visible=[e for e in events if e["olay"]!="adaptor_stderr" and
             (e["olay"]!="tool_call_update" or e.get("durum"))]
    counts={}
    for row in rows:
        label=row["analiz_sonucu"]
        counts[label]=counts.get(label,0)+1
    digest=hashlib.sha256(source).hexdigest()
    result=dict(id=job.id if job else "",session=identity,history=history,events=visible,
        external=bool(external_id),observing=bool(external_id and identity==external_id),
        externalPending=bool(ext.get("permission") and external_id==identity),
        externalLines=ext.get("lines",[]) if identity and identity==ext.get("session") else [],
        selectedLive=active,running=running,paused=bool(running and (job.root/"pause").exists()),
        pending=job.pending(read_events(job.folder)) if running and job.folder else None,
        profiles=PROFILES,agents=demo_agents if is_demo else measures(events,active),now=time.time(),errors=errors,demo=is_demo,
        data=data,counts=counts,terminal=terminal,transactions=rows if full else [],
        sample=dict(count=max(0,len(source.splitlines())-1),sha=demo_digest if is_demo else digest,
                    match=bool(is_demo or events and events[0].get("orneklem_sha256")==digest)))


    state = analyze(result,rows,source,events,folder,STORE)
    if is_demo:
        # The presentation quotes a total of nine transfers and 201.9 seconds.
        state["summary"]["transfers"] = [
            dict(role=a["role"], kind=kind, time=a["start"], turn=0)
            for a in demo_agents for kind in ("girdi", "session/prompt", "ara_dosya")]
        state["summary"]["valid"] = True  # date/URL format only; no live fetch
        state["summary"]["demo"] = True
        state["summary"]["status"] = "onay"
        state["summary"]["complete"] = True
    return state


class Handler(BaseHTTPRequestHandler):
    def send_data(self, raw, mime="application/json", status=200, name=None):
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy","no-referrer")
        if name:
            self.send_header("Content-Disposition", 'attachment; filename="'+name+'"')
        self.send_header("Content-Length",str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def valid(self):
        return self.headers.get("Host") in {self.server.host, f"localhost:{self.server.server_port}"}

    def api(self):
        return self.valid() and secrets.compare_digest(self.headers.get("X-Center",""),TOKEN)

    def reply(self, obj, code=200):
        self.send_data(json.dumps(obj,ensure_ascii=False).encode(),status=code)

    def do_GET(self):
        if not self.valid():
            return self.send_error(403)
        path=urlsplit(self.path)
        static={"/":("studio.html","text/html"),
                "/vba.svg":("vba.svg","image/svg+xml"),"/studio":("studio.html","text/html"),"/studio.js":("studio.js","text/javascript"),
                "/studio.css":("studio.css","text/css"),"/visuals.js":("visuals.js","text/javascript")}
        if path.path in static:
            file,mime=static[path.path]
            return self.send_data((BASE/file).read_bytes().replace(b"__TOKEN__",TOKEN.encode()),mime+"; charset=utf-8")
        if not self.api():
            return self.send_error(403)
        try:
            sid=parse_qs(path.query).get("id",[""])[0]
            if path.path not in ("/state","/pdf","/xlsx","/rows"):
                return self.send_error(404)
            with LOCK:
                s=snapshot(sid,path.path!="/state")
            if path.path=="/state":
                return self.reply(s)
            if path.path=="/rows":
                return self.reply(s["transactions"])
            if not s["events"]:
                raise ValueError("Rapor için oturum gerekli.")
            kind=path.path[1:]
            content=export(s,kind)
            mime="application/pdf" if kind=="pdf" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            self.send_data(content,mime,name="VBA-Bankacilik-"+s["session"]+"."+kind)
        except Exception as exc:
            self.reply({"error":clean(str(exc),BASE)},400)

    def do_POST(self):
        if not self.api():
            return self.send_error(403)
        try:
            size=int(self.headers.get("Content-Length",0))
            if not 0<size<=2048:
                raise ValueError("İstek boyutu geçersiz.")
            data=json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Geçersiz istek.")
            control(self.path[1:],data)
            self.reply({"ok":True})
        except Exception as exc:
            self.reply({"error":clean(str(exc),BASE)},400)

    def log_message(self,*args):
        pass


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8795)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as http:
        http.host="127.0.0.1:"+str(http.server_port)
        print("http://"+http.host+"/",flush=True)
        if not args.no_browser:
            webbrowser.open("http://"+http.host+"/")
        try:
            http.serve_forever()
        finally:
            if job:
                job.stop()

