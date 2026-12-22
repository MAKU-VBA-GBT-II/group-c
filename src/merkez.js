const profilAd = {codex:"Codex", claude:"Claude Code", vibe:"Mistral Vibe"};
const roller = ["ajan1","ajan2","ajan3"];
const isler = ["TCMB bültenini al ve kaynakları doğrula", "Banka işlemlerini kurlarla eşleştir", "Hesapları yeniden denetle ve karar ver"];
const olayAd = {
  izin_zaman_asimi:"İzin süresi doldu",
  zincir_basladi:"Görev başladı", ajan_basladi:"Görev iletildi", beceri_okundu:"Beceri okundu",
  initialize:"ACP başlatıldı", "session/new":"Oturum açıldı", "session/prompt":"Görev gönderildi",
  tool_call:"Araç çağrısı", tool_call_update:"Araç sonucu", izin_istegi:"İzin talebi",
  izin_karari:"İzin kararı", ara_dosya:"Çıktı kaydedildi", red_zarfi:"Geri gönderme",
  oturum_bitti:"Ajan oturumu bitti", adaptor_kapandi:"Adaptör kapandı", adaptor_stderr:"Adaptör tanısı",
  acp_zaman_asimi:"Zaman aşımı", zincir_bitti:"Görev sonucu", sentetik_demo_banka:"Banka verisi",
  piyasa_kaynagi:"Piyasa kaynağı", referans_kur_eslesmeleri:"Kur eşleşmeleri",
  kontrollu_denetim_girdisi:"Kontrollü denetim girdisi"
};
const ikonlar={
 grid:"M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
 task:"M8 5H5v16h14V5h-3M9 3h6v4H9zM8 12l2 2 5-5M8 18h8",
 agent:"M5 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM12 3v4M8 12v2M16 12v2M9 17h6",
 plug:"M7 3v5m10-5v5M5 8h14v4a7 7 0 0 1-14 0ZM12 19v3",
 shield:"M12 2 3 6v5q0 7 9 11 9-4 9-11V6ZM8 12l3 3 5-6",
 terminal:"M3 5h18v14H3zM6 9l3 3-3 3m6 0h5",
 return:"M9 5 3 11l6 6M3 11h12a6 6 0 0 1 6 6v2",
 pulse:"M2 12h5l3-8 4 16 3-8h5",
 report:"M5 3h10l4 4v14H5zM14 3v6h5M8 13h8M8 17h6",
 bank:"M2 8 12 3l10 5ZM5 11v7m7-7v7m7-7v7M3 21h18",
 layers:"M2 7 12 2l10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5",
 check:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM8 12l3 3 5-6",
 warn:"M12 3 2 21h20ZM12 10v4m0 3v.2",
 expand:"M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6",
 bolt:"M14 2 4 14h7l-1 8 10-13h-7Z",play:"M6 3 21 12 6 21Z",
 user:"M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21a8 7 0 0 1 16 0",
 cpu:"M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3",
 chart:"M3 3v18h18M8 16v-4m5 4V6m5 10V9",
 globe:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2q-9 10 0 20 9-10 0-20",
 clock:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 7v5l3 2",
 flow:"M5 4v16m0-8h9m0-6v12m0-12h6m-6 12h6"
};
let sonDurum, izImza="", sonIzler=[], ciSonuclari={};
const saatTSI = v=>v?new Date(v).toLocaleTimeString("tr-TR",{timeZone:"Europe/Istanbul"}):"—";
const rolAdi = k=>roller.includes(k)?"Ajan "+k.slice(-1):"Çekirdek";
function yaz(id,v){const t=String(v); if(el(id).textContent!==t)el(id).textContent=t}
function ek(parent,tag,text,cls=""){
  const node=document.createElement(tag);node.className=cls;node.textContent=text;parent.append(node);return node;
}
function ikonlarEkle(){
  for(const n of document.querySelectorAll("[data-icon]")){
    if(n.querySelector("svg"))continue;
    const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg"),path=document.createElementNS(ns,"path");
    svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("aria-hidden","true");
    path.setAttribute("d",ikonlar[n.dataset.icon]);svg.append(path);n.prepend(svg);
  }
}
function profilSecimi(){
  for(const n of el("profiller").children) n.setAttribute("aria-pressed",String(n.dataset.key===el("arac").value));
}
function merkeziHazirla(){
  const ci=ek(el("sistem").querySelector(".section-head"),"button","GitHub CI kontrolü","secondary");
  ci.id="ciKontrol";
  const bilgi=ek(el("sistem"),"p","","caption");
  ci.onclick=async()=>{
    ci.disabled=true;
    bilgi.textContent="Sürümün GitHub Actions kaydı aranıyor…";
    ciSonuclari={};
    try{
      const cevap=await fetch("/api/ci",{method:"POST",headers:{"Content-Type":"application/json","X-Demo-Token":token},body:"{}"});
      if(!cevap.ok)throw Error();
      const kayit=await cevap.json();
      ciSonuclari=kayit.sonuclar||{};
      bilgi.textContent=kayit.sha?"Sürüm "+kayit.sha.slice(0,8)+" · ":"Bu sürüm için doğrulanmış sonuç alınamadı.";
      if(kayit.id){
        const a=ek(bilgi,"a","GitHub Actions kaydını aç");
        a.href="https://github.com/MAKU-VBA-GBT-II/group-c/actions/runs/"+kayit.id;
        a.target="_blank";a.rel="noopener";
      }
    }catch{bilgi.textContent="CI sonuçlarına ulaşılamadı."}
    finally{
      ci.disabled=false;
      if(sonDurum)testGoster(sonDurum,sonIzler);
    }
  };
  for(const [key,name] of Object.entries(profilAd)){
    const btn=ek(el("profiller"),"button","");
    btn.dataset.key=key;
    ek(btn,"strong",name);
    ek(btn,"small","Kontrol bekleniyor").id="profil-"+key;
    btn.onclick=()=>{el("arac").value=key;el("arac").onchange()};
  }
  for(const [i,id] of ["piyasa","analiz","denetim"].entries()){
    const d=ek(el(id),"details","","agentDetail");
    ek(d,"summary","Görev, beceriler ve araç izleri");
    ek(d,"div","","facts").id="kimlik"+i;
  }
  for(const [val,title] of Object.entries(olayAd)) el("olayFiltre").add(new Option(title,val));
  el("ajanFiltre").onchange=el("olayFiltre").onchange=terminalGoster;
  el("ornek").onclick=()=>{
    el("gorev").value=el("gorev").defaultValue;
    el("bes").click();
  };
  document.querySelectorAll(".sidebar nav a").forEach(a=>a.onclick=()=>{
    document.querySelectorAll(".sidebar nav a").forEach(n=>n.classList.toggle("selected",a===n));
  });
  profilSecimi();ikonlarEkle();
}
function izAciklama(o){
  const bilgiler=[o.beceri,o.komut||o.baslik,o.arac_turu,o.girdi,o.yol,o.kaynak,o.hedef_ajan,
    o.karar,o.gerekce,o.durum,o.neden,o.adaptor,o.acp_araci,o.rapor,o.metot,o.sorunlu_alanlar?.join(", ")];
  if(o.arac_cikis_kodu!=null)bilgiler.push("Çıkış "+o.arac_cikis_kodu);
  if(o.surec_cikis_kodu!=null)bilgiler.push("Çıkış "+o.surec_cikis_kodu);
  if(o.beklenen_cikti)bilgiler.push("Hedef "+o.beklenen_cikti);
  return bilgiler.filter(Boolean).join(" · ");
}
function terminalGoster(){
  const log=el("terminal"), altta=log.scrollHeight-log.scrollTop-log.clientHeight<50;
  const rol=el("ajanFiltre").value,tip=el("olayFiltre").value;
  const fragment=document.createDocumentFragment();
  for(const o of sonIzler){
    if((rol && rol!==(o.ajan||"cekirdek"))||(tip && tip!==o.olay))continue;
    const li=ek(fragment,"div","","line");
    ek(li,"time",saatTSI(o.zaman));ek(li,"b",rolAdi(o.ajan));
    const span=ek(li,"span","");
    ek(span,"strong",olayAd[o.olay]||"Sistem olayı");
    ek(span,"span"," "+izAciklama(o));
    if(o.olay==="red_zarfi"||o.durum==="hata"||o.karar==="red")li.classList.add("fault");
  }
  if(!fragment.childNodes.length)ek(fragment,"p",sonIzler.length?"Bu filtreyle eşleşen kayıt yok.":"Görev başladığında oturum olayları burada görünecek.");
  log.replaceChildren(fragment);
  if(altta)log.scrollTop=log.scrollHeight;
}
function veriSatir(parent,ad,deger){
  const div=ek(parent,"div","","fact");ek(div,"span",ad);ek(div,"strong",deger||"—");return div;
}
function ajanlariGoster(s,izler){
  roller.forEach((rol,i)=>{
    const iz=izler.filter(o=>o.ajan===rol);
    const bas=iz.filter(o=>o.olay==="ajan_basladi").at(-1);
    const tur=iz.filter(o=>o.tur===bas?.tur);
    const bul=tip=>tur.filter(o=>o.olay===tip).at(-1);
    const son=bul("zincir_bitti"), red=izler.filter(o=>o.olay==="red_zarfi"&&o.hedef_ajan===rol).at(-1);
    const bitis=bul("ara_dosya")||son||bul("adaptor_kapandi");
    const durum=!bas?"Bekliyor":s.izin?.ajan===rol?"İzin bekliyor":
      son?.durum==="hata"?"Hata oluştu":red && red.tur>=bas.tur?"Geri gönderildi":
      bul("red_zarfi")?"Revizyon istedi":bul("ara_dosya")?"Tamamlandı":
      s.iptal?"Durduruldu":s.cikis?"Hata oluştu":bul("session/prompt")?"İşleniyor":"Görev alındı";
    const parent=el("kimlik"+i);parent.replaceChildren();
    veriSatir(parent,"Durum",durum);
    veriSatir(parent,"Rol",isler[i]);
    veriSatir(parent,"Görev",bas?s.ayar?.gorev:null);
    veriSatir(parent,"ACP aracı",bas?profilAd[s.ayar?.arac]||bul("initialize")?.adaptor:null);
    veriSatir(parent,"Başlama / bitiş (TSİ)",saatTSI(bas?.zaman)+" / "+saatTSI(bitis?.zaman));
    veriSatir(parent,"Girdi",bas?.girdi||(bas?"Kullanıcının görevi":"—"));
    if(bas?.banka)veriSatir(parent,"Banka verisi",bas.banka);
    veriSatir(parent,"Çıktı",tur.filter(o=>o.olay==="ara_dosya").map(o=>o.yol).join(" · "));
    veriSatir(parent,"Okunan beceriler",tur.filter(o=>o.olay==="beceri_okundu").map(o=>o.beceri).join(" · "));
    if(son?.gerekce||bul("red_zarfi"))veriSatir(parent,"Gerekçe",son?.gerekce||bul("red_zarfi").gerekce);
    for(const o of tur.filter(o=>o.olay==="tool_call")) veriSatir(parent,saatTSI(o.zaman),izAciklama(o)||o.arac_id);
    if(bas)yaz("step"+(i+1),durum);
    else yaz("step"+(i+1),["TCMB alış kurları","İşlem sınıflandırma","Bağımsız hesaplama"][i]);
  });
}
function revizyonlar(s,reds){
  const box=el("redler");box.replaceChildren();
  if(!reds.length)ek(box,"p","Bu görevde geri gönderme yok.","caption");
  for(const o of reds){
    const d=ek(box,"details","","revision");
    ek(d,"summary",(o.tur>=2?"Revizyon sınırı doldu":"Revizyon "+(o.tur+1))+" · "+rolAdi(o.ajan)+" → "+rolAdi(o.hedef_ajan)+" · "+o.gerekce);
    ek(d,"p",(o.sorunlu_alanlar||[]).join(", "));
    const eski=Object.keys(s.dosyalar).filter(k=>k.startsWith(o.hedef_ajan+"-t")&&Number(k.match(/-t(\d+)/)?.[1])<=o.tur).sort().at(-1);
    const yeni=o.hedef_ajan+"-t"+(o.tur+1)+".json";
    for(const [ad,key] of [["Önceki çıktı",eski],["Yeni çıktı",yeni]]){
      const det=ek(d,"details","");ek(det,"summary",ad+" · "+(s.dosyalar[key]?key:"Henüz yok"));
      det.ontoggle=()=>{if(det.open&&s.dosyalar[key]&&!det.querySelector("pre"))ek(det,"pre",JSON.stringify(s.dosyalar[key],null,2))};
    }
    const karar=s.dosyalar[o.ajan+"-t"+(o.tur+1)+".json"];
    veriSatir(d,"Sonraki karar",karar?.durum||(karar?.islemler?"Analiz üretildi":"Bekliyor"));
  }
}
function testGoster(s,iz){
  const sys=s.sistem||{},box=el("kontroller"),bec=el("beceriler");
  box.replaceChildren();bec.replaceChildren();
  for(const os of ["Windows","macOS","Linux"])veriSatir(box,os+" CI",ciSonuclari[os]||"Doğrulanmadı");
  const belgeler=Object.entries(sys.beceriler||{});
  veriSatir(box,"Beceri envanteri",belgeler.length?belgeler.filter(([,v])=>v).length+" / 9":"Doğrulanmadı");
  belgeler.forEach(([ad,v])=>veriSatir(bec,ad,v?"Mevcut":"Eksik"));
  veriSatir(box,"Python ve bağımlılıklar",sys.kurulum?"Python "+sys.python+" · Kurulum doğrulandı":"Doğrulanmadı");
  veriSatir(box,"Çekirdek",s.calisiyor?"Çalışıyor":s.cikis?"Son görev durdu":"Sunucu bağlı");
  for(const [i,rol] of roller.entries()){
    const son=iz.filter(o=>o.ajan===rol&&["session/new","adaptor_kapandi","ajan_basladi"].includes(o.olay)).at(-1);
    veriSatir(box,"Ajan "+(i+1)+" · ACP",!son?"Bekliyor":son.olay==="session/new"?"Bağlandı":son.olay==="adaptor_kapandi"?"Oturum kapandı":"Bağlanıyor");
  }
  const kayitlar=sys.kanitlar||[];
  veriSatir(box,"Kayıtlı beceri okuma izleri",kayitlar.length?Math.max(...kayitlar.map(k=>k.beceri||0))+" / 9":"Doğrulanmadı");
  for(const [key,name] of Object.entries(profilAd)){
    const sonuc=kayitlar.find(k=>k.arac?.includes(key));
    const hata=s.baglantilar?.[key];
    veriSatir(box,name+" · kayıtlı ACP testi",sonuc?sonuc.tarih+" · "+sonuc.islem+" işlem · Onay":
      hata==="Kimlik doğrulama gerekli"||hata==="Bağlantı hatası"?hata:"Doğrulanmadı");
  }
  veriSatir(box,"Kayıtlı geri gönderme testi",kayitlar.some(k=>k.red)?"Geri gönderildi ve onaylandı":"Doğrulanmadı");
  veriSatir(box,"Kayıtlı tek seferlik izin",kayitlar.some(k=>k.izin>=3)?"İzin izleri doğrulandı":"Doğrulanmadı");
  for(const k of kayitlar)veriSatir(bec,"Kanıt",k.oturum);
}
function merkeziGuncelle(s,aktif,son){
  sonDurum=s;
  const say=s.sayac||{},iz=s.izler||s.olaylar,reds=iz.filter(o=>o.olay==="red_zarfi");
  const arac=profilAd[s.ayar?.arac],tamam=!el("nihaiBolum").hidden;
  rozet("bagli","Çekirdek bağlı","ok");
  yaz("toplam",say.toplam??"—");yaz("tamam",say.tamam??"—");yaz("devam",s.calisiyor?1:0);yaz("basarisiz",say.hata??"—");
  yaz("sayacNot","Bu sunucu oturumu"+(say.iptal?" · "+say.iptal+" iptal":""));
  yaz("aktifArac",s.calisiyor?arac||"—":"Yok");yaz("izinAdet",s.izin?1:0);
  yaz("geriAdet",Math.min(2,reds.length)+" / 2");yaz("hak",Math.max(0,2-reds.length)+" revizyon hakkı kaldı");
  const sure=s.sure||0;
  el("sure").lastChild.textContent=[Math.floor(sure/60),sure%60].map(t=>String(t).padStart(2,"0")).join(":");
  for(const key of Object.keys(profilAd)){
    const btn=el("profil-"+key);
    btn.parentElement.disabled=s.calisiyor||islemde;
    btn.textContent=s.baglantilar?.[key]||(s.sistem?.araclar?.[key]?"Hazır":"Araç bulunamadı · İlk kullanımda kurulur");
  }
  const mevcut=s.izin?.secenekler;
  el("evet").disabled=islemde||!mevcut?.includes("allow_once");
  yaz("hayir",mevcut?.includes("reject_once")?"Bir kez reddet":"İsteği iptal et");
  const kalan=Math.ceil((Date.parse(s.izin?.zaman)-Date.now())/1000+Number(s.izin?.saniye));
  const izinSuresi=Number.isFinite(kalan)?" · Kalan süre "+Math.max(0,kalan)+" sn":"";
  const izinDoldu=iz.some(o=>o.olay==="izin_zaman_asimi");
  yaz("izinBilgi",s.izin?"1 istek yanıt bekliyor"+izinSuresi:izinDoldu?"İzin süresi doldu. Komut çalıştırılmadı.":"Bekleyen istek yok");
  if(s.izin)yaz("amac",(arac||s.izin.acp_araci)+" · "+(s.izin.arac_turu||"Araç çağrısı")+" · "+(isler[roller.indexOf(s.izin.ajan)]||"Komutu inceleyin"));
  const karar=iz.filter(o=>o.olay==="izin_karari").at(-1);
  yaz("sonIzin",karar?"Son karar · "+rolAdi(karar.ajan)+" · "+karar.karar+" · "+saatTSI(karar.zaman)+" TSİ":"");
  yaz("coreStep",s.calisiyor?(arac||"ACP")+" · "+(s.baglantilar?.[s.ayar?.arac]||"Hazırlanıyor"):s.iptal?"Görev durduruldu":s.oturum?"Oturum kapandı":"Görev bekleniyor");
  yaz("resultStep",tamam?"Rapor onaylandı":s.cikis?"Rapor üretilemedi":"Rapor bekleniyor");
  yaz("sonucNot",tamam?"Son turun raporu doğrulandı.":s.iptal?"Görev durduruldu.":s.cikis&&izinDoldu?"İzin süresi doldu. Görevi yeniden başlatıp her ajanın isteğini İzin Merkezi’nde inceleyin.":s.cikis?"Koşu onaylanmadı. Oturum kayıtlarını kontrol edin.":"Henüz onaylanmış rapor yok.");
  if(s.iptal)rozet("durum","Görev durduruldu","warn");
  const index=aktif?roller.indexOf(aktif.ajan)+2:s.calisiyor?1:0;
  document.querySelectorAll(".steps a").forEach((a,i)=>{
    a.dataset.phase=tamam?"done":i<index?"done":i===index?(s.cikis||son?.durum==="onay"?"error":"active"):"";
  });
  const imza=JSON.stringify([s.oturum,iz.length,iz.at(-1),s.cikis,s.izin?.sira,Object.keys(s.dosyalar),s.tamDenetim,s.baglantilar]);
  if(izImza!==imza){
    izImza=imza;sonIzler=iz;
    yaz("oturumId",(s.mod==="yerel_test"?"YEREL TEST · ":"")+(s.oturum||"Oturum bekleniyor")+" · TSİ");
    terminalGoster();ajanlariGoster(s,iz);revizyonlar(s,reds);testGoster(s,iz);
  }
}
function baglantiKesildi(){
  rozet("bagli","Bağlantı kesildi","error");izImza="";
  for(const id of ["evet","hayir","normal","red","durdur"])el(id).disabled=true;
  for(const id of ["toplam","tamam","devam","basarisiz","aktifArac","izinAdet"])yaz(id,"—");
  for(const id of ["kontroller","sonIzin","terminal","redler","kimlik0","kimlik1","kimlik2"])el(id).replaceChildren();
  for(const key of Object.keys(profilAd))yaz("profil-"+key,"Bağlantı hatası");
  yaz("sonucNot","Bağlantı kesildi. Sonuçlar doğrulanamıyor.");
}
