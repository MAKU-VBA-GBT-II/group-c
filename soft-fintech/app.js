'use strict'
const $=s=>document.getElementById(s), token=document.querySelector('meta[name=token]').content
const names={codex:'Codex',vibe:'Mistral Vibe',claude:'Claude Code'}
const roles=['ajan1','ajan2','ajan3'], titles=['Piyasa verisi','İşlem analizi','Bağımsız denetim']
const colors=['mint','blue','lilac']
const pages=['Command Center','Agent Network','Live Execution','Financial Data','Simulation History','Analytics & Reports','System Logs']
const paths={
 home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 network:'M9 5a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M2 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M16 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M10 8l-4 7 M14 8l4 7 M8 18h8',
 live:'M2 12h5l3-8 4 16 3-8h5',bank:'M2 8l10-5 10 5z M5 11v7 M12 11v7 M19 11v7 M2 21h20',
 history:'M3 4v6h6 M3 10a9 9 0 1 1 2 8 M12 7v5l4 2',
 report:'M4 3v18h17 M9 16v-5 M14 16V5 M19 16V8',logs:'M3 5h18v14H3z M7 9l3 3-3 3 M13 15h4',
 play:'M6 4l13 8-13 8z',pause:'M8 5v14 M16 5v14',stop:'M5 5h14v14H5z',close:'M6 6l12 12 M6 18L18 6',
 sliders:'M3 7h6 M13 7h8 M9 4v6 M3 17h12 M15 14v6 M15 17h6',menu:'M3 6h18M3 12h18M3 18h18',
 shield:'M12 2l9 4v6q0 6-9 10Q3 18 3 12V6z M8 12l3 3 5-6',
 bot:'M5 7h14q2 0 2 2v8q0 2-2 2H5q-2 0-2-2V9q0-2 2-2 M12 3v4 M9 12v2 M15 12v2 M1 12h2 M21 12h2',
 check:'M21 12a9 9 0 1 1-5-8 M9 11l3 3 9-10',right:'M5 12h14 M14 7l5 5-5 5',
 cloud:'M7 18a5 5 0 1 1 0-10 6 6 0 0 1 11 2 4 4 0 1 1 0 8z',
 arrow:'M4 8h15l-4-4 M20 16H5l4 4',download:'M12 3v12 M7 10l5 5 5-5 M4 16v5h16v-5',
 core:'M5 5h14v14H5z M9 9h6v6H9z M9 2v3 M15 2v3 M9 19v3 M15 19v3 M2 9h3 M2 15h3 M19 9h3 M19 15h3',
}
const ico=k=>'<svg class="ico" aria-hidden="true" viewBox="0 0 24 24"><path d="'+paths[k]+'"/></svg>'
const icons=['home','network','live','bank','history','report','logs']
const safe=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const tag=(s,c='')=>'<span class="pill '+c+'">'+safe(s)+'</span>'
const btn=(id,name,icon,cls='',disabled=false)=>'<button class="'+cls+'" data-act="'+id+'" '+(disabled?'disabled':'')+'>'+(icon?ico(icon):'')+safe(name)+'</button>'
const title=(s,right='')=>'<div class="row section-title"><h2>'+s+'</h2>'+right+'</div>'
const tz={timeZone:'Europe/Istanbul'}
const clock=t=>t?new Date(t*1000).toLocaleTimeString('tr-TR',tz):'—'
const date=t=>new Date(t*1000).toLocaleDateString('tr-TR',{...tz,day:'numeric',month:'short',year:'numeric'})
const seconds=t=>t==null?'—':Math.max(0,t).toLocaleString('tr-TR',{maximumFractionDigits:1})+' sn'
const money=v=>Number(v).toLocaleString('tr-TR',{minimumFractionDigits:4,maximumFractionDigits:4})
const roleName=r=>roles.includes(r)?'Ajan '+r.at(-1):'Çekirdek'
const file=p=>p?.split('/').pop()||'—'
const empty=s=>'<p class="empty">'+safe(s)+'</p>'
const info=(k,v)=>'<div class="row entry"><b>'+safe(k)+'</b><span class="cut">'+safe(v??'—')+'</span></div>'
const iconBox=(k,c)=>'<span class="icon '+c+'">'+ico(k)+'</span>'
const table=(headers,rows)=>'<div class="scroll"><table><thead><tr>'+headers.map(x=>'<th>'+safe(x)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+safe(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const labels={zincir_basladi:'Demo oturumu açıldı',ajan_basladi:'Görev atandı',baglanti:'ACP bağlantısı istendi',initialize:'ACP bağlantısı kuruldu','session/new':'Oturum açıldı','session/prompt':'Görev isteği',izin_istegi:'Komut izni istendi',izin_karari:'İzin kararı',tool_call:'Araç çağrısı',tool_call_update:'Araç durumu',oturum_bitti:'Yanıt tamamlandı',adaptor_kapandi:'Adaptör kapandı',ara_dosya:'Çıktı kaydı',piyasa_kaynagi:'TCMB kaynağı kaydedildi',sentetik_demo_banka:'SAML-D işlemleri TL’ye çevrildi',red_zarfi:'Girdi geri gönderildi',referans_kur_eslesmeleri:'Referans kur eşleşmeleri',zincir_bitti:'Koşu sona erdi',baglanti_hatasi:'Bağlantı hatası',acp_zaman_asimi:'Zaman aşımı',bekletildi:'Görev bekletildi',devam:'Devam edildi'}
const statusText={onay:'Onaylandı',hata:'Hata',red:'Reddedildi',tekil:'Tekil görev bitti',iptal:'İptal',tur_siniri:'Tur sınırı'}
let state, page=0, selected='', busy=false, timer, online=false, detail=-1, profiles=['codex','codex','codex'], fallback='codex', epoch=0
const rowIcon=i=>iconBox(['bank','report','shield','core'][i],['mint','blue','lilac','sand'][i])
const duration=a=>a.start==null?'—':seconds((a.finish??state.now)-a.start)
const jobTitle=i=>['TCMB alış kurlarını al','Banka işlemlerini analiz et','Hesaplamaları ve raporu denetle'][i]
const lastStatus=()=>state.history.find(h=>h.id===state.session)?.status
function logo(i){
 const shapes=['<path d="M5 24 14 9l6 10 6-10 9 15-6 8H11z M14 9l6-5 6 5M11 32l9-13 9 13"/>','<path d="M5 21v-3M10 28V12M15 34V6M20 27V13M25 31V9M30 25V15M35 21v-3" stroke-width="3.5"/>','<path d="m20 4 15 8-15 8L5 12z M5 20l15 8 15-8 M5 28l15 8 15-8"/>']
 return '<div class="symbol '+colors[i]+'"><svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.4">'+shapes[i]+'</svg></div>'
}
function overview(){
 const a=state.agents
 const fields=[['Aktif ajan',a.filter(x=>x.active).length+' / 3','bot','mint'],['Çalışan demo',Number(state.running)+Number(state.external),'live','blue'],['Biten görev',state.events.filter(e=>e.olay==='ara_dosya'&&file(e.yol).startsWith('ajan')).length,'check','lilac'],['Etkileşim',networkEvents().length,'arrow','sand'],['Veri bağlantısı',online?'Bağlı':'Kesildi','cloud','mint']]
 return '<section class="overview">'+fields.map(([k,v,ic,c])=>'<div class="metric">'+iconBox(ic,c)+'<div><small>'+k+'</small><strong>'+v+'</strong></div></div>').join('')+'</section>'
}
function cards(){
 return '<div class="grid">'+state.agents.map((a,i)=>{
  const p=names[a.profile]||names[profiles[i]]
  const out=state.data[a.role]
  const summary=out?.durum==='red'?'Reddedildi':a.output&&out?(i===0?state.data.rates?.length+' kur':i===1?Object.values(state.counts).reduce((x,y)=>x+y,0)+' işlem':statusText[out?.durum]||out?.durum):''
  return '<article class="agent" tabindex="0" data-card="'+i+'"><div class="row">'+logo(i)+tag(a.status,a.status==='Tamamlandı'?'good':a.active?'blue':a.status==='Hata'?'bad':'')+'</div>'+
   '<div class="agent-title"><h3>'+titles[i]+'</h3><div class="sub">Ajan 0'+(i+1)+' · '+safe(p)+(a.profile?' Agent · ACP':' seçili')+' · '+(a.connected?'Bağlı':a.active?'Bağlanıyor':'Pasif')+'</div></div>'+
   '<div class="job"><small>Son görev'+(summary?' · '+safe(summary):'')+'</small>'+(a.task?jobTitle(i):'Henüz görev atanmadı')+'</div>'+
   '<div class="stats"><div><small>Son yanıt · TSİ</small><b>'+clock(a.reply)+'</b></div><div><small>Yanıt süresi</small><b>'+seconds(a.latency)+'</b></div></div>'+
   '<div class="row bottom">'+btn('detail'+i,'Detaylar','right','link')+btn('single'+i,'Çalıştır','play','',state.running||!online)+'</div></article>'
 }).join('')+'</div>'
}
function networkEvents(){
 const list=[]
 for(const e of state.events){
  const r=roleName(e.ajan)
  let from='Çekirdek', to=r,summary='',status=''
  if(e.olay==='session/prompt'){summary=jobTitle(roles.indexOf(e.ajan));status='İstek'}
  else if(e.olay==='ara_dosya'){from=r;to='Çekirdek';summary=file(e.yol);status='Kaydedildi'}
  else if(e.olay==='ajan_basladi'&&e.girdi){summary=[e.girdi,e.banka,e.piyasa].filter(Boolean).map(file).join(' · ');status='Girdi atandı'}
  else if(e.olay==='red_zarfi'){from=r;to='Çekirdek';summary=roleName(e.hedef_ajan)+' için red · '+e.gerekce;status='Geri gönderildi'}
  else continue
  list.push({from,to,summary,status,zaman:e.zaman,ajan:e.ajan})
 }
 return list.reverse()
}
function entry(e,heading,text){
 const i=roles.indexOf(e.ajan)
 return '<div class="entry">'+rowIcon(i<0?3:i)+'<div><b>'+safe(heading)+'</b><small>'+safe(text)+'</small></div><time>'+clock(Date.parse(e.zaman)/1000)+'</time></div>'
}
function network(short){
 const messages=networkEvents()
 const nodes=roles.map((r,i)=>'<div class="node">'+rowIcon(i)+'Ajan '+(i+1)+'</div>').join('')
 const hub='<div class="node">'+rowIcon(3)+'Çekirdek</div>'
 const branches=roles.map((r,i)=>'<div class="edge '+(messages.some(m=>m.ajan===r)?'used':'')+'"></div>').join('')
 return '<section><div class="row"><h2>Agent Network</h2>'+(short?btn('view1','Tümü','right','link'):tag('Çekirdek üzerinden'))+'</div>'+
 '<div class="topology">'+hub+'<div class="branches">'+branches+'</div><div class="nodes">'+nodes+'</div></div>'+
 (messages.length?messages.slice(0,short?3:messages.length).map(e=>entry(e,e.from+' → '+e.to,e.status+' · '+e.summary)).join(''):empty('Henüz aktarım yok.'))+'</section>'
}
function execution(short=false,role=''){
 let events=state.events.filter(e=>!role||e.ajan===role).reverse()
 if(short)events=events.filter(e=>!['tool_call_update','adaptor_kapandi'].includes(e.olay)).slice(0,5)
 return '<section><div class="row"><h2>Live Execution</h2>'+(short?btn('view2','Tümü','right','link'):tag(events.length+' olay'))+'</div><div class="gap">'+
 (events.length?events.map(e=>entry(e,roleName(e.ajan)+' · '+(labels[e.olay]||e.olay),[names[e.acp_araci],e.adaptor,e.karar,e.gerekce,e.durum,e.neden,e.yol,e.girdi,e.kaynak,e.adet,e.baslik].filter(v=>v!=null).join(' · '))).join(''):empty('Gerçek olaylar koşu başladığında listelenecek.'))+'</div></section>'
}
function finance(){
 const s=state.sample, rates=state.data.rates||[]
 const cards=rates.map(k=>'<article><h3>'+safe(k.doviz_cinsi)+'/TRY</h3><strong>'+money(k.alis_kuru_try.deger)+' ₺</strong><small>TCMB alış · '+safe(k.tarih)+' · '+clock(Date.parse(k.alis_kuru_try.uretim_zamani)/1000)+' TSİ</small></article>').join('')
 return '<div class="grid financial">'+(cards||'<article><h3>TCMB</h3>Bu oturumda bülten yok.</article>')+'<article><h3>Kaggle · SAML-D</h3><strong>'+s.count+' işlem</strong><small>Sentetik örneklem · '+(s.match?'SHA-256 eşleşti':s.count?'Yerel dosya okunuyor':'Dosya yok')+'</small></article></div>'
}
function controls(){
 return '<section class="row controls"><div><div class="eyebrow">DEMO MODE</div><small>'+(state.paused?'Sonraki görev bekletilecek':state.running?'Canlı ACP koşusu':state.observing?'Dış oturum · Salt okunur':'Tek seferlik araç onayı gerekir')+'</small></div><div class="actions">'+
 btn('pause',state.paused?'Resume Demo':'Pause Demo',state.paused?'play':'pause','',!state.running)+btn('stop','Stop Demo','stop','',!state.running)+btn('restart','Restart Demo','history','',!state.id)+'</div></section>'
}
function bars(){
 const counts=Object.entries(state.counts),total=counts.reduce((n,[,v])=>n+v,0)
 if(!total)return empty('Bu oturumda doğrulanmış analiz bulunmuyor.')
 const palette={inceleme_gerekli:'#be8746',piyasa_ile_uyumlu:'#529479',yetersiz_veri:'#8f82bb'}
 return counts.map(([k,v])=>'<div class="gap"><div class="row"><span>'+safe(k.replaceAll('_',' '))+'</span><b>'+v+' · %'+(100*v/total).toLocaleString('tr-TR',{maximumFractionDigits:1})+'</b></div><div class="bar"><div style="background:'+(palette[k]||'#738878')+';width:'+(100*v/total)+'%"></div></div></div>').join('')
}
function reports(){
 return '<section><div class="row"><h2>Oturum performansı</h2><div class="actions">'+btn('pdf','PDF','download','',!state.session)+btn('xlsx','Excel','download','',!state.session)+'</div></div>'+
 '<div class="gap">'+table(['Rol','Profil','Durum','Çalışma','Yanıt','Araç çağrısı'],state.agents.map(a=>[roleName(a.role),names[a.profile]||'—',a.status,duration(a),seconds(a.latency),a.calls]))+'</div>'+
 '<p class="sub gap">Yanıt süresi görev isteğinden ACP yanıtının bitişine kadar ölçülür. İzin beklemeleri dahildir.</p></section>'+
 '<div class="split"><section><h2>İşlem dağılımı</h2>'+bars()+btn('rows','İşlem geçmişi','right','link',!state.data.ajan2&&!state.data.rapor)+'</section><section><h2>Hata kayıtları</h2>'+ (state.errors.map(e=>'<p class="cut gap">'+safe(e)+'</p>').join('')||empty('Kayıtlı hata yok.'))+'</section></div>'
}
function render(){
 if(!state)return
 $('crumb').textContent=pages[page]
 $('title').textContent=pages[page]
 $('overline').textContent=['Operasyon merkezi','Mesaj aktarımı','Görev takibi','Veri kaynakları','Oturum arşivi','Performans','Sistem kayıtları'][page].toLocaleUpperCase('tr-TR')
 $('nav').innerHTML=pages.map((p,i)=>'<a class="'+(i===page?'active':'')+'" href="#'+i+'">'+ico(icons[i])+p+'</a>').join('')
 $('start').disabled=busy||!online||state.running
 $('link').className='pill '+(online?'good':'bad')
 $('link').textContent=online?'LIVE SYSTEM · Bağlı':'Bağlantı kesildi'
 const s=state, p=s.pending
 $('permission').hidden=!p||!online
 if(p){
  $('asking').textContent=roleName(p.ajan)+' · Bir defalık araç izni'
  $('command').textContent=p.komut||p.baslik
 }
 const status=lastStatus()
 $('context').innerHTML='<div class="row"><div>'+tag(s.selectedLive?'Canlı koşu':s.session?'Oturum kaydı':'Beklemede',s.selectedLive?'good':'')+'　'+safe(s.session?date(s.history.find(x=>x.id===s.session)?.start)+' · '+(statusText[status]||status||'—')+' · '+s.session:s.running?'Başlatılıyor…':'Henüz kayıt yok')+'</div>'+(selected?btn('current','Güncel oturuma dön','right','link'):'')+'</div>'+
 (s.observing?'<p class="gap">Dış oturum · Salt okunur. '+(s.externalPending?'Komut izni bekleniyor. ':'')+'<a href="http://127.0.0.1:8780/" target="_blank" rel="noopener">Kaynak paneli aç</a></p>':'')+
 (s.events[0]?.kaynak_oturum?'<p>Kaynak oturum: '+safe(s.events[0].kaynak_oturum)+'</p>':'')+
 (s.errors.length?'<p class="bad cut">'+safe(s.errors.at(-1))+'</p>':'')
 const views=[
  ()=>title('System Overview',tag(state.selectedLive?'Koşu etkin':state.running||state.external?'Kayıt görünümü':'Aktif koşu yok',state.selectedLive?'good':''))+overview()+title('Live Agent Control','<small>3 görev rolü · Gerçek ACP oturumları</small>')+cards()+controls()+'<div class="split">'+network(true)+execution(true)+'</div>'+title('Financial Data',btn('view3','Kaynaklar','right','link'))+finance(),
  ()=>network(false),
  ()=>controls()+'<div class="gap">'+execution()+'</div>',
  ()=>finance()+'<section class="gap"><h2>Kaynak doğrulaması</h2>'+info('Örneklem SHA-256',s.sample.sha)+info('Oturum CSV satırı',s.data.bank)+info('Bülten türü',s.data.marketType)+
     (s.data.rates||[]).map(k=>info(k.doviz_cinsi,k.alis_kuru_try.kaynak)).join('')+
     '<p class="gap"><a href="https://www.kaggle.com/datasets/berkanoztas/synthetic-transaction-monitoring-dataset-aml" target="_blank" rel="noopener">Kaggle kaynağı</a> · <a href="https://www.tcmb.gov.tr/kurlar/today.xml" target="_blank" rel="noopener">TCMB bülteni</a></p></section>',
  ()=>'<section><h2>Demo oturumları</h2>'+ (s.history.map(h=>'<div class="row entry"><div><b>'+date(h.start)+' · '+clock(h.start)+'</b><small>'+safe(h.id)+' · '+(h.target==='all'?'Tam zincir':roleName(h.target))+'</small></div>'+tag(statusText[h.status]||h.status)+btn('open:'+h.id,'İncele','right')+'</div>').join('')||empty('Oturum yok.'))+'</section>',
  reports,
  ()=>'<section><h2>Gerçek terminal çıktısı</h2><pre>'+safe(s.terminal.map(t=>clock(t[0])+' '+t[1]).join('\n')||s.externalLines.join('\n')||'Bu kayıtta terminal metni saklanmamış.')+'</pre><h2>Çekirdek olayları</h2><pre>'+safe(s.events.map(e=>JSON.stringify(e)).join('\n'))+'</pre></section>'
 ]
 const scrolls=[...$('page').querySelectorAll('.scroll,pre')].map(el=>[el.scrollTop,el.scrollLeft])
 $('page').innerHTML=views[page]()
 $('page').querySelectorAll('.scroll,pre').forEach((el,i)=>{if(scrolls[i]){el.scrollTop=scrolls[i][0];el.scrollLeft=scrolls[i][1]}})
 if(detail>=0&&$('drawer').open){const scroll=$('drawer').scrollTop;showDetail(detail);$('drawer').scrollTop=scroll}
}
function modal(label,body){
 $('detailTitle').textContent=label
 $('content').innerHTML=body
 if(!$('drawer').open)$('drawer').showModal()
}
function showDetail(i){
 detail=i
 const a=state.agents[i],d=state.data
 const output=i===0?d.rates:i===1?d.ajan2&&state.counts:d.ajan3
 const events=state.events.filter(e=>e.ajan===a.role)
 const actions=events.filter(e=>e.olay==='baglanti')
 const text=state.terminal.filter(([time])=>time>=a.start&&time<=(a.finish||state.now)).map(x=>x[1]).join('\n')
 modal(roleName(a.role)+' · '+titles[i],
  info('Profil',names[a.profile])+info('ACP oturumu',a.session)+info('Durum',a.status)+info('Toplam süre',duration(a))+info('İstek → yanıt',seconds(a.latency))+
  info('Girdi',a.input)+info('Çıktı',a.output)+info('Araç çağrısı',a.calls)+
  '<h3>Gönderilen görevler</h3>'+ (actions.map(e=>'<pre>'+safe(e.istem)+'</pre>').join('')||empty('Görev yok.'))+
  '<h3>Gerçek çıktı</h3><pre>'+safe(output?JSON.stringify(output,null,2):'Doğrulanmış çıktı yok.')+'</pre>'+
  '<h3>ACP terminali</h3><pre>'+safe(text||'Terminal metni bulunmuyor.')+'</pre>'+execution(false,a.role))
}
function configure(){
 detail=-1
 const select=(label,id,val,extra)=>'<label class="field">'+label+'<select id="'+id+'">'+(extra?'<option value="">Kapalı</option>':'')+Object.entries(names).map(([k,n])=>'<option value="'+k+'" '+(val===k?'selected':'')+'>'+n+'</option>').join('')+'</select></label>'
 modal('ACP profilleri','<p class="gap">Üç rol ayrı ACP oturumları kullanır. Mistral Vibe tek bir profildir. Seçimler yeni görevde uygulanır.</p>'+
 roles.map((r,i)=>select(roleName(r)+' · '+titles[i],r,profiles[i])).join('')+select('Yedek bağlantı','fallback',fallback,true)+
 '<p class="sub">İzin veya araç isteğinden önce bağlantı kesilirse farklı bir yedek profil denenir. Girdisi üretilemeyen görev çalıştırılmaz.</p>'+btn('save','Uygula','check','primary gap'))
}
async function api(path,body){
 const res=await fetch('/'+path,{headers:{'X-Center':token,'Content-Type':'application/json'},cache:'no-store',...(body?{method:'POST',body:JSON.stringify(body)}:{})})
 if(!res.ok)throw Error((await res.json().catch(()=>({}))).error||'Sunucu isteği başarısız.')
 return res
}
function notice(msg){$('alert').hidden=!msg;$('alert').textContent=msg}
async function poll(){
 clearTimeout(timer)
 const turn=++epoch
 try{
  const next=await (await api('state?id='+encodeURIComponent(selected))).json()
  if(turn!==epoch)return
  if(!online)notice('')
  state=next;online=true;render()
 }catch(e){
  if(turn!==epoch)return
  online=false
  $('link').textContent='Bağlantı kesildi';$('link').className='pill bad'
  $('permission').hidden=true;$('start').disabled=true
  $('page').innerHTML=empty('Gözlemciye ulaşılamıyor. Yeniden bağlanılıyor…')
  $('context').textContent=''
  notice(e.message)
 }finally{if(turn===epoch)timer=setTimeout(poll,(state?.running||state?.external)?2200:12000)}
}
async function command(path,data={}){
 if(busy||!online)return
 busy=true;epoch++;clearTimeout(timer);notice('')
 try{
  await api(path,{id:state.id,...data})
  if(['start','restart'].includes(path)){selected='';location.hash='0'}
 }catch(e){notice(e.message)}
 finally{busy=false;await poll()}
}
async function start(target='all',action='start'){
 if(target!=='all'&&!confirm(roleName(target)+' · '+names[profiles[roles.indexOf(target)]]+' tek başına çalıştırılsın mı? '+(target==='ajan1'?'TCMB’den yeni bülten alınacak.':'Seçili oturumun doğrulanmış girdileri kullanılacak: '+(state.session||'Yok'))))return
 await command(action,{profiles,target,fallback,parent:state.session})
}
async function act(key){
 if(key.startsWith('detail'))return showDetail(+key.at(-1))
 if(key.startsWith('single'))return start(roles[+key.at(-1)])
 if(key.startsWith('view')){location.hash=key.at(-1);return}
 if(key.startsWith('open:')||key==='current'){selected=key.split(':')[1]||'';location.hash=key==='current'?'0':'5';return poll()}
 if(key==='save'){profiles=roles.map(r=>$(r).value);fallback=$('fallback').value;$('drawer').close();render();return}
 if(key==='pause')return command(state.paused?'resume':'pause')
 if(key==='stop'&&confirm('Yalnız bu demo oturumu durdurulsun mu?'))return command('stop')
 if(key==='restart'&&confirm('Yeni TCMB bülteniyle tam zincir yeniden başlatılsın mı?'))return start('all','restart')
 if(['xlsx','pdf','rows'].includes(key)){
  const id=state.session
  notice('Rapor hazırlanıyor…')
  const res=await api(key+'?id='+encodeURIComponent(id))
  notice('')
  if(key==='rows'){
   const rows=await res.json()
   detail=-1
   modal('İşlem geçmişi',table(['İşlem','Döviz','TL','Karar','Denetim'],rows.map(r=>[r.islem_id,r.doviz_cinsi,Number(r.tutar_try.deger).toLocaleString('tr-TR',{minimumFractionDigits:2}),r.analiz_sonucu,r.denetim_etiketi||'—'])))
  }else{
   const a=document.createElement('a');a.href=URL.createObjectURL(await res.blob());a.download='Soft-Fintech-'+id+'.'+key;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),8000)
  }
 }
}
document.querySelectorAll('[data-icon]').forEach(e=>e.insertAdjacentHTML('afterbegin',ico(e.dataset.icon)))
document.addEventListener('click',e=>{
 if(!e.target.closest('#rail,#menu'))$('rail').classList.remove('visible')
 const action=e.target.closest('[data-act]'),card=e.target.closest('[data-card]')
 if(action)act(action.dataset.act).catch(e=>notice(e.message))
 else if(card)showDetail(+card.dataset.card)
})
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('[data-card]'))showDetail(+e.target.dataset.card)})
$('drawer').onclose=()=>detail=-1
$('close').onclick=()=>$('drawer').close()
$('menu').onclick=()=>$('rail').classList.toggle('visible')
$('settings').onclick=configure
$('start').onclick=()=>start()
$('nav').onclick=()=>$('rail').classList.remove('visible')
for(const key of ['yes','no'])$(key).onclick=()=>command('allow',{seq:state.pending.seq,allow:key==='yes'})
function navigate(){page=/^#[0-6]$/.test(location.hash)?Number(location.hash[1]):0;if(online)render();window.scrollTo(0,0)}
window.onhashchange=navigate
function tick(){const t=Date.now()/1000;$('date').textContent=date(t);$('clock').textContent=clock(t)+' TSİ'}
tick();setInterval(tick,1000);navigate();poll()
