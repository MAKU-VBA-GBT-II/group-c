import sys,pathlib,json,copy,tempfile
from decimal import Decimal
root=pathlib.Path.cwd()
sys.path.insert(0,str(root/'src'))
import ajan2_analiz as a,ajan3_denetim as b
bank=root/'data/banka-islemleri.csv'
rows={r['islem_id']:(t,v,r) for t,v,r in b.load_transactions(bank)}
m=json.loads((root/'data/ornek-ajan1.json').read_text('utf8'))
r=m['kurlar'][1]
p=copy.deepcopy(r)
p['tarih']='2026-10-15'
p['alis_kuru_try']['uretim_zamani']='2026-10-15T15:30:00+03:00'
m['kurlar'].append(p)
with tempfile.TemporaryDirectory() as tmp:
 f=pathlib.Path(tmp)/'m.json'
 for base in ['40.02','37.15']:
  p['alis_kuru_try']['deger']=float(base)
  for sign in [1,-1]:
   for delta in [-1,0,1]:
    x=Decimal(base)+sign*(Decimal(base)*Decimal('0.02')+delta*Decimal('0.0001'))
    r['alis_kuru_try']['deger']=float(x)
    f.write_text(json.dumps(m),encoding='utf8')
    out=a.analyse(bank,a.load_market(f,7),500000,0.1,0.02)
    z=next(i for i in out['islemler'] if i['islem_id']=='1237')
    out['islemler']=[z]
    chk=b.audit(out,rows,bank,7,market=m,limits=tuple(map(Decimal,['500000','0.1','0.02'])))['islemler'][0]['hesaplama_denetimi']
    assert ('kur değişimi' in z['gerekce'])==chk['kur_degisimi_esige_ulasti']==(delta>=0)
    print(base,x,delta>=0)
