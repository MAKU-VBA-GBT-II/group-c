'use strict'
const token=document.querySelector('meta[name=token]').content
// Oturum seçilmediğinde sunucu son kaydı getirir. Boş görünüm için ayrı seçim kullan.
const blankView='__blank__'
let batchKey='', cache=[]
let s,tab='home',sid='',busy=false,timer,epoch=0,connected=false,watch='',lastCount=0,seen='',pendingStart=false
let profiles=['codex','codex','codex'],fallback='',selectedCurrency='',opened=-1
const views={bank:{pageIndex:0,reasonFilter:'',order:0},report:{pageIndex:0,reasonFilter:'',order:0}}
function selectTab(next){
 if(views[tab])Object.assign(views[tab],{pageIndex,reasonFilter,order})
 tab=next
 if(views[tab])({pageIndex,reasonFilter,order}=views[tab])
}
const btn=(id,label)=>'<button data-do="'+safe(id)+'">'+safe(label)+'</button>'
const put=(id,html)=>{const el=$(id)
 if(el.lastMarkup===html)return
 const expanded=[...el.querySelectorAll('details[open] summary b')].map(b=>b.textContent)
 const scroll=el.querySelector('.entries')?.scrollTop
 el.innerHTML=html;el.lastMarkup=html
 if(expanded.length)for(const b of el.querySelectorAll('summary b'))if(expanded.includes(b.textContent))b.closest('details').open=true
 if(scroll&&el.querySelector('.entries'))el.querySelector('.entries').scrollTop=scroll}
const notice=text=>{$('notice').textContent=text;$('notice').hidden=!text}
async function api(path,body){
 const res=await fetch('/'+path,{cache:'no-store',headers:{'X-Center':token,'Content-Type':'application/json'},...(body?{method:'POST',body:JSON.stringify(body)}:{})})
 if(!res.ok)throw Error((await res.json().catch(()=>({}))).error||'Sunucuya erişilemiyor')
 return res
}
function permissionText(p,now){
 const remaining=Date.parse(p.zaman)/1000+p.saniye-now
 const valid=Number.isFinite(p.saniye)&&Number.isFinite(remaining)&&remaining<=p.saniye
 return role(p.ajan)+' · '+(profile[p.acp_araci]||'ACP')+' · İzin #'+p.seq+
  (valid?' · Yaklaşık '+Math.max(0,Math.ceil(remaining))+' sn kaldı':'')
}
function elapsed(){
 $('clock').textContent=clock(Date.now()/1000)+' TSİ'
 if(connected&&s?.pending)$('ask').textContent=permissionText(s.pending,s.now+(performance.now()-s.receivedAt)/1000)
 if(!s?.summary.start){$('elapsed').textContent='';return}
 const z=s.summary
 const t=Math.max(0,Math.floor((z.stop??(connected?Date.now()/1000:s.now))-z.start))
 $('elapsed').textContent=[Math.floor(t/3600),Math.floor(t/60)%60,t%60].map(n=>String(n).padStart(2,'0')).join(':')
}
function transfer(e,delay){
 const i=roles.indexOf(e.ajan)
 if(i<0||tab!=='home'||!['session/prompt','ara_dosya','red_zarfi'].includes(e.olay))return
 const svg=$('routes'),path=$('route'+i),ns=svg.namespaceURI
 if(!svg.getBoundingClientRect().width)return
 const dot=document.createElementNS(ns,'circle')
 dot.setAttribute('fill',['#42C993','#D4B775','#77D8B1'][i]);dot.setAttribute('r','6');dot.setAttribute('stroke','white');dot.setAttribute('stroke-width','2')
 dot.dataset.event=e.olay;dot.dataset.session=s.session
 dot.setAttribute('visibility','hidden');svg.append(dot)
 const start=performance.now()+delay,session=s.session
 function frame(now){
  if(!connected||s.session!==session||now-start>1250){dot.remove();return}
  if(now>=start){
   if(!dot.dataset.flow){
    dot.dataset.flow='1'
    path.animate([{strokeDasharray:'7 5',strokeDashoffset:0},{strokeDasharray:'7 5',strokeDashoffset:e.olay==='session/prompt'?-60:60}],1250)
   }
   const fraction=(now-start)/1250
   const p=path.getPointAtLength(path.getTotalLength()*(e.olay==='session/prompt'?fraction:1-fraction))
   dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);dot.setAttribute('visibility','visible')
  }
  requestAnimationFrame(frame)
 }
 requestAnimationFrame(frame)
}
const glyph=['<path d="M4 17V7M10 20V4M16 15V9M22 18V6"/>','<path d="M3 20h18M6 16v-5m6 5V4m6 12V8"/>','<path d="M12 2 3 6v6q0 6 9 10 9-4 9-10V6Z M8 12l3 3 5-6"/>']
function agent(a,i){
 const used=profile[a.used],pick=profile[a.chosen]||profile[profiles[i]],done=a.status==='Tamamlandı'
 const state=a.status==='İzin bekliyor'?'wait':done?'done':a.status==='Hata'||a.status==='Kesildi'?'failed':a.active?'busy':''
 let text=['TCMB bülteni bekleniyor','Piyasa verisi bekleniyor','Analiz sonucu bekleniyor'][i]
 if(done)text=[(s.data.rates?.length??'—')+' alış kuru',s.summary.amounts?num(s.summary.amounts.n)+' işlem analiz edildi':'Analiz kaydedildi',mark(s.data.ajan3?.durum)][i]
 else if(a.active)text=state==='wait'?'Komut izni gerekli':a.connected?['TCMB verisi alınıyor','İşlemler analiz ediliyor','Sonuçlar denetleniyor'][i]:'ACP oturumu açılıyor'
 else if(a.status==='Çalıştırılmadı')text='Görev atanmadı'
 else if(a.start)text=a.error||a.status
 const p='Seçim: '+pick+' · '+(used?(a.connected?'Bağlı: ':'Kullanılan: ')+used:
  profile[a.profile]?'Denenen: '+profile[a.profile]:'Bağlantı bekleniyor')
 return '<article tabindex="0" role="button" data-do="agent'+i+'" class="node c'+i+' '+state+'"><div class="row"><div class="rank"><span class="symbol"><svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round">'+glyph[i]+'</svg></span>AJAN '+(i+1)+'</div><span class="status">'+safe(a.status)+'</span></div><h2>'+titles[i]+'</h2><small title="'+safe(p)+'">'+safe(p)+'</small><p title="'+safe(text)+'">'+safe(text)+'</p><div class="row bottom"><span>'+sec(seconds(s,a))+'</span><b>Detaylar ›</b></div></article>'
}
function home(){
 const z=s.summary,active=s.agents.find(a=>a.active),count=s.agents.filter(a=>a.status==='Tamamlandı').length
 $('fxLabel').textContent=z.valid?latestRates(s).length+' kur · '+latestRates(s)[0].tarih:'Kaynak doğrulanmadı'
 $('csvLabel').textContent=Object.keys(z.sample).length?'Sentetik örneklem':'Örneklem bekleniyor'
 const target=s.events[0]?.hedef
 $('progress').textContent=s.events.length?count+' / '+(roles.includes(target)?1:3)+' rol tamamlandı':'Görev bekleniyor'
 $('coreState').textContent=s.paused?'Duraklatma istendi':active?active.status:z.complete?'Denetim onaylandı':mark(z.status)
 for(const [i,r] of roles.entries())$('route'+i).classList.toggle('lit',z.transfers.some(m=>m.role===r))
 put('nodes',s.agents.map(agent).join(''))
 put('batch',preview(s))
 put('events',timeline(s.events,true));put('times',times(s))
 put('decisions',risk(s))
 $('runId').textContent=s.session?'#'+s.session.slice(-8):''
 put('rates','<div class="row">'+rates(s)+'</div>'+(z.ratesAt?'<small>Yayın '+safe(latestRates(s)[0].tarih)+' · Kayıt '+clock(z.ratesAt)+' TSİ</small>':''))
 const keys=Object.keys(z.sample)
 if(!keys.includes(selectedCurrency))selectedCurrency=keys[0]
 const d=z.sample[selectedCurrency]
 put('sample',d?'<div class="row"><b>SAML-D · '+num(s.sample.count)+' sentetik işlem</b><button class="text" data-do="currency">'+safe(selectedCurrency)+' ›</button></div>'+histogram(d,selectedCurrency):empty())
}
function modal(name,content){
 $('modalTitle').textContent=name
 const scroll=$('drawer').scrollTop
 $('body').innerHTML=content
 if(!$('drawer').open)$('drawer').showModal()
 else $('drawer').scrollTop=scroll
}
function agentDetail(i){
 opened=i
 const a=s.agents[i]
 modal(role(a.role)+' · '+titles[i],key('Profil seçimi',profile[a.chosen]||profile[profiles[i]])+key('Gerçek adaptör',a.adapter)+key('Oturum',a.session)+key('Durum',a.status)+key('Yanıt',clock(a.reply))+key('Çalışma / yanıt',sec(seconds(s,a))+' / '+sec(a.latency))+key('Araç çağrısı',a.calls)+key('Girdi',a.input)+key('Çıktı',a.output)+key('Hata',a.error)+
 (!s.running&&(!s.demo||i===0)?btn('single'+i,'Yalnız bu rolü çalıştır'):'')+'<h3>İşlem geçmişi</h3>'+timeline(s.events.filter(e=>e.ajan===a.role)))
}
function options(){
 const select=(p,i)=>'<label class="field">'+(i===3?'Yedek':titles[i])+'<select id="p'+i+'">'+(i===3?'<option value="">Kapalı</option>':'')+Object.entries(profile).map(([k,n])=>'<option value="'+k+'" '+(p===k?'selected':'')+'>'+n+'</option>').join('')+'</select></label>'
 modal('Yeni çalışma profilleri','<p>Mistral Vibe tek bir ACP profilidir. Bağlantı yalnızca adaptör yanıt verdiğinde doğrulanır.</p>'+[...profiles,fallback].map(select).join('')+'<p class="between">Yedek profil, araç çağrısı veya izin isteği öncesindeki bağlantı hatalarında denenir.</p>'+btn('save','Seçimleri kaydet'))
}
function sources(){
 modal('Finansal kaynaklar',rates(s)+key('Son doğrulanmış veri kaydı',stamp(s.summary.ratesAt))+key('Bülten tarihi ve adresi',s.demo?'Demo · verilen kur':s.summary.valid?'Doğrulandı':'—')+(s.data.rates||[]).map(k=>key(k.doviz_cinsi,k.alis_kuru_try.kaynak)).join('')+
 '<h3>Sentetik SAML-D örneklemi</h3>'+Object.entries(s.summary.sample).map(([code,g])=>key(code,num(g.n)+' işlem')).join('')+'<p>Örneklemdeki kategori ödeme para birimidir. Dolandırıcılık etiketi veya risk puanı yoktur.</p><div class="reportgrid">'+archive(s)+'</div>')
}
function showTab(){
 $('home').hidden=tab!=='home';$('other').hidden=tab==='home'
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('selected',b.dataset.tab===tab))
 if(tab==='home')home()
 else if(tab==='bank')put('other',ledger(s,false,false))
 else if(tab==='report')put('other',s.data.invalid?empty('Kanıt doğrulanamadı. Rapor dışa aktarılamaz.'):s.session?'<div class="row between"><div class="actions">'+btn('pdf','PDF indir')+btn('xlsx','Excel indir')+btn('rows','İşlemler')+'</div>'+btn('current','Güncel oturuma dön')+'</div>'+report(s):empty('Rapor için oturum bekleniyor'))
 else if(tab==='history')put('other',paper('Oturumlar · TSİ',s.history.map(h=>'<div class="row between"><span>'+stamp(h.start)+' · '+(h.demo?'Örnek oturum · ':'')+safe(mark(h.status))+' · #'+safe(h.id.slice(-8))+'</span><div>'+btn('open:'+h.id,'Rapor')+btn('compare:'+h.id,'Seçili koşuyla karşılaştır')+'</div></div>').join('')+btn('current','Güncel oturuma dön')))
 else put('other',paper('Çekirdek kayıtları',key('Oturum',s.session)+key('Kaynak oturum',s.events[0]?.kaynak_oturum)+key('SAML-D özeti',s.events[0]?.orneklem_sha256)+'<h3>Terminal</h3><pre>'+safe(s.terminal.map(t=>clock(t[0])+' '+t[1]).join('\n')||s.externalLines.join('\n')||'Kayıt yok')+'</pre><h3>ACP olayları ve görevler</h3><pre>'+safe(s.events.map(e=>JSON.stringify(e,null,2)).join('\n'))+'</pre>'))
}
function draw(){
 const a=s.agents.find(a=>a.active),p=s.pending,z=s.summary
 $('mode').textContent=s.selectedLive?'Canlı':s.session?'Oturum kaydı':'Hazır'
 $('demoNotice').hidden=!s.demo
 const login=s.agents.filter(a=>a.login).map(a=>role(a.role)+' · '+profile[a.profile]+
  ' için kimlik doğrulama gerekli. '+a.login+' Ardından görevi yeniden başlatın.').join(' ')
 if($('loginNotice').textContent!==login)$('loginNotice').textContent=login
 $('loginNotice').hidden=!login
 document.body.classList.toggle('demo-view',!!s.demo)
 $('mode').className=s.selectedLive?'good':''
 $('headline').textContent=s.paused?'Sonraki görev bekletiliyor':a?titles[roles.indexOf(a.role)]+' · '+a.status:s.running&&!sid?'Görev hazırlanıyor':z.complete?'Bağımsız denetim onaylandı':mark(z.status)
 $('start').disabled=s.running||busy;$('stop').disabled=$('pause').disabled=!s.running||busy
 $('restart').disabled=busy||(!s.id&&!s.session)
 $('reset').disabled=busy||s.running||!s.session
 $('pause').textContent=s.paused?'Devam et':'Duraklat'
 $('permit').hidden=!p&&!s.externalPending
 document.body.classList.toggle('asking',!$('permit').hidden)
 if(p||s.externalPending){
  if(!p)$('ask').textContent='Dış oturum · İzin gerekli'
  $('why').textContent=p?titles[roles.indexOf(p.ajan)]+' komutunu kontrol edin.':'İzni kaynak panelde verin.'
  $('cmd').textContent=p?.komut||p?.baslik||''
  $('cmd').parentElement.hidden=!p;$('deny').hidden=!p
  $('allow').textContent=p?'Bir kez izin ver':'Kaynak paneli aç'
  $('allow').disabled=$('deny').disabled=busy
 }
 if(s.session!==seen){lastCount=0;seen=s.session;$('events').scrollTop=0;$('drawer').close()}
 const prior=[...document.querySelectorAll('#nodes .node')].map(n=>n.classList.contains('done'))
 const fresh=s.events.slice(lastCount)
 const follow=s.session&&(watch===s.session||pendingStart&&!sid)
 if(s.selectedLive&&!sid)watch=s.session
 const finished=follow&&z.finished&&!s.running
 if(finished){pendingStart=false;watch='';$('drawer').close();window.scrollTo(0,0)}
 showTab()
 if(follow||s.selectedLive&&lastCount){
  if(fresh.length&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   const flash=el=>el?.animate([{transform:'translateY(5px)',opacity:.55},{transform:'translateY(0)',opacity:1}],430)
   flash($('events').firstElementChild)
   if(fresh.some(e=>e.olay==='ara_dosya'))flash($('batch'))
   document.querySelectorAll('#nodes .node').forEach((node,i)=>{
    if(node.classList.contains('done')&&!prior[i]){
     flash($('progress'))
     node.querySelector('.status').animate([{transform:'scale(.8)'},{transform:'scale(1.12)'},{transform:'scale(1)'}],620)
    }
   })
  }
  let delay=0
  for(const e of fresh)if(['session/prompt','ara_dosya','red_zarfi'].includes(e.olay)){
   transfer(e,delay);delay+=380
  }
 }
 if(finished){
  const id=s.session
  const openReport=()=>{if(s.session===id&&s.summary.finished){selectTab('report');showTab()}}
  const packets=fresh.filter(e=>['session/prompt','ara_dosya','red_zarfi'].includes(e.olay)).length
  if(tab==='home'&&packets)setTimeout(openReport,1350+380*(packets-1))
  else openReport()
 }
 if(s.session)pendingStart=false
 lastCount=s.events.length
 if(opened>=0&&$('drawer').open)agentDetail(opened)
 elapsed()
}
async function poll(){
 clearTimeout(timer)
 const v=++epoch
 try{
  const next=await (await api('state?id='+encodeURIComponent(sid))).json()
  next.receivedAt=performance.now()
  if(v!==epoch)return
    const key=next.summary.amounts?next.session+JSON.stringify(next.events.filter(e=>e.olay==='ara_dosya'))+next.summary.audit.count:''
  if(batchKey!==key){
   const rows=key?await (await api('rows?id='+encodeURIComponent(next.session))).json():[]
   if(v!==epoch)return
   cache=rows;batchKey=key
   reasonFilter='';order=0;pageIndex=0
   for(const v of Object.values(views))Object.assign(v,{pageIndex:0,reasonFilter:'',order:0})
  }
  next.transactions=cache
  s=next;if(!connected)notice('');connected=true
  $('link').textContent='Gözlemci bağlı';$('link').className='good'
  draw()
 }catch(e){
  if(v!==epoch)return
  connected=false;$('link').textContent='Bağlantı kesildi';$('link').className='failed'
  $('permit').hidden=true;document.body.classList.remove('asking')
  for(const key of ['start','pause','stop','restart','reset'])$(key).disabled=true
  $('nodes').querySelectorAll('.busy').forEach(n=>n.classList.remove('busy'))
  notice('Son görüntü · '+e.message)
 }finally{if(v===epoch)timer=setTimeout(poll,s?.running||s?.observing?1250:6500)}
}
async function send(action,data={}){
 if(!connected||busy)return
 busy=true;epoch++;clearTimeout(timer);notice('')
 try{
  await api(action,{id:s.id,...data})
  if(['start','restart'].includes(action)){pendingStart=true;watch='';sid='';tab='home';$('drawer').close()}
 }catch(e){notice(e.message)}
 finally{busy=false;await poll()}
}
function start(target='all',action='start'){
 if(s.demo&&['ajan2','ajan3'].includes(target))return notice('Tekil ajan için gerçek bir kaynak oturum seçin.')
 if(target!=='all'&&!confirm(titles[roles.indexOf(target)]+' tek başına çalıştırılsın mı? '+(target==='ajan1'?'Yeni bülten alınacak.':'Girdi oturumu: '+(s.session||'—'))))return
 return send(action,{profiles,target,fallback,parent:s.session})
}
async function action(k){
 if(k.startsWith('agent'))return agentDetail(+k.at(-1))
 if(k.startsWith('single'))return start(roles[+k.at(-1)])
 if(k==='currency'){selectedCurrency=Object.keys(s.summary.sample).find(x=>x!==selectedCurrency)||selectedCurrency;home();return}
 if(k==='save'){profiles=roles.map((r,i)=>$('p'+i).value);fallback=$('p3').value;$('drawer').close();showTab();return}
 if(k.startsWith('open:')||k==='current'){sid=k.split(':')[1]||'';selectTab(sid?'report':'home');watch='';window.scrollTo(0,0);return poll()}
 if(k.startsWith('compare:')){
  if(!s.session||k.slice(8)===s.session)return notice('Karşılaştırmak için başka bir oturum seçin.')
  const other=await (await api('state?id='+k.slice(8))).json()
  const fields=x=>[mark(x.summary.status),sec((x.summary.stop||x.now)-x.summary.start),num(x.summary.amounts?.n),num(x.counts.inceleme_gerekli),x.summary.transfers.length||'—',...x.agents.map(a=>sec(a.latency))]
  modal('Oturum karşılaştırması',tables(['Ölçüm','#'+s.session.slice(-8),'#'+other.session.slice(-8)],['Durum','Süre','İşlem','İnceleme','Aktarım','A1 yanıt','A2 yanıt','A3 yanıt'].map((n,i)=>[n,fields(s)[i],fields(other)[i]])));return
 }
 if(['pdf','xlsx','rows'].includes(k)){
  const id=s.session
  notice('Belge hazırlanıyor…')
  const r=await api(k+'?id='+encodeURIComponent(id));notice('')
  if(k==='rows'){
   const rows=await r.json()
   modal('İşlem kayıtları',rows.length?tables(['İşlem','TL','Karar','Denetim','Ajan 2 gerekçesi','Ajan 3 gerekçesi'],rows.map(x=>[x.islem_id,num(x.tutar_try.deger,2),decision[x.analiz_sonucu],decision[x.denetim_etiketi],x.gerekce,x.denetim_gerekcesi])):empty());return
  }
  const a=document.createElement('a');a.href=URL.createObjectURL(await r.blob());a.download='VBA-Bankacilik-'+id+'.'+k;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),8000)
 }
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-do],[data-tab]');if(!b||!s)return
 if(b.dataset.tab){selectTab(b.dataset.tab);showTab();window.scrollTo(0,0)}
 else action(b.dataset.do).catch(e=>notice(e.message))
})
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('.node'))e.target.click()})
$('start').onclick=()=>start()
$('reset').onclick=()=>{
 if(!connected||busy||s.running)return
 $('reset').disabled=true
 sid='20261230T175802913635Z-26274d7f';tab='home';pendingStart=false;watch='';selectedCurrency=''
 pageIndex=0;reasonFilter='';order=0
 for(const v of Object.values(views))Object.assign(v,{pageIndex:0,reasonFilter:'',order:0})
 $('drawer').close();notice('');window.scrollTo(0,0)
 poll()
}
$('restart').onclick=()=>confirm('Yeni bir canlı koşu başlatılsın mı?')&&start('all',s.id?'restart':'start')
$('pause').onclick=()=>send(s.paused?'resume':'pause')
$('stop').onclick=()=>confirm('Yalnız bu demo durdurulsun mu?')&&send('stop')
for(const id of ['allow','deny'])$(id).onclick=()=>s.pending?send('allow',{seq:s.pending.seq,allow:id==='allow'}):window.open('http://127.0.0.1:8780/','_blank','noopener')
$('settings').onclick=options;$('sources').onclick=()=>s&&sources()
$('close').onclick=()=>$('drawer').close();$('drawer').onclose=()=>opened=-1
$('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{notice('Tam ekran için F11 tuşunu kullanın.')}}
document.onfullscreenchange=()=>$('fullscreen').querySelector('span').textContent=document.fullscreenElement?'Çıkış':'Sunum'
elapsed();setInterval(elapsed,1000);poll()

document.addEventListener('change',e=>{
 if(e.target.id==='reason'){reasonFilter=e.target.value;pageIndex=0;showTab()}
})
document.addEventListener('click',e=>{
 switch(e.target.id){
  case 'sortTL':order=order===-1?1:-1;pageIndex=0;break
  case 'prevPage':pageIndex--;break
  case 'nextPage':pageIndex++;break
  default:return
 }
 showTab()
})


document.addEventListener('click',e=>{
 if(e.target.id!=='scaleSwitch')return
 const d=describeAmounts(s.transactions)
 if(!d)return
 statsScale=statsScale==='log'||statsScale==='auto'&&d.max/d.min>100?'linear':'log'
 showTab()
})

