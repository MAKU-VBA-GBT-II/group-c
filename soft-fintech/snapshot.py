import json, csv, sys
from datetime import datetime
from pathlib import Path

base = Path(__file__).resolve().parent
root = Path(sys.argv[1]) if len(sys.argv)>1 else base.parent / ".work-95"
runs = root / "runs"
data = {}
for name, sid in [('Codex','20261228T123205815993Z-5db9e358'),('Mistral Vibe','20261229T093911789279Z-3c97d257')]:
    folder = runs / sid
    def read(file):
        return (folder/file).read_text(encoding='utf-8-sig')
    events = list(map(json.loads,read('oturum.jsonl').splitlines()))
    assert events[-1]['durum']=='onay'
    def time(e):
        return datetime.fromisoformat(e['zaman'])
    data[name] = dict(seconds=round((time(events[-1])-time(events[0])).total_seconds(),2),
        permissions=sum(e.get('karar')=='izin' for e in events if e['olay']=='izin_karari'),sid=sid)
    evidence = (read('rapor-t0.json').replace(sid,'RUN'),read('sentetik-demo-banka-t0.csv'),read('ajan1-t0.json'),events[0]['esikler'])
    if name=='Codex':
        baseline=evidence
    assert baseline==evidence
clients={r['islem_id']:r['musteri_id'] for r in csv.DictReader(evidence[1].splitlines())}
rows=[]
for r in json.loads(evidence[0])['islemler']:
    c=r['hesaplama_denetimi']
    rows.append([r['islem_id'],clients[r['islem_id']],r['doviz_cinsi'],r['doviz_tutari']['deger'],c['onceki_islem_sayisi'],float(c['gecmis_medyan'] or 0),r['denetim_etiketi']=='aciklanamayan_islem'])
rates={code:sorted([[k['tarih'],k['alis_kuru_try']['deger']] for k in json.loads(evidence[2])['kurlar'] if k['doviz_cinsi']==code]) for code in ['USD','EUR']}
assert len(rows)==500 and sum(r[-1] for r in rows)==15
(base/'snapshot.json').write_text(json.dumps(dict(data=data,rows=rows,rates=rates),separators=(',',':')),encoding='utf8')
