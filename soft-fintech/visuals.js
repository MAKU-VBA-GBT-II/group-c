'use strict'
const $=id=>document.getElementById(id)
const roles=['ajan1','ajan2','ajan3'],titles=['Piyasa verisi','İşlem analizi','Bağımsız denetim']
const profile={codex:'Codex',vibe:'Mistral Vibe',claude:'Claude Code'}
const pal=['#42C993','#70C9F5','#B9A6F7','#EF7777','#EF7777']
const tz={timeZone:'Europe/Istanbul'}
const safe=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const date=t=>t?new Date(t*1000).toLocaleDateString('tr-TR',tz):'—'
const clock=t=>t?new Date(t*1000).toLocaleTimeString('tr-TR',tz):'—'
const stamp=t=>t?date(t)+' '+clock(t):'—'
const num=(v,n=0)=>v==null?'—':Number(v).toLocaleString('tr-TR',{minimumFractionDigits:n,maximumFractionDigits:n})
const sec=v=>v==null?'—':num(Math.max(0,v),1)+' sn'
const role=r=>roles.includes(r)?'Ajan '+r.at(-1):'Çekirdek'
const empty=(t='Veri bekleniyor')=>'<span class="empty">'+safe(t)+'</span>'
const key=(label,value)=>'<div class="kv"><span>'+safe(label)+'</span><b>'+safe(value??'—')+'</b></div>'
const paper=(heading,body,cls='')=>'<section class="panel '+cls+'"><h3>'+safe(heading)+'</h3>'+body+'</section>'
const decision={piyasa_ile_uyumlu:'Uyumlu',inceleme_gerekli:'İnceleme gerekli',yetersiz_veri:'Yetersiz veri',aciklanamayan_islem:'Denetimde açıklama doğrulanamadı'}
const meaning={onay:'Onaylandı',tekil:'Tekil görev bitti',hata:'Hata',iptal:'İptal',tur_siniri:'Tur sınırı',red:'Reddedildi','Sonuç yok':'Kısmi kayıt'}
const mark=v=>meaning[v]||v||'Bekliyor'
const tables=(cols,rows)=>'<div class="table"><table><thead><tr>'+cols.map(c=>'<th>'+safe(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+safe(x??'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const seconds=(s,a)=>a.start==null?null:(a.finish??s.now)-a.start
function times(s){
 const max=Math.max(...s.agents.map(a=>seconds(s,a)??0),...s.agents.map(a=>a.latency||0))
 if(max<=0)return empty()
 return '<div class="bars">'+s.agents.map((a,i)=>{
 const total=seconds(s,a)
 return '<div class="barline timing" title="'+safe(total)+' sn / '+safe(a.latency)+' sn"><span>A'+(i+1)+'</span><div>'+[total,a.latency].map((v,j)=>'<i><b style="background:'+pal[j]+';width:'+100*(v||0)/max+'%"></b></i>').join('')+'</div><strong>'+sec(total)+' / '+sec(a.latency)+'</strong></div>'
 }).join('')+'</div>'
}
function line(values,color=pal[0],labels=[]){
 if(values.length<2)return empty('Zaman serisi bekleniyor')
 const min=Math.min(...values),max=Math.max(...values)
 const points=values.map((v,i)=>[i*300/(values.length-1),max===min?31:57-51*(v-min)/(max-min)])
 return '<svg viewBox="0 0 300 62" preserveAspectRatio="none" class="trend" aria-label="Zaman serisi"><path d="M0 57H300M0 31H300M0 6H300" stroke="#395C4E" fill="none"/><polygon points="0,62 '+points.join(' ')+' 300,62" fill="'+color+'" opacity=".09"/><polyline fill="none" points="'+points.join(' ')+'" stroke="'+color+'" vector-effect="non-scaling-stroke" stroke-width="2" stroke-linejoin="round"/>'+points.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="2.5" fill="'+color+'"><title>'+safe((labels[i]||"")+values[i])+'</title></circle>').join('')+'</svg>'
}
function breakdown(data){
 if(!data.length)return empty()
 const total=data.reduce((n,x)=>n+x[1],0)
 if(!total)return empty()
 let offset=0
 const stops=data.map(([label,v,c])=>{const from=offset;offset+=100*v/total;return c+' '+from+'% '+offset+'%'}).join(',')
 return '<div class="ringwrap"><div class="ring" title="'+safe(data.map(([k,n])=>k+' · '+n).join(' / '))+'" style="background:conic-gradient('+stops+')"><b>'+num(total)+'</b></div><div>'+data.map(([label,v,c])=>'<div class="legend"><i style="background:'+c+'"></i>'+safe(label)+'<b>'+num(v)+'</b></div>').join('')+'</div></div>'
}
function risk(s){
 return breakdown(Object.entries(s.counts).map(([k,v])=>[decision[k]||k,v,k==='inceleme_gerekli'?pal[3]:k==='piyasa_ile_uyumlu'?pal[0]:pal[2]]))
}
function latestRates(s){
 const latest=new Map();for(const k of s.data.rates||[]){if(!latest.has(k.doviz_cinsi)||k.tarih>latest.get(k.doviz_cinsi).tarih)latest.set(k.doviz_cinsi,k)}
 return [...latest.values()].sort((a,b)=>b.doviz_cinsi.localeCompare(a.doviz_cinsi))
}
function rates(s){
 return latestRates(s).map(k=>'<div class="rate"><span>'+safe(k.doviz_cinsi)+'/TRY</span><strong>'+num(k.alis_kuru_try.deger,4)+'</strong></div>').join('')||empty('Bülten bekleniyor')
}
function archive(s){
 return Object.entries(s.summary.archive).map(([code,v],i)=>paper('TCMB arşivi · '+code+'/TRY',line(v.map(r=>r[1]),pal[i%3],v.map(r=>r[0]+' · '+code+'/TRY '))+'<div class="axis"><span>'+safe(v[0][0])+' · '+num(v[0][1],4)+'</span><span>'+safe(v.at(-1)[0])+' · '+num(v.at(-1)[1],4)+'</span></div>')).join('')
}
function summaryText(e){
 const i=roles.indexOf(e.ajan), agent=titles[i]||'Çekirdek'
 const labels={zincir_basladi:'Çekirdek yeni oturumu açtı',ajan_basladi:agent+' görevi atandı',baglanti:((profile[e.acp_araci]||profile[Object.keys(profile).find(k=>String(e.acp_araci||'').includes(k))])||'ACP')+' bağlantısı başlatıldı',initialize:'ACP bağlantısı kuruldu','session/new':'Ayrı ajan oturumu açıldı','session/prompt':agent+' isteği iletildi',izin_istegi:'Komut için izin bekleniyor',izin_karari:e.karar==='izin'?'Tek seferlik izin verildi':'Komut izni reddedildi',tool_call:'Araç çağrısı başladı',tool_call_update:e.durum==='completed'?'Araç işlemi tamamlandı':e.durum==='failed'?'Araç işlemi başarısız':'Araç durumu güncellendi',oturum_bitti:e.neden==='end_turn'?'Ajan yanıtı tamamlandı':'Ajan oturumu sonlandı',adaptor_kapandi:'ACP bağlantısı kapandı',ara_dosya:e.yol?.includes('/rapor-')?'Nihai rapor kaydedildi':'Çekirdek '+['piyasa verisini','analiz çıktısını','denetim kararını'][i]+' aldı',piyasa_kaynagi:'TCMB bülten kaynağı kaydedildi',sentetik_demo_banka:'SAML-D tutarları TL’ye çevrildi',red_zarfi:'Girdi '+role(e.hedef_ajan)+' için geri gönderildi',referans_kur_eslesmeleri:num(e.adet)+' kur eşleşmesi kaydedildi',zincir_bitti:'Koşu sona erdi · '+mark(e.durum),baglanti_hatasi:'Bağlantı kurulamadı veya kesildi',acp_zaman_asimi:'Bağlantı zaman aşımına uğradı',bekletildi:'Görev bekletiliyor',devam:'Göreve devam edildi'}
 return labels[e.olay]||'Çekirdek olayı kaydedildi'
}
function timeline(events,compact=false){
 const list=events.filter(e=>!compact||!['tool_call_update','adaptor_kapandi','tool_call'].includes(e.olay))
 if(compact)list.reverse()
 return list.length?list.map(e=>'<div class="event"><time>'+clock(Date.parse(e.zaman)/1000)+'</time><span class="who c'+roles.indexOf(e.ajan)+'">'+role(e.ajan)+'</span><span>'+safe(summaryText(e))+'</span></div>').join(''):empty('Olay bekleniyor')
}
function totals(s){
 const z=s.summary
 const success=z.tasks.filter(t=>t.result==='başarılı').length
 const failed=z.tasks.filter(t=>['hata','red','tur_siniri'].includes(t.result)).length
 return {success,failed}
}
function outcome(s){
 const z=s.summary, a=z.audit, n=z.amounts?.n
 const notes=[]
 if(s.demo)return safe('Sunum için yeniden hesaplanan örnek: 500 sentetik işlem, 433 uyumlu, 67 inceleme. Tarihsel TL eşiği uygulanmıştır. Bu örnek gerçek ACP veya bağımsız denetim kanıtı değildir.')
 if(z.valid)notes.push('Ajan 1’in '+latestRates(s)[0].tarih+' tarihli TCMB kaynakları bülten adresi ve tarih ile eşleşti.')
 if(n)notes.push('Ajan 2 analizinde '+num(n)+' işlem yer aldı.'+(s.counts.inceleme_gerekli?' '+num(s.counts.inceleme_gerekli)+' işlem inceleme gerektiriyor. Bu işaret tek başına suç tespiti değildir.':''))
 if(a.count)notes.push('Ajan 3 raporunda '+num(a.count)+' hesaplama denetimi ve '+num(a.thresholds)+' eşik kaydı bulunuyor.')
 if(s.data.ajan3?.gerekce)notes.push(s.data.ajan3.gerekce)
 notes.push(z.complete?'Çekirdek girdi ve çıktı kayıtlarını eşleştirdi, denetim onayıyla zinciri kapattı.':z.status==='tekil'?'Tekil rol işlemi tamamlandı. Tam zincir onayı yok.':'Tam zincir onayı yok. Bu rapor yalnızca kaydedilmiş aşamaları içerir.')
 return safe(notes.join(' '))
}
function report(s,print=false){
 const z=s.summary,d=s.data,a=z.audit,b=z.amounts,tot=totals(s)
 const note=z.finished&&!z.closed&&!z.complete?'Son kayıt':'Bitiş'
 const parts='<div class="brand"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 68 42" width="56"><rect width="68" height="42" rx="12" fill="#42C993"/><path fill="none" stroke="#102D24" stroke-linejoin="round" stroke-linecap="round" stroke-width="3.6" d="M7 12l8 18 8-18m5 0v18h8a4.6 4.6 0 000-9h-8 7a4.5 4.5 0 000-9zM45 30l8-18 8 18"/><path stroke="#102D24" stroke-width="3" d="M48 25h10"/></svg><div>VBA Bankacılık<small>Multi-Agent Banking Intelligence</small></div></div><div class="reporthead"><div><small>'+safe(s.session)+(s.demo?' · Örnek oturum':'')+'</small><h1>'+(z.complete?'Denetim tamamlandı':z.status==='tekil'?'Tekil görev raporu':z.finished?'Kısmi sonuç raporu':'Devam eden koşu')+'</h1></div><b>'+safe(mark(z.status))+'</b></div>'+
 ledger(s,true,print)+'<div class="reportgrid">'+paper('Oturum özeti',key('Başlangıç · TSİ',stamp(z.start))+key(note+' · TSİ',z.stop?stamp(z.stop):'Devam ediyor')+key('Geçen süre',sec((z.stop||s.now)-z.start))+key('Bağlanan profiller',[...new Set(s.events.filter(e=>e.olay==='initialize').map(e=>(profile[e.acp_araci]||profile[Object.keys(profile).find(k=>String(e.acp_araci||'').includes(k))])))].join(', ')||'—'))+
 paper('Görev sonuçları',key('Başarılı görev',tot.success||'—')+key('Başarısız görev',tot.failed||'—')+key('Geri gönderme',s.events.filter(e=>e.olay==='red_zarfi').length||'—')+key('Aktarım',z.transfers.length||'—'))+'</div>'+
 '<h2>Finansal bulgular</h2><div class="reportgrid">'+paper('TCMB · Alış kurları',rates(s)+key('Yayın · TSİ',d.rates?.length?stamp(Date.parse(latestRates(s)[0].alis_kuru_try.uretim_zamani)/1000):'—')+key('Çıktı kaydı',stamp(z.ratesAt))+key('Kaynak ve tarih',z.valid?(s.demo?'Doğrulandı (demo)':'Doğrulandı'):z.ratesAt?'Eşleşmedi':'—'))+
 paper('Analiz edilen tutarlar',b?key('İşlem',num(b.n))+key('Ortalama',num(b.mean,2)+' TL')+key('Medyan',num(b.median,2)+' TL'):empty())+
 '</div>'+
 '<h2>Ajan sonuçları</h2><div class="reportgrid">'+s.agents.map((r,i)=>paper(role(r.role)+' · '+titles[i],key('Durum',r.status)+key('Bağlantı',profile[r.used])+key('Girdi',r.input?.split('/').pop()||(i===0&&r.start?'TCMB':'—'))+key('Çıktı',r.output?.split('/').pop())+key('Çalışma / yanıt',sec(seconds(s,r))+' / '+sec(r.latency))+key('Araç çağrısı',r.calls)+key('Hata',r.error))).join('')+
 paper('Bağımsız denetim',key('Karar',d.ajan3?mark(d.ajan3.durum):'—')+key('Eşik kontrolleri',a.thresholds||'—')+key('Müşteri geçmişi kayıtları',a.histories||'—')+Object.entries(a.tags).map(([k,v])=>key(decision[k]||k,v)).join('')+key('Denetim sınırları',d.rapor?.hesaplama_sinirlari?.join(' · ')||(d.rapor?.hesaplama_sinirlari?'Bildirilmedi':'—')))+'</div>'+
 paper('Son değerlendirme','<p>'+outcome(s)+'</p>'+s.errors.map(e=>'<p class="error">'+safe(e)+'</p>').join('')+s.events.filter(e=>e.olay==='red_zarfi').map(e=>key('Geri gönderme · '+role(e.hedef_ajan),e.sorunlu_alanlar?.join(', '))).join(''))+
 '<h2>Kronolojik akış</h2>'+paper('Oturum olayları',timeline(s.events))
 return '<div class="report">'+parts+'</div>'
}

let reasonFilter='', order=0, pageIndex=0
const review=r=>r.analiz_sonucu==='inceleme_gerekli'
const tl=r=>r.tutar_try.deger
const money=v=>v==null?'—':num(v,2)+' TL'
const hasTL=r=>typeof tl(r)==='number'&&Number.isFinite(tl(r))
const volume=rows=>money(rows.filter(hasTL).reduce((n,r)=>n+Math.round(tl(r)*100),0)/100)
const verdict=k=>safe(decision[k]||k||'—')
function preview(s){
 const rows=s.transactions
 if(!rows.length)return '<small>İşlem analizi bekleniyor</small>'
 return '<button data-tab="bank">'+rows.length+' kayıt · Toplu çıktı ›</button>'+rows.slice(0,2).map(r=>
 '<div class="row" title="'+safe(r.gerekce||'Gerekçe kaydı yok')+'"><b>'+safe(r.islem_id)+'</b><small>'+num(r.original,2)+' '+safe(r.doviz_cinsi)+'</small> '+money(tl(r))+' <span class="'+(review(r)?'amber':'')+'">'+verdict(r.analiz_sonucu)+'</span></div>').join('')
}
const auditScope='<p class="scope"><b>Denetimin kapsamı</b> · Raporun onaylanması her işlemin uyumlu bulunduğu anlamına gelmez. İşlem bazındaki kararlar aşağıda ayrı gösterilir.</p>'
function explanation(r){
 const amount=tl(r),max=Math.max(amount,Number(r.limit))
 const bar=(label,value,color)=>'<div class="proofbar" title="'+label+' · '+money(value)+'"><span>'+label+'</span><i><b style="width:'+(max>0?100*value/max:0)+'%;background:'+color+'"></b></i><strong>'+money(value)+'</strong></div>'
 const comparison=r.limit==null||!hasTL(r)?key('Uygulanan eşik','Kayıt yok'):
   bar('İşlem',amount,review(r)?'#EF7777':'#D4B775')+bar('Eşik',r.limit,'#42C993')+
   key('Tutar − eşik',money(amount)+' − '+money(r.limit)+' = '+money(r.diff))+
   key('Eşik aşımı',money(r.over)+' · '+(r.pct==null?'Oran hesaplanamadı':'%'+num(r.pct,2)))
 return '<div class="evidence"><section><h4>01　Tutar ve kontrol</h4>'+
 key('İşlem zamanı',r.islem_zamani)+key('Orijinal tutar',num(r.original,2)+' '+r.doviz_cinsi)+
 key('TCMB alış · TL',num(r.referans_kur?.deger,4))+comparison+
 key('Önceki işlem sayısı',r.previous)+key('Geçmiş medyanı',money(r.median))+
 (r.median!=null?key('Medyan karşılaştırması',money(amount)+' / '+money(r.median)+(Number(r.median)>0?' = '+num(amount/r.median,2)+' kat':'')):'')+
 (r.factor!=null?key('Medyan × çarpan',money(r.median)+' × '+num(r.factor,2)):'')+
 key('Sabit eşik · TL karşılığı',money(r.fixed))+(r.nativeThreshold!=null?key('Asıl döviz eşiği',num(r.nativeThreshold,2)+' '+r.doviz_cinsi):'')+'</section><section><h4>02　Kararın dayanağı</h4>'+
 key('Ajan 2 · Analiz',r.gerekce||'Gerekçe kaydı yok')+
 key('Piyasa sinyalleri',r.signals)+key('Önceki kur',num(r.prior,4))+key('Kur kontrolü',r.change)+
 key('Ajan 3 · Denetim',r.denetim_gerekcesi||'Gerekçe kaydı yok')+
 key('Eksik bilgiler',r.missing)+'<p class="finding"><b>Nihai değerlendirme</b> · '+safe(r.final)+'</p></section></div>'
}
function ledger(s,only,print){
 const rows=s.transactions,z=s.summary
 if(!rows.length)return paper('İşlem analizi',empty(z.finished?'Bu oturumda işlem çıktısı yok':'Toplu çıktı bekleniyor'))
 const flag=rows.filter(review),ok=s.counts.piyasa_ile_uyumlu||0
 const share=n=>n+' · %'+num(n*100/rows.length,1)
 const tiles=[['Analiz edilen',num(rows.length)],['Uyumlu',share(ok)],['İnceleme',share(flag.length)],['İşlem hacmi',volume(rows)],['İnceleme hacmi',volume(flag)],['Denetim',mark(s.data.ajan3?.durum)],['Süre',sec((z.stop??s.now)-z.start)]]
 const summary='<div class="tiles">'+tiles.map(([k,v])=>'<div><small>'+k+'</small><b>'+safe(v)+'</b></div>').join('')+'</div>'
 const list=only?flag:rows
 let selected=reasonFilter?list.filter(r=>r.control===reasonFilter):list.slice()
 if(order)selected.sort((a,b)=>!hasTL(a)?1:!hasTL(b)?-1:order*(tl(a)-tl(b)))
 const last=Math.max(0,Math.ceil(selected.length/25)-1)
 pageIndex=Math.min(pageIndex,last)
 const tools=print?'':'<div class="row filters"><select aria-label="Kontrol gerekçesi" id="reason"><option value="">Tüm gerekçeler</option>'+[...new Set(list.map(r=>r.control))].map(k=>'<option '+(k===reasonFilter?'selected':'')+'>'+safe(k)+'</option>').join('')+'</select><button id="sortTL">Tutar '+(order===1?'↑':order?'↓':'↕')+'</button><button id="prevPage" '+(!pageIndex?'disabled':'')+'>‹</button>'+(pageIndex+1)+' / '+(last+1)+' · '+selected.length+' kayıt<button id="nextPage" '+(pageIndex===last?'disabled':'')+'>›</button></div>'
 const body=(print?selected:selected.slice(pageIndex*25,pageIndex*25+25)).map(r=>{
  const amount=num(r.original,2)+' '+safe(r.doviz_cinsi)
  if(print)return '<article class="record"><b>'+safe(r.islem_id)+' · '+amount+' · '+money(tl(r))+' · '+verdict(r.analiz_sonucu)+' / '+verdict(r.denetim_etiketi)+'</b>'+explanation(r)+'</article>'
  return '<details><summary class="entry"><b>'+safe(r.islem_id)+'</b><span>'+amount+'</span><span>'+money(tl(r))+'</span><span>'+money(r.limit)+'</span><span class="'+(review(r)?'amber':'')+'">'+verdict(r.analiz_sonucu)+'</span><span>'+verdict(r.denetim_etiketi)+'</span><span>'+safe(r.gerekce||'Gerekçe kaydı yok')+'</span></summary>'+explanation(r)+'</details>'
 }).join('')
 const head='<div class="entry"><b>İşlem ›</b><b>Döviz</b><b>Tutar</b><b>Eşik</b><b>Analiz</b><b>Denetim</b><b>Gerekçe</b></div>'
 return summary+(rows.some(r=>r.nativeThreshold!=null)?'<p class="scope">TL karşılıkları yalnızca rapor içindir; canlı eşik kararı özgün döviz cinsinde verilmiştir.</p>':'')+'<div class="durationStrip">'+s.agents.map((a,i)=>'<div class="c'+i+'">'+safe(titles[i])+' <b>'+sec(seconds(s,a))+'</b></div>').join('')+'</div>'+auditScope+paper(only?'İnceleme gerektiren işlemler':'İşlem analizi · Toplu çıktı',list.length?(print?body:tools+'<div class="entries">'+head+body+'</div>'):'İnceleme kaydı yok','ledger')+bankingCharts(rows,flag,print)
}


let statsScale='auto'
function describeAmounts(rows){
 rows=rows.filter(hasTL);if(!rows.length)return null
 const sorted=rows.map(tl).sort((a,b)=>a-b),n=sorted.length
 const span=sorted.at(-1)-sorted[0],bins=Array(12).fill(0)
 for(const value of sorted)bins[span?Math.min(11,Math.floor((value-sorted[0])/span*12)):0]++
 const q=p=>{
  const i=(n-1)*p,k=Math.floor(i)
  return sorted[k]+(i-k)*(sorted[Math.ceil(i)]-sorted[k])
 }
 const avg=f=>sorted.reduce((sum,x)=>sum+f(x),0)/n
 const mean=avg(x=>x),variance=avg(x=>(x-mean)**2),sd=Math.sqrt(variance)
 const q1=q(.25),median=q(.5),q3=q(.75),iqr=q3-q1
 const out=x=>x<q1-1.5*iqr||x>q3+1.5*iqr
 const inside=sorted.filter(x=>!out(x)),outside=rows.filter(r=>out(tl(r)))
 return {n,mean,variance,sd,skew:sd?avg(x=>((x-mean)/sd)**3):null,
  min:sorted[0],max:sorted.at(-1),q1,median,q3,iqr,low:inside[0],high:inside.at(-1),outside,bins}
}
const statFields=[['n','İşlem','adet'],['mean','Ortalama','TL'],['median','Medyan','TL'],['sd','Standart sapma','TL'],['variance','Varyans','TL²'],['min','Minimum','TL'],['max','Maksimum','TL'],['skew','Çarpıklık',''],['q1','Q1','TL'],['q3','Q3','TL'],['iqr','Çeyrekler açıklığı','TL'],['outside','İstatistiksel aykırı','adet']]
const statValue=(d,k)=>k==='outside'?d.outside.length:d[k]
const splitBy=(rows,k)=>Array.from(new Set(rows.map(r=>r[k])),v=>[v,rows.filter(r=>r[k]===v)])
const chartNote=text=>'<p class="statNote">'+safe(text)+'</p>'
const axisVal=x=>x.toLocaleString('tr-TR',{maximumSignificantDigits:3,notation:'compact'})
const amountBins=d=>d.low===d.high?[d.n]:d.bins
function histogram(d,code){
 const counts=amountBins(d),peak=Math.max(...counts,1),span=d.high-d.low
 const edge=i=>d.low+span*i/counts.length
 const bars=counts.map((n,i)=>{
  const range=num(edge(i),2)+' – '+num(edge(i+1),2)+' '+code
  const x=78+i*37.5,height=145*n/peak,y=190-height
  return '<rect class="histbar" x="'+x+'" y="'+y+'" width="30" height="'+height+'" rx="3" fill="#70C9F5"><title>'+safe(range+' · '+n+' işlem')+'</title></rect>'+svgText(x+15,Math.max(26,y-5),n)
 }).join('')
 return '<div class="histogram">'+chartSVG(245,
  [0,.5,1].map(t=>gridLine(74,190-145*t,530,190-145*t)+svgText(64,195-145*t,Math.round(peak*t),'end')).join('')+
  bars+counts.map((_,i)=>svgText(78+i*37.5+15,211,axisVal(edge(i)),'middle')).join('')+
  svgText(300,239,'Tutar aralığı ('+code+')'))+
  '<small>Sütun yüksekliği işlem sayısını gösterir. Üzerine gelerek tutar aralığını görebilirsin.</small></div>'
}
const ticks=[0,.25,.5,.75,1]
const svgText=(x,y,str,anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'">'+safe(str)+'</text>'
const gridLine=(x,y,u,v)=>'<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="#395C4E"/>'
const point=(x,y,color,title)=>'<circle cx="'+x+'" cy="'+y+'" r="3.5" fill="'+color+'"><title>'+safe(title)+'</title></circle>'
const chartSVG=(h,content)=>'<svg class="statSVG" viewBox="0 0 560 '+h+'">'+content+'</svg>'
function amountScale(min,max,log){
 const f=log?Math.log10:x=>x,a=f(min),span=f(max)-a
 return {at:x=>span?(f(x)-a)/span:.5,value:p=>log?10**(a+p*span):a+p*span,
  label:log?'TL tutarı · logaritmik ölçek':'TL tutarı · doğrusal ölçek'}
}
function boxPlot(d,log){
 const scale=amountScale(d.min,d.max,log)
 const axis=y=>ticks.map(t=>svgText(70+460*t,y,axisVal(scale.value(t)))).join('')
 const x=v=>70+460*scale.at(v)
 const box=chartSVG(145,gridLine(70,100,530,100)+axis(119)+svgText(300,141,scale.label)+
  '<path stroke="#B9A6F7" stroke-width="2" d="M'+x(d.low)+' 34v42m0-21H'+x(d.high)+'m0-21v42"/>'+
  '<rect x="'+x(d.q1)+'" y="27" width="'+(x(d.q3)-x(d.q1))+'" height="56" fill="#514B70" stroke="#B9A6F7"><title>Q1 '+money(d.q1)+' · Q3 '+money(d.q3)+'</title></rect>'+
  '<path d="M'+x(d.median)+' 23v64" stroke="#D4B775" stroke-width="4"><title>Medyan '+money(d.median)+'</title></path>'+
  d.outside.map((r,i)=>point(x(tl(r)),40+(i%5)*8,pal[3],r.islem_id+' · '+money(tl(r)))).join(''))
 return paper('Tüm işlemler · Kutu grafiği',box+'<div class="quartiles">'+[['Min',d.min],['Q1',d.q1],['Medyan',d.median],['Q3',d.q3],['Maks',d.max],['IQR',d.iqr]].map(([k,v])=>'<span>'+k+' <b>'+money(v)+'</b></span>').join('')+'</div>'+chartNote('Ortadaki %50, '+money(d.q1)+' ile '+money(d.q3)+' arasında. Mercan rengi noktalar '+d.outside.length+' istatistiksel aykırı kaydı gösterir.'))
}
function thresholdPlot(rows,log){
 const fixed=new Set(rows.map(r=>r.fixed)).size===1?rows[0]?.fixed:null
 const values=rows.flatMap(r=>r.limit==null?[tl(r)]:[tl(r),Number(r.limit)])
 if(fixed!=null)values.push(Number(fixed))
 const lo=Math.min(...values),hi=Math.max(...values)
 const scale=amountScale(log&&lo>0?lo:Math.min(0,lo),hi,log&&lo>0)
 const y=v=>235-scale.at(v)*190,x=i=>90+430*i/Math.max(1,rows.length-1)
 const checked=rows.filter(r=>r.limit!=null)
 let svg=ticks.map(t=>gridLine(90,235-190*t,520,235-190*t)+svgText(80,240-190*t,axisVal(scale.value(t)),'end')).join('')
 svg+=svgText(12,19,scale.label,'start')+svgText(300,282,'İşlem sırası')+
 [...new Set(ticks.map(t=>Math.round(t*(rows.length-1))))].map(i=>svgText(x(i),257,i+1)).join('')
 svg+=rows.map((r,i)=>{
  const tip=r.islem_id+' · '+money(tl(r))+' · Eşik '+money(r.limit)
  return (r.limit!=null?point(x(i),y(r.limit),pal[2],tip):'')+point(x(i),y(tl(r)),review(r)?pal[3]:pal[0],tip)
 }).join('')
 if(fixed!=null)svg+='<path d="M90 '+y(fixed)+'H520" stroke="#D4B775" stroke-width="2.5" stroke-dasharray="8 5" pointer-events="none"/>'+svgText(520,19,'- - - Sabit eşik · '+money(fixed),'end')
 return paper('İşlem tutarı ve eşik karşılaştırması',chartSVG(290,svg)+'<small style="color:#A3B8AE">● İşlem tutarı　● İncelemeye ayrılan işlem　● Uygulanan eşik</small>'+chartNote(checked.length?checked.length+' eşikli kaydın '+checked.filter(r=>tl(r)>=Number(r.limit)).length+' tanesi kendi eşiğine ulaştı veya aştı.':'Uygulanan eşik verisi bulunmuyor.'))
}


function bankingCharts(rows,flag,print=false){
 const missing=rows.filter(r=>!hasTL(r)).length
 rows=rows.filter(hasTL);flag=flag.filter(hasTL)
 if(!rows.length)return paper('İstatistiksel Veri Analizi',empty('TL karşılığı hesaplanamadı.'))
 const all=describeAmounts(rows)
 const log=all.min>0&&(statsScale==='log'||statsScale==='auto'&&all.max/all.min>100)
 const summary=statFields.map(([k,label,unit])=>'<div><small>'+label+'</small><b>'+num(statValue(all,k),unit==='adet'?0:k==='skew'?3:2)+' '+unit+'</b></div>').join('')
 return '<section class="statistics"><div class="row"><h2>İstatistiksel Veri Analizi</h2>'+
 (!print&&all.min>0?'<button id="scaleSwitch">Ölçek · '+(log?'Logaritmik → Doğrusal':'Doğrusal → Logaritmik')+'</button>':'')+'</div>'+
 '<div class="statCards">'+summary+'</div>'+
 chartNote((missing?missing+' işlemde kur eksik; yalnız hesaplanabilen TL karşılıkları dahil edildi. ':'Tüm işlemlerin TL karşılıkları kullanıldı. ')+' Varyans, standart sapma ve çarpıklık oturumun tamamı üzerinden hesaplandı. Çeyrekler doğrusal ara değerle bulundu. Q1 − 1,5 × IQR altı ve Q3 + 1,5 × IQR üstü istatistiksel aykırıdır. '+all.outside.length+' aykırı kaydın '+all.outside.filter(review).length+' tanesini Ajan 2 incelemeye aldı. İki ölçüt bağımsızdır.')+
 '<div class="statGrid">'+boxPlot(all,log)+thresholdPlot(rows,log)+'</div></section>'
}
function statSheets(rows){
 rows=rows.filter(hasTL);if(!rows.length)return {}
 const flag=rows.filter(review),groups=[describeAmounts(rows)]
 if(flag.length)groups.push(describeAmounts(flag))
 return {'İstatistikler':[['Ölçüm','Birim','Tüm işlemler',...(flag.length?['İnceleme']:[])],...statFields.map(([k,label,unit])=>[label,unit,...groups.map(d=>statValue(d,k))])],
 'İstatistiksel aykırılar':[['İşlem','Tutar TL','Ajan 2 kararı'],...groups[0].outside.map(r=>[r.islem_id,tl(r),r.analiz_sonucu])],
 'Döviz kararları':[['Döviz','Toplam','Karar','Adet','Pay (%)'],...splitBy(rows,'doviz_cinsi').flatMap(([code,list])=>splitBy(list,'analiz_sonucu').map(([k,a])=>[code,list.length,k,a.length,100*a.length/list.length]))],
 'En yüksek incelemeler':[['İşlem','Tutar TL'],...flag.sort((a,b)=>tl(b)-tl(a)).slice(0,10).map(r=>[r.islem_id,tl(r)])]}
}

