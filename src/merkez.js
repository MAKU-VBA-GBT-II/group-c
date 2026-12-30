const profilAd = {codex:"Codex", claude:"Claude Code", vibe:"Mistral Vibe"};
const oturumAdimlari = {
  codex:"Terminalde codex login komutunu çalıştırıp tarayıcıda oturum aç.",
  claude:"Claude Code içinde /login komutunu çalıştırıp oturum aç.",
  vibe:"Terminalde vibe komutunu çalıştırıp Mistral hesabınla oturum aç."
};
function oturumUyarisi(s, arac){
  if(s?.baglantilar?.[arac]!=="Kimlik doğrulama gerekli" || !oturumAdimlari[arac]) return "";
  return profilAd[arac]+" için kimlik doğrulama gerekli. "+oturumAdimlari[arac]+" Ardından görevi yeniden başlat.";
}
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
  const arac=el("arac").value;
  for(const n of el("profiller").children) n.setAttribute("aria-pressed",String(n.dataset.key===arac));
  yaz("aracNotu",oturumUyarisi(sonDurum,arac)||aracNotlari[arac]);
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
  profilSecimi();
  const say=s.sayac||{},iz=s.izler||s.olaylar,reds=iz.filter(o=>o.olay==="red_zarfi");
  const arac=profilAd[s.ayar?.arac],tamam=!el("nihaiBolum").hidden;
  rozet("bagli","Çekirdek bağlı","ok");
  yaz("toplam",say.toplam??"—");yaz("tamam",say.tamam??"—");yaz("devam",s.calisiyor?1:0);yaz("basarisiz",say.hata??"—");
  yaz("sayacNot","Bu sunucu oturumu"+(say.iptal?" · "+say.iptal+" iptal":""));
  yaz("aktifArac",s.calisiyor?arac||"—":"Yok");yaz("izinAdet",s.izin?1:0);
  yaz("geriAdet",Math.min(2,reds.length)+" / 2");yaz("hak",Math.max(0,2-reds.length)+" revizyon hakkı kaldı");
  const sure=s.sure;
  el("sure").lastChild.textContent=Number.isFinite(sure)
    ? [Math.floor(sure/60),sure%60].map(t=>String(t).padStart(2,"0")).join(":") : "—";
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
  const imza=JSON.stringify([s.oturum,iz.length,iz.at(-1),s.cikis,s.izin?.sira,Object.keys(s.dosyalar),s.tamDenetim,s.baglantilar]);
  if(izImza!==imza){
    izImza=imza;sonIzler=iz;
    yaz("oturumId",(s.mod==="yerel_test"?"YEREL TEST · ":"")+(s.oturum||"Oturum bekleniyor")+" · TSİ");
    terminalGoster();ajanlariGoster(s,iz);revizyonlar(s,reds);testGoster(s,iz);
  }
  akisGoster(s,iz,aktif,son,tamam);
}
function baglantiKesildi(){
  akisGecmisi=null;
  document.querySelectorAll(".pipeline .steps a").forEach(a=>{a.dataset.phase="";a.classList.remove("aktar")});
  el("akisNot").hidden=false;
  yaz("akisNot","Bağlantı kesildi · Son kayıtlar gösteriliyor.");
  rozet("bagli","Bağlantı kesildi","error");izImza="";
  for(const id of ["evet","hayir","normal","red","durdur"])el(id).disabled=true;
  for(const id of ["toplam","tamam","devam","basarisiz","aktifArac","izinAdet"])yaz(id,"—");
  for(const id of ["kontroller","sonIzin","terminal","redler","kimlik0","kimlik1","kimlik2"])el(id).replaceChildren();
  for(const key of Object.keys(profilAd))yaz("profil-"+key,"Bağlantı hatası");
  yaz("sonucNot","Bağlantı kesildi. Sonuçlar doğrulanamıyor.");
}

// Durum sorguları aynı olayı tekrar iletebilir. İlk görünümde geçmiş aktarımları oynatma.
let akisGecmisi = null;
function akisGoster(s, iz, aktif, son, tamam) {
  const kart = [...document.querySelectorAll(".pipeline .steps a")];
  const once = akisGecmisi;
  const ayni = once && once.id === s.oturum;
  const yeni = ayni ? iz.slice(once.adet) : [];
  const iptal = s.iptal || son?.durum === "iptal";
  const hata = !iptal && (Boolean(s.cikis) || son?.durum === "hata");
  const calisiyor = s.calisiyor && !son && !iptal;
  const basladi = iz.some(o=>o.olay==="zincir_basladi");
  const redler = iz.filter(o=>o.olay==="red_zarfi");
  const geri = redler.at(-1);
  const hedef = roller.indexOf(geri?.hedef_ajan);
  const cikis = roller.indexOf(geri?.ajan);
  const donus = el("donusCizgisi");
  donus.hidden = hedef<0 || cikis<=hedef;
  if(!donus.hidden){
    donus.dataset.bas = hedef+2;
    donus.dataset.son = cikis+2;
    donus.title = rolAdi(geri.ajan)+" → "+rolAdi(geri.hedef_ajan)+" · "+zamanEtiketi(geri);
  }
  const durum = (i, faz, ad) => {
    kart[i].dataset.phase = faz;
    const metin = kart[i].querySelector("small");
    if (metin.textContent !== ad) metin.textContent = ad;
  };
  durum(0,s.calisiyor||basladi||hata||iptal?"done":"",s.calisiyor||basladi||hata||iptal?"Görev gönderildi":"Görev ve eşikler");
  durum(1,hata&&!aktif?"error":calisiyor?"active":basladi?"done":"",hata&&!aktif?"Başlatılamadı":el("coreStep").textContent);
  roller.forEach((rol,i)=>{
    const bas = iz.findLast(o=>o.olay==="ajan_basladi" && o.ajan===rol);
    if(!bas) return durum(i+2,"","Bekliyor");
    const tur = iz.slice(iz.indexOf(bas)).filter(o=>o.ajan===rol && o.tur===bas.tur);
    const varMi = tip=>tur.some(o=>o.olay===tip);
    const sonRol = aktif?.ajan===rol;
    const goster = (faz,ad)=>durum(i+2,faz,ad+" · Tur "+bas.tur);
    if(sonRol && iptal) return goster("error","Durduruldu");
    if(sonRol && (hata || (son?.durum==="onay" && !s.calisiyor && !tamam))) return goster("error",hata?"Hata":"Eksik denetim");
    if(calisiyor && s.izin?.ajan===rol) return goster("wait","İzin bekliyor");
    if(varMi("red_zarfi")) return goster("wait","Revizyon istedi");
    if(redler.some(o=>o.hedef_ajan===rol && o.tur>=bas.tur)) return goster("wait","Geri gönderildi");
    if(varMi("ara_dosya")) return goster("done","Çıktı üretildi");
    if(varMi("acp_zaman_asimi")||varMi("izin_zaman_asimi")) return goster("error","Süre doldu");
    if(calisiyor && sonRol) return goster("active",varMi("oturum_bitti")?"Çıktı kontrolü":varMi("session/prompt")?"İşleniyor":"Başladı");
    goster("","Çıktı bekleniyor");
  });
  durum(5,tamam?"done":hata||iptal?"error":"",iptal?"Durduruldu":hata?"Rapor üretilemedi":el("resultStep").textContent);
  donusKonumla();
  const notlar = redler.map(o=>"↶  "+rolAdi(o.ajan)+" → "+rolAdi(o.hedef_ajan)+" · Tur "+o.tur+" · "+saatTSI(o.zaman)+" TSİ");
  if(hata) notlar.push(oturumUyarisi(s,s.ayar?.arac) || son?.gerekce || s.mesajlar.at(-1) || "Çıkış kodu "+s.cikis);
  const not = el("akisNot");
  not.hidden = !notlar.length;
  yaz("akisNot",notlar.join("\n"));
  not.classList.toggle("hata",hata);
  if(!ayni || !calisiyor) {
    kart.forEach(a=>a.classList.remove("aktar"));
    not.classList.remove("donus");
  }
  if(ayni && calisiyor){
    for(const o of yeni){
      if(o.olay==="red_zarfi" && !donus.hidden) not.classList.add("donus");
      if(o.olay!=="ajan_basladi" || !o.girdi) continue;
      const i = roller.indexOf(o.ajan);
      if(i>0 && iz.slice(0,iz.indexOf(o)).some(d=>d.olay==="ara_dosya" &&
          d.ajan===roller[i-1] && d.yol===o.girdi)) kart[i+1].classList.add("aktar");
    }
  }
  const ad=aktif && "ajan2-t"+aktif.tur+".json";
  const satirlar=ad && !el("ajan2").hata ? s.dosyalar[ad]?.islemler : null;
  const imza=JSON.stringify([s.oturum,iz,s.sayac,satirlar?.map(r=>r.islem_zamani),s.calisiyor]);
  if(once?.imza!==imza) grafikler(s,iz,ad,satirlar);
  akisGecmisi={id:s.oturum,adet:iz.length,imza};
}
function donusKonumla(){
  const ok=el("donusCizgisi");
  if(ok.hidden) return;
  const kart=ok.parentElement.querySelectorAll("a");
  const orta=i=>kart[i].offsetTop+kart[i].offsetHeight/2;
  ok.style.top=orta(ok.dataset.bas)+"px";
  ok.style.height=(orta(ok.dataset.son)-orta(ok.dataset.bas))+"px";
}
new ResizeObserver(donusKonumla).observe(document.querySelector(".pipeline .steps"));
const zamanEtiketi=o=>o?.zaman && Number.isFinite(Date.parse(o.zaman)) ? saatTSI(o.zaman)+" TSİ" : "";
function grafikler(s,iz,ad,satirlar){
  const alan=el("olcumler");
  alan.replaceChildren();
  const zaman=zamanEtiketi;
  const adet=n=>n.toLocaleString("tr-TR");
  function kutu(baslik,tip,kaynak,son){
    const kutu=ek(alan,"article","","olcu");
    ek(kutu,"small",tip);
    ek(kutu,"h3",baslik);
    const govde=ek(kutu,"div","","cizim");
    ek(kutu,"footer",[kaynak,zaman(son)].filter(Boolean).join(" · "));
    return govde;
  }
  function cubuk(yer,ad,deger,oran,renk,ipucu){
    const satir=ek(yer,"div","","olcuSatir");
    satir.tabIndex=0;
    satir.title=ipucu;
    satir.dataset.ipucu=ipucu;
    ek(satir,"span",ad);
    const kanal=ek(satir,"div","","kanal");
    const dolgu=ek(kanal,"i","");
    dolgu.style.width=oran*100+"%";
    dolgu.style.background=renk;
    ek(satir,"strong",deger);
  }
  const renkler=["#a68aff","#5eafff","#39ddc9"];
  const kayit=iz.at(-1);
  const sureler=[];
  for(const bas of iz.filter(o=>o.olay==="ajan_basladi")){
    const bit=iz.find(o=>o.olay==="oturum_bitti" && o.tur===bas.tur && o.ajan===bas.ajan);
    if(!bit?.zaman || !bas.zaman) continue;
    const ms=Date.parse(bit.zaman)-Date.parse(bas.zaman);
    if(ms>=0) sureler.push({bas,bit,ms});
  }
  const sure=kutu("Ajan süreleri","Gözlem · saniye","Oturum · başlangıç → ACP bitişi",sureler.at(-1)?.bit);
  const max=Math.max(1,...sureler.map(o=>o.ms));
  for(const {bas,bit,ms} of sureler){
    const etiket=rolAdi(bas.ajan)+" · Tur "+bas.tur;
    cubuk(sure,etiket,adet(ms/1000)+" sn",ms/max,renkler[roller.indexOf(bas.ajan)],
      etiket+" · "+zaman(bas)+" → "+zaman(bit)+" · "+adet(ms)+" ms");
  }
  if(!sureler.length) ek(sure,"p","Henüz tamamlanan süre kaydı yok.");
  else ek(sure,"p","İzin bekleme süresi dahildir.");
  const faaliyet=kutu("Ajan faaliyetleri","Gözlem · adet","Oturum olayları",kayit);
  const tipler=[["beceri_okundu","Beceri"],["tool_call","Araç çağrısı"],["izin_istegi","İzin isteği"]];
  const sayilar=roller.map(rol=>tipler.map(([tip])=>iz.filter(o=>o.ajan===rol && o.olay===tip).length));
  const tepe=Math.max(1,...sayilar.flat());
  const lejant=ek(faaliyet,"div","","lejant");
  tipler.forEach(([,ad],i)=>ek(lejant,"span",ad).style.color=renkler[i]);
  for(const [i,rol] of roller.entries()){
    if(!iz.some(o=>o.ajan===rol && o.olay==="ajan_basladi")) continue;
    const satir=ek(faaliyet,"div","","grup");
    ek(satir,"span",rolAdi(rol));
    sayilar[i].forEach((n,j)=>{
      const hucre=ek(satir,"strong",adet(n));
      hucre.style.setProperty("--pay",100*n/tepe+"%");
      hucre.style.color=renkler[j];
      hucre.tabIndex=0;
      hucre.title=rolAdi(rol)+" · "+tipler[j][1]+" · "+n;
    });
  }
  if(!faaliyet.querySelector(".grup")) ek(faaliyet,"p","Henüz veri bulunmuyor.");
  if(Number.isInteger(s.sayac?.toplam)) ek(faaliyet,"p","Sunucu açılışından beri "+adet(s.sayac.toplam)+" görev başlatıldı.");
  const kaynak=iz.findLast(o=>o.olay==="ara_dosya" && o.yol?.split("/").at(-1)===ad);
  const dagilim=kutu("Dakikaya göre işlem","Hesaplama · sentetik işlem adedi",satirlar?.length?ad:"Ajan 2 çıktısı",kaynak);
  if(!satirlar?.length || satirlar.some(r=>!r.islem_zamani || !Number.isFinite(Date.parse(r.islem_zamani)))){
    ek(dagilim,"p","Henüz tam zaman verisi bulunmuyor.");
    return;
  }
  const dakika=new Map();
  for(const r of satirlar){
    const t=Math.floor(Date.parse(r.islem_zamani)/60000)*60000;
    dakika.set(t,(dakika.get(t)||0)+1);
  }
  const dilimler=[...dakika].sort(([t],[u])=>t-u);
  const enCok=Math.max(...dakika.values());
  const seri=ek(dagilim,"div","","seri");
  const bilgi=ek(dagilim,"p",adet(satirlar.length)+" işlem · İşlem saati (TSİ)");
  const temel=bilgi.textContent;
  for(const [t,n] of dilimler){
    const saat=saatTSI(t).slice(0,5);
    const sutun=ek(seri,"div","","sutun");
    sutun.tabIndex=0;
    sutun.title=new Date(t).toLocaleDateString("tr-TR",{timeZone:"Europe/Istanbul"})+" "+saat+" TSİ · "+adet(n)+" işlem";
    sutun.setAttribute("aria-label",sutun.title);
    ek(sutun,"strong",adet(n));
    ek(sutun,"i","").style.height=70*n/enCok+"px";
    ek(sutun,"span",saat);
    sutun.onmouseenter=sutun.onfocus=()=>bilgi.textContent=sutun.title;
    sutun.onmouseleave=sutun.onblur=()=>bilgi.textContent=temel;
  }
}
document.querySelector(".pipeline").addEventListener("animationend",e=>{
  if(e.animationName==="dosyaAktar") e.target.classList.remove("aktar");
  if(e.animationName==="geriDon") e.target.classList.remove("donus");
});
