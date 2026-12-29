const $=id=>document.getElementById(id)
const fmt=(n,d=2)=>n.toLocaleString('tr-TR',{minimumFractionDigits:d,maximumFractionDigits:d})
const steps=[['Kur toplama','5 TCMB bülteni • 10 alış kuru'],['İşlem analizi','500 işlem • USD ve EUR ayrı eşikler'],['Tam CSV denetimi','485 uyumlu • 15 açıklanamayan işlem']]
const summary='Mistral Vibe · Üç ajan ilk turda onay aldı. Kayıtlı akış hızlandırılmış olarak oynatılır.'
function init({data,rows,rates}){
 $('status').textContent=summary
 $('steps').innerHTML=steps.map(([title,detail],i)=>`<article><b>AJAN 0${i+1}</b><h2>${title}</h2><p>${detail}</p></article>`).join('')
 $('play').disabled=false
 $('play').onclick=async()=>{
   $('play').disabled=true
   const cards=[...$('steps').children]
   for(const [i,card] of cards.entries()){
     card.classList.add('active')
     $('status').textContent='Kayıt oynatılıyor · '+steps[i].join(' — ')
     await new Promise(resolve=>setTimeout(resolve,2100))
     card.classList.remove('active')
   }
   $('status').textContent=summary
   $('play').disabled=false
 }
 $('compare').innerHTML=Object.entries(data).map(([name,d])=>`<article><div class="line"><h2>${name}</h2><em>Onaylandı</em></div><strong>${fmt(d.seconds)} sn</strong><p>${d.permissions} tek seferlik izin · 15 açıklanamayan işlem</p><a href="https://github.com/MAKU-VBA-GBT-II/group-c/blob/493604d9099472287ee57de3664c9f070bbdc088/runs/${d.sid}/oturum.jsonl">Oturum kaydı ↗</a></article>`).join('')
 let model=[]
 function table(){
   const q=$('query').value.toUpperCase().trim(), f=$('filter').value
   const visible=model.filter(r=>(!$('code').value||r.code===$('code').value)&&(r.id.includes(q)||r.client.includes(q))&&(!f||(f==='diff'?r.changed:r.flag===(f==='yes'))))
   $('total').textContent=visible.length+' işlem'
   $('list').innerHTML=visible.map(r=>`<tr><td>${r.id}</td><td>${r.client}</td><td>${r.code}</td><td>${fmt(r.amount)}</td><td>${r.n}</td><td>${r.n>=3?fmt(r.median,3):'—'}</td><td>${fmt(r.limit,5).replace(/0{1,3}$/,'')}</td><td class="${r.flag?'flag':''}">${r.flag?'İnceleme':'Uyumlu'}${r.changed?' • değişti':''}</td></tr>`).join('')||'<tr><td colspan="8">Bu filtrelerle eşleşen işlem yok.</td></tr>'
 }
 function compute(){
   const fixed={USD:+$('u').value,EUR:+$('e').value},factor=+$('factor').value
   const original=fixed.USD===20981.53&&fixed.EUR===22103.2&&factor===3
   model=rows.map(([id,client,code,amount,n,median,recorded])=>{
     const units=Math.max(Math.round(fixed[code]*100)*1000,n>=3?Math.round(median*1000)*Math.round(factor*100):0)
     const flag=Math.round(amount*100)*1000>=units
     return {id,client,code,amount,n,median,limit:units/100000,flag,changed:flag!==recorded}
   }).sort((a,b)=>b.changed-a.changed||b.flag-a.flag)
   const count=model.filter(r=>r.flag).length
   $('mode').textContent=original?'Kayıtlı eşikler':'Deneme'
   $('count').textContent=count+' / '+model.length
   $('bar').style.width=(100-count/5)+'%'
   $('result').textContent=(500-count)+' uyumlu · %'+fmt(count/5,1)+' inceleme'
   $('delta').textContent=model.filter(r=>r.changed).length+' karar değişti'
   for(const code of ['USD','EUR']){
     const group=model.filter(r=>r.code===code),points=rates[code],values=points.map(p=>p[1])
     const min=Math.min(...values),span=Math.max(...values)-min||1
     const coords=values.map((v,i)=>[10+i*70,62-(v-min)*52/span])
     const change=100*(values[4]/values[3]-1)
     $(code.toLowerCase()).innerHTML=`<article><div class="line"><h2>${code} / TRY</h2><small>${group.length} işlem · ${group.filter(r=>r.flag).length} inceleme</small></div><div class="line"><strong>${fmt(values[4],4)}</strong><em>${change>0?'+':''}%${fmt(change,4)}</em></div><svg viewBox="0 0 300 72" role="img" aria-label="TCMB alış kuru son beş bülten"><polyline fill="none" stroke="${code==='USD'?'#11956d':'#4779bd'}" stroke-width="3" points="${coords.join(' ')}"/>${coords.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="4" fill="#183c35"><title>${points[i][0]} · ${fmt(values[i],4)}</title></circle>`).join('')}</svg><small>TCMB alış · 22–28 Aralık · %2 sinyal eşiği</small></article>`
   }
   table()
 }
 $('scenario').onsubmit=e=>{e.preventDefault();compute()}
 $('reset').onclick=()=>{$('scenario').reset();for(const id of ['query','code','filter'])$(id).value='';compute()}
 for(const id of ['query','code','filter'])$(id).oninput=table
 compute()
}
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
fetch('/snapshot.json').then(r=>r.json()).then(init).catch(e=>{$('status').textContent='Kayıt yüklenemedi.';console.error(e)})
