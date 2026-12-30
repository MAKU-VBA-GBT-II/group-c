(()=>{
el('arac').onchange=()=>profilSecimi();
const flow=document.querySelector('.pipeline');
el('ozet').insertBefore(flow,el('simLog'));
flow.querySelector('[href="#araclar"]').href='#kayit';
let rec,idx,timer,s,url,lines,mode;
const labels={ajan1:'TCMB kurlarını oku',ajan2:'505 işlemi analiz et',ajan3:'Hesapları bağımsız doğrula'};
const name=e=>'Ajan '+e.ajan.slice(-1);
function show(msg){
 const active=s.calisiyor, done=s.cikis===0;
 guncelle(s);
 rozet('bagli','Kayıtlı simülasyon','ok');
 yaz('aktifArac',s.oturum?'Codex':'—');
 yaz('coreStep',active?'Kayıt oynatılıyor':s.oturum?'Oturum kapandı':'Hazır');
 el('oynat').disabled=el('geriOynat').disabled=el('atla').disabled=active;
 el('bitir').disabled=!active;
 el('soru').hidden=!s.izin;
 el('sonLink').hidden=!done;
 yaz('simNot',s.oturum?(mode?'22 Aralık · ':'23 Aralık · ')+msg:msg);
 yaz('simLog',lines.slice(-4).join('\n')||'› Görev bekleniyor');
 el('oturum').hidden=!done;
 if(done){
  const report=rec.files[mode?'rapor-t1.json':'rapor-t0.json'];
  url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
  el('raporIndir').href=url;
  el('oturum').href='https://github.com/MAKU-VBA-GBT-II/group-c/blob/3460b2d/runs/'+rec.id+'/oturum.jsonl';
  el('oturum').removeAttribute('download');yaz('oturum','GitHub kaydı');
 }
}
function reset(m,go){
 clearTimeout(timer);if(url)URL.revokeObjectURL(url);
 mode=m;rec=senaryolar[m];idx=0;lines=[];onceki='';izImza='';akisGecmisi=null;
 s={oturum:go?rec.id:null,tamDenetim:true,calisiyor:go,cikis:null,izin:null,mesajlar:[],izler:[],olaylar:[],dosyalar:{},sure:0,sayac:{toplam:+go,tamam:0,hata:0},ayar:{arac:'codex'}};
 show(go?'Oturum hazırlanıyor…':'Normal akışı başlatın veya iki turlu geri gönderme örneğini seçin.');
}
function step(skip=false){
 while(idx<rec.iz.length){
  const e=rec.iz[idx++],k=e.olay;
  s.izler.push(e);
  s.sure=Math.round((Date.parse(e.zaman)-Date.parse(rec.iz[0].zaman))/1000);
  if(['ajan_basladi','ara_dosya','red_zarfi','zincir_bitti'].includes(k))s.olaylar.push(e);
  let msg='',ms=950;
  if(k==='zincir_basladi')msg='Çekirdek görevi aldı';
  if(k==='ajan_basladi')msg=name(e)+' · Tur '+e.tur+' · '+labels[e.ajan];
  if(k==='izin_istegi'&&!skip){
    s.izin={...e,sira:idx,oturum:rec.id,secenekler:['allow_once','reject_once']};
    yaz('soruMetin',name(e)+' · '+labels[e.ajan]+'. Devam edilsin mi?');
    lines.push('› '+name(e)+' izin bekliyor');
    show('İzin bekleniyor · Tur '+e.tur);return;
  }
  if(k==='izin_karari')msg=name(e)+' · İzin verildi';
  if(k==='kontrollu_denetim_girdisi')msg='Test için ilk işlemin kararı değiştirildi';
  if(k==='ara_dosya'){
    const file=e.yol.split('/').pop();s.dosyalar[file]=rec.files[file];
    msg=name(e)+' → '+file;
  }
  if(k==='red_zarfi'){msg='Ajan 3 → Ajan 2 · '+e.gerekce;ms=3500}
  if(k==='zincir_bitti'){
   s.calisiyor=false;s.cikis=0;s.sayac.tamam=1;
   lines.push('✓ Tur '+e.tur+' · Nihai rapor onaylandı');
   show('505 işlem doğrulandı · '+(mode?'Düzeltme sonrası onay':'İlk turda onay'));return;
  }
  if(!msg)continue;
  lines.push('› '+msg);
  if(!skip){show(msg);timer=setTimeout(step,ms);return}
 }
}
function stop(reason){
 clearTimeout(timer);s.izin=null;s.calisiyor=false;s.iptal=true;s.cikis=1;s.sayac.iptal=1;
 lines.push('■ '+reason);show(reason+' Yeni bir görev başlatabilirsiniz.');
}
el('oynat').onclick=()=>{reset(0,true);step()};
el('geriOynat').onclick=()=>{reset(1,true);step()};
el('atla').onclick=()=>{reset(0,true);step(true)};
el('kabul').onclick=()=>{if(s.izin){s.izin=null;step()}};
el('reddet').onclick=()=>stop('İzin reddedildi. Akış durdu.');
el('bitir').onclick=()=>stop('Simülasyon durduruldu.');
reset(0,false);
})();
