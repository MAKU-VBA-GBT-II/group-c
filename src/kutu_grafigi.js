// Sunum panelindeki visuals.js dosyasından bağımsız çalışacak şekilde ayrıldı.
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '..')
const input = path.join(root, 'runs/20261223T222119276120Z-578e1de4/ajan2-t0.json')
const rows = JSON.parse(fs.readFileSync(input, 'utf8')).islemler
const pal=['#0D9488','#38BDF8','#A78BFA','#FB923C','#FB7185']
const safe=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const num=(v,n=0)=>v==null?'—':Number(v).toLocaleString('tr-TR',{minimumFractionDigits:n,maximumFractionDigits:n})
const paper=(heading,body,cls='')=>'<section class="panel '+cls+'"><h3>'+safe(heading)+'</h3>'+body+'</section>'
const tl=r=>r.tutar_try.deger
const money=v=>v==null?'—':num(v,2)+' TL'
const chartNote=text=>'<p class="statNote">'+safe(text)+'</p>'
const axisVal=x=>x.toLocaleString('tr-TR',{maximumSignificantDigits:3,notation:'compact'})
const ticks=[0,.25,.5,.75,1]
const svgText=(x,y,str,anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'">'+safe(str)+'</text>'
const gridLine=(x,y,u,v)=>'<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="#dce5f3"/>'
const point=(x,y,color,title)=>'<circle cx="'+x+'" cy="'+y+'" r="3.5" fill="'+color+'"><title>'+safe(title)+'</title></circle>'
const chartSVG=(h,content)=>'<svg class="statSVG" viewBox="0 0 560 '+h+'">'+content+'</svg>'

function describeAmounts(rows){
 const sorted=rows.map(tl).sort((a,b)=>a-b),n=sorted.length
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
  min:sorted[0],max:sorted.at(-1),q1,median,q3,iqr,low:inside[0],high:inside.at(-1),outside}
}
function amountScale(min,max,log){
 const f=log?Math.log10:x=>x,a=f(min),span=f(max)-a
 return {at:x=>span?(f(x)-a)/span:.5,value:p=>log?10**(a+p*span):a+p*span,
  label:log?'TL · log₁₀':'TL · doğrusal'}
}

function boxPlot(label, d) {
 const scale=amountScale(d.min,d.max,true)
 const axis=y=>ticks.map(t=>svgText(70+460*t,y,axisVal(scale.value(t)))).join('')
 const x=v=>70+460*scale.at(v)
 const box=chartSVG(145,gridLine(70,100,530,100)+axis(119)+svgText(300,141,scale.label)+
  '<path stroke="#655acb" stroke-width="2" d="M'+x(d.low)+' 34v42m0-21H'+x(d.high)+'m0-21v42"/>'+
  '<rect x="'+x(d.q1)+'" y="27" width="'+(x(d.q3)-x(d.q1))+'" height="56" fill="#c6b9ff" stroke="#6752b9"><title>Q1 '+money(d.q1)+' · Q3 '+money(d.q3)+'</title></rect>'+
  '<path d="M'+x(d.median)+' 23v64" stroke="#4338ca" stroke-width="4"><title>Medyan '+money(d.median)+'</title></path>'+
  d.outside.map((r,i)=>point(x(tl(r)),40+(i%5)*8,pal[3],r.islem_id+' · '+money(tl(r)))).join(''))
 return paper(label+' · Kutu grafiği',box+'<div class="quartiles">'+[['Min',d.min],['Q1',d.q1],['Medyan',d.median],['Q3',d.q3],['Maks',d.max],['IQR',d.iqr]].map(([k,v])=>'<span>'+k+' <b>'+money(v)+'</b></span>').join('')+'</div>'+chartNote('Ortadaki %50, '+money(d.q1)+' ile '+money(d.q3)+' arasında. Turuncu noktalar '+d.outside.length+' istatistiksel aykırı kaydı gösterir.'))
}

const d = describeAmounts(rows)
const html = `<!doctype html><html lang="tr"><meta charset="utf-8">
<title>Tüm işlemler · Kutu grafiği</title>
<style>
body{background:#f4f6fc;color:#192d51;font:16px Arial,sans-serif;margin:14px}
.panel{max-width:876px;margin:auto;padding:14px;background:white;border:1px solid #dae4f7;border-radius:24px}
h3{margin:4px 0 12px}.statSVG{display:block;width:100%;fill:#435a83;font-size:13px}
.quartiles{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
span{background:#f4f6fc;border-radius:9px;padding:10px;font-size:14px}
b{display:block;margin-top:5px}.statNote{border-top:1px solid #dae4f7;padding-top:15px;margin-bottom:0;color:#435a83}
</style><body>` + boxPlot('Tüm işlemler', d) + '</body></html>'
fs.writeFileSync(path.join(root, 'visuals/kutu-grafigi.html'), html)
console.log(rows.length, money(d.low), money(d.high), money(d.mean))
console.log(d.outside.map(r => r.islem_id).join(', '))
