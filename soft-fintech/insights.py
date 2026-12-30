"""Read-only projections for the live page, reports and exports."""
import csv
import hashlib
import json
import statistics
from collections import Counter,defaultdict
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

TZ=ZoneInfo("Europe/Istanbul")
ROLES=("ajan1","ajan2","ajan3")


def timestamp(e):
    return datetime.fromisoformat(e["zaman"]).timestamp()


def valid(rate):
    try:
        d=datetime.fromisoformat(rate["alis_kuru_try"]["uretim_zamani"]).astimezone(TZ)
        return (rate["tarih"]==d.date().isoformat() and
                rate["alis_kuru_try"]["kaynak"]==f"https://www.tcmb.gov.tr/kurlar/{d:%Y%m}/{d:%d%m%Y}.xml")
    except (TypeError,KeyError,ValueError):
        return False


def distribution(values):
    if not values:
        return None
    low,high=min(values),max(values)
    size=(high-low)/12
    bins=[0]*12
    for v in values:
        bins[min(11,int((v-low)/size)) if size else 0]+=1
    return dict(n=len(values),low=low,high=high,mean=round(statistics.mean(values),2),
                median=statistics.median(values),bins=bins)


@lru_cache(12)
def currencies(raw):
    values=defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        values[r["doviz_cinsi"]].append(float(r["doviz_tutari"]))
    return {k:distribution(v) for k,v in sorted(values.items())}


@lru_cache(2)
def archive(path,mtime):
    values=defaultdict(dict)
    for r in json.loads(path.read_text(encoding="utf-8-sig"))["kurlar"]:
        if valid(r):
            values[r["doviz_cinsi"]][r["tarih"]]=r["alis_kuru_try"]["deger"]
    return {k:sorted(v.items()) for k,v in values.items() if len(v)>1}


def analyze(s,rows,source,events,folder,root):
    data=s["data"]
    start=timestamp(events[0]) if events else None
    last=events[-1] if events else {}
    closed=last.get("olay")=="zincir_bitti"
    status=next((h["status"] for h in s["history"] if h["id"]==s["session"]),None)
    stop=timestamp(last) if closed else None
    if folder and status=="Durduruldu":
        stop=(folder.parents[2]/"stopped").stat().st_mtime
    finished=not s["selectedLive"] and bool(start)
    if finished and stop is None:
        stop=timestamp(last)
    if folder and folder.is_relative_to(root):
        local=folder.parents[1]/"data/saml-d-500.csv"
        if local.is_file() and not local.is_symlink():
            source=local.read_bytes()
    if events and events[0].get("orneklem_sha256") and not s.get("demo") and hashlib.sha256(source).hexdigest()!=events[0].get("orneklem_sha256"):
        source=b""
    archive_path=root.parent.parent/"data/ajan1-tcmb-arsiv.json"
    try:
        history=archive(archive_path,archive_path.stat().st_mtime_ns)
    except (OSError,KeyError,ValueError):
        history={}
    stats=currencies(source) if source else {}
    checks=[r["hesaplama_denetimi"] for r in rows if isinstance(r.get("hesaplama_denetimi"),dict)]
    tasks=[]
    traces=[]
    for e in events:
        name=e["olay"]
        role=e.get("ajan")
        if name=="ajan_basladi":
            tasks.append(dict(role=role,turn=e["tur"],start=timestamp(e),result="bekliyor",end=None))
        if name=="ara_dosya" and tasks and "/rapor-" not in e["yol"]:
            tasks[-1].update(result="başarılı",end=timestamp(e))
        if name=="red_zarfi" and tasks:
            tasks[-1].update(result="geri gönderme",end=timestamp(e))
        if name=="zincir_bitti" and tasks and e["durum"] not in ("onay","tekil"):
            tasks[-1].update(result=e["durum"],end=timestamp(e))
        if name in ("session/prompt","ara_dosya","red_zarfi") or name=="ajan_basladi" and e.get("girdi"):
            traces.append(dict(role=role,kind=name,time=timestamp(e),turn=e.get("tur")))
    if tasks and finished and not tasks[-1]["end"]:
        tasks[-1].update(result="kesildi",end=stop)
    selected=events[0].get("secimler",[]) if events else []
    for i,a in enumerate(s["agents"]):
        own=[e for e in events if e.get("ajan")==a["role"]]
        def recent(kind):
            return next((e for e in reversed(own) if e["olay"]==kind),{})
        conn=recent("initialize")
        attempt=recent("baglanti")
        if conn and attempt and timestamp(conn)<timestamp(attempt):
            conn={}
        def profile(value):
            v = str(value or "")
            return next((p for p in ("codex", "vibe", "claude") if p in v.lower()), None)
        a["chosen"]=profile(selected[i]) if len(selected)==3 else profile(next((e.get("acp_araci") for e in own if e["olay"] in ("baglanti","initialize")),None))
        a["used"]=profile(conn.get("acp_araci"))
        a["adapter"]=conn.get("adaptor")
        a["calls"]=a["calls"] or None
        a["connected"]=bool(a["connected"] and conn)
        a["error"]=next((e.get("gerekce") or "Zaman aşımı" for e in reversed(own) if
                        e["olay"] in ("baglanti_hatasi","acp_zaman_asimi") or
                        e["olay"]=="zincir_bitti" and e.get("durum")=="hata"),None)
        a["turn"]=recent("ajan_basladi").get("tur")
        if not a["start"] and finished:
            a["status"]="Çalıştırılmadı"
        if a["status"]=="Kesildi" and stop:
            a["finish"]=stop
        if a["active"] and recent("adaptor_kapandi") and not a["connected"]:
            a["status"]="Çıktı denetleniyor"
    rate_event=next((e for e in reversed(events) if e["olay"]=="ara_dosya" and e.get("ajan")=="ajan1"),None)
    s["summary"]=dict(start=start,stop=stop,status=status,finished=finished,closed=closed,
        complete=closed and status=="onay" and "rapor" in data and not data.get("invalid"),
        tasks=tasks,transfers=traces,archive=history,sample=stats,
        amounts=distribution([r["tutar_try"]["deger"] for r in rows if r["tutar_try"]["deger"] is not None]),
        missingAmounts=sum(r["tutar_try"]["deger"] is None for r in rows),
        currencies=dict(Counter(r["doviz_cinsi"] for r in rows)),
        ratesAt=timestamp(rate_event) if rate_event and data.get("rates") else None,
        valid=bool(data.get("rates")) and all(valid(k) for k in data["rates"]),
        audit=dict(count=len(checks),thresholds=sum("islem_esigi_try" in c or "islem_esigi" in c for c in checks),
                   histories=sum("onceki_islem_sayisi" in c for c in checks),
                   tags=dict(Counter(r["denetim_etiketi"] for r in rows if r.get("denetim_etiketi")))),
        eventTimes=[timestamp(e) for e in events if e["olay"] not in ("adaptor_stderr","tool_call_update") or e.get("durum")])
    return s
