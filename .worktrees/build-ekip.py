from pathlib import Path
import json
src=Path('src')
def oturum(glob):
 r=next(Path('runs').glob(glob))
 iz=[]
 for l in (r/'oturum.jsonl').read_bytes().splitlines():
  e=json.loads(l)
  if e['olay'] in 'zincir_basladi ajan_basladi beceri_okundu session/prompt izin_istegi izin_karari ara_dosya red_zarfi zincir_bitti kontrollu_denetim_girdisi'.split():
   iz.append({k:v for k,v in e.items() if k in 'olay zaman ajan tur durum beceri karar yol girdi gerekce hedef_ajan sorunlu_alanlar'.split()})
 return dict(id=r.name,iz=iz,files={p.name:json.loads(p.read_bytes()) for p in r.glob('*.json') if p.name.startswith(('ajan','rapor'))})
data=[oturum('20261223T*'),oturum('20261222T1203*')]
s=(src/'web_demo.html').read_text('utf8')
for f in ['ajan2_panel.js','ajan2_panel.css','tcmb.css','tcmb.js','sunum.css','denetim.js','merkez.css','merkez.js']:
 s=s.replace('/* '+f+' */' if f.startswith('ajan2') else '__'+f+'__',(src/f).read_text('utf8'))
s=s.split('el("normal").onclick =')[0]
s=s.replace('</head>','''<style>
#kosu,#araclar,#izinler,#sistem,#revizyon,.sidebar a:is([href="#araclar"],[href="#izinler"],[href="#sistem"],[href="#revizyon"]),#kayit details{display:none!important}

#ozet{background:#111e38;color:#eef5ff;border-top:4px solid #536be3;scroll-margin-top:12px}
#ozet p{margin:.5rem 0 .8rem;line-height:1.5}
#ozet button{font:600 14px system-ui;min-height:42px;padding:8px 14px}
#ozet .actions{display:flex;flex-wrap:wrap;gap:8px}
#ozet #soru strong{color:#533910}#ozet #soru{background:#fff5db}#ozet #sonLink a,#simNot{color:#9ecbff;font-weight:600}
#simLog{background:#0e1a35;color:#bce8ff;padding:10px 14px;border-radius:10px;font:13px/1.6 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
#soru{padding:12px;background:#fff5db;border:1px solid #e9cd8c;border-radius:12px;color:#533910}
#ozet a{font-weight:600;color:#184ab3}
#ozet #bitir,#ozet #reddet{background:#963539;color:white}
#ozet button:disabled{opacity:.5}
#ozet .pipeline .steps a{min-height:44px;padding-top:3px;padding-bottom:3px}#ozet .pipeline .steps a b{height:36px;width:36px}#ozet .pipeline{margin:12px 0 0;box-shadow:none;padding:10px}
#ozet .pipeline h2{font-size:16px}
</style></head>''').replace('</header>','''</header>
<section id="ozet" class="panel">
<h2>Ajan simülasyonu</h2>
<p>505 sentetik işlem · 500.000 TL eşik · 3× medyan · %2 kur değişimi</p>
<p class="caption">Kayıtlar hızlandırılmış olarak oynatılır. Her ajana sırayla izin verin. Seçimleriniz yalnızca bu tarayıcıda geçerli, gerçek komut çalıştırılmaz.</p>
<div class="actions"><button id="oynat">▶ Görevi Başlat</button><button class="secondary" id="geriOynat">Kontrollü geri gönderme</button><button id="bitir" disabled>Durdur</button><button class="secondary" id="atla">Sonuçları göster</button></div>
<p id="simNot" role="status"></p>
<div id="soru" hidden><strong id="soruMetin"></strong><div class="actions"><button id="kabul">Bir kez izin ver</button><button id="reddet">Reddet</button></div></div>
<div id="sonLink" hidden><a href="#analiz">İşlemleri incele</a> · <a href="#sonuclar">Raporu gör</a></div>
<pre id="simLog" role="log"></pre></section>''').replace('href="#kosu"','href="#ozet"').replace('Görev Yönetimi','Simülasyon').replace('Canlı İş Akışı','İş akışı').replace('Canlı Oturum','Oturum').replace('Bu sunucu oturumu','Simülasyon').replace('Aktif araç','Kayıt aracı').replace('__DEMO_TOKEN__','').replace('if (yeniIzin) requestAnimationFrame','if (false) requestAnimationFrame')
s+='\nconst senaryolar='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+';\n'+Path('../sim.js').read_text('utf8')+'</script></body></html>'
Path('../ekip-demo/dist/index.html').write_text(s,'utf8')
