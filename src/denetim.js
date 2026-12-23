// Yalnızca sunucunun bildirdiği son tur ve aynı oturumun raporu.
function hazirla() {
  const ornek = [180000,200000,220000,550000,850000].map(t => "USD "+t).join("\n");
  const kutu = el("ekler");
  function say() {
    const n = kutu.value.split(/\r?\n/).filter(s=>s.trim()).length;
    el("ekOzet").textContent=n+" satır";
    el("adet").textContent = "İki kurla beklenen toplam: " + (500+n) + " işlem";
    el("standart").setAttribute("aria-pressed", String(!n));
    el("bes").setAttribute("aria-pressed", String(kutu.value===ornek));
  }
  function limits(){
    el("limits").textContent=[para.format(+el("tutar").value),el("carpan").value+"×","%"+el("oran").value].join(" · ");
  }
  for(const id of ["tutar","carpan","oran"]) el(id).oninput=limits;
  limits();
  kutu.oninput=say;
  function sec(deger) {
    if(kutu.value.trim() && kutu.value!==ornek && !confirm("Yazdığınız ek işlemler değiştirilsin mi?")) return;
    kutu.value=deger;
    el("ekAlan").open=Boolean(deger);
    say();
  }
  el("standart").onclick=()=>sec("");
  el("bes").onclick=()=>sec(ornek);
  el("tamEkran").hidden=!document.fullscreenEnabled;
  el("tamEkran").onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
  document.onfullscreenchange=()=>el("tamEkran").textContent=document.fullscreenElement?"Tam ekrandan çık":"Tam ekran";
  say();
}

function temizle(){
  for(const id of ["ajan1","ajan2","ajan3","karar","karsilastir","rapor","olaylar","gunluk"]) el(id).replaceChildren();
  el("ajan2").sonImza=null;
  el("nihaiBolum").hidden=el("oturum").hidden=el("izin").hidden=true;
  el("raporIndir").removeAttribute("href");
  for(let i=1;i<=3;i++) rozet("ajan"+i+"Durum","Bekliyor","");
}

function hesaplamaTam(r, kaynak) {
  const d=r?.hesaplama_denetimi;
  const dolu=v=>typeof v==="string" && v.trim().length>0;
  const sayi=v=>dolu(v) && Number.isFinite(Number(v)) && Number(v)>=0;
  if(!kaynak || !d || !dolu(r.denetim_gerekcesi) || !dolu(r.gerekce) ||
     r.gerekce!==kaynak.gerekce || r.analiz_sonucu!==kaynak.analiz_sonucu ||
     !r.tutar_try || r.tutar_try.deger!==kaynak.tutar_try?.deger) return false;
  const etiket=r.analiz_sonucu==="inceleme_gerekli" ? "aciklanamayan_islem" : r.analiz_sonucu;
  if(!dolu(etiket) || r.denetim_etiketi!==etiket ||
     !sayi(d.islem_esigi_try) || Number(d.islem_esigi_try)<=0 ||
     !Number.isInteger(d.onceki_islem_sayisi) || d.onceki_islem_sayisi<0) return false;
  if(d.onceki_islem_sayisi<3 ? d.gecmis_medyan_try!==null : !sayi(d.gecmis_medyan_try)) return false;

  // Explicit null records unavailable rates. Missing fields are incomplete.
  if(d.onceki_kur===undefined || r.referans_kur===undefined) return false;
  if(d.onceki_kur===null || r.referans_kur===null)
    return d.mutlak_kur_degisim_orani===null && dolu(d.kur_degisim_durumu);
  return Number(d.onceki_kur.deger)>0 && sayi(d.mutlak_kur_degisim_orani) &&
    typeof d.kur_degisimi_esige_ulasti==="boolean";
}

function denetimGoster(s, aktif, analiz, son) {
  const tur=aktif?.tur ?? son?.tur;
  const cevap=s.dosyalar["ajan3-t"+tur+".json"];
  const rapor=s.dosyalar["rapor-t"+tur+".json"];
  const karar=el("karar"), yer=el("karsilastir");
  karar.replaceChildren();
  yer.replaceChildren();
  el("rapor").replaceChildren();
  el("nihaiBolum").hidden=true;
  el("raporIndir").removeAttribute("href");
  dosya(el("ajan3"),cevap,"Ajan 3");
  if(cevap){
    metin(karar,"Tur "+tur+" · Hedef: "+(cevap.hedef_ajan||"Belirtilmedi"));
    if(Array.isArray(cevap.sorunlu_alanlar) && cevap.sorunlu_alanlar.length)
      metin(karar,"Sorunlu alanlar: "+cevap.sorunlu_alanlar.join(", ")).className="error";
  }
  if(son?.durum!=="onay" || son.tur!==tur || s.cikis!==0 || s.calisiyor || cevap?.durum!=="onay") return;
  const rows=rapor?.islemler;
  const map=new Map((Array.isArray(analiz?.islemler)?analiz.islemler:[]).map(i=>[i?.islem_id,i]));
  const sinir=rapor?.hesaplama_sinirlari;
  const tam=s.tamDenetim && Array.isArray(rows) && rows.length>0 &&
    rows.length===map.size && map.size===analiz.islemler.length &&
    new Set(rows.map(r=>r?.islem_id)).size===rows.length &&
    Array.isArray(sinir) && !sinir.length && rows.every(r=>r?.islem_id && hesaplamaTam(r,map.get(r.islem_id)));
  if(!tam){
    rozet("ajan3Durum","Eksik denetim","warn");
    rozet("durum","Tam hesaplama doğrulanamadı","warn");
    metin(karar,"Rapor, işlem kapsamı veya hesaplama denetimi eksik.").className="error";
    if(Array.isArray(sinir) && sinir.length) metin(karar,JSON.stringify(sinir));
    return;
  }
  rozet("ajan3Durum","Onaylandı","ok");
  metin(karar,rows.length+" / "+rows.length+" işlem yeniden hesaplandı. Rapordaki hesaplama sınırlamaları listesi boş.");
  const oncekiYok=rows.filter(r=>r.hesaplama_denetimi.onceki_kur==null).length;
  if(oncekiYok) metin(karar,oncekiYok+" işlemde önceki kur bulunmadığı için kur değişim oranı hesaplanamadı.").className="caption";
  el("nihaiBolum").hidden=false;
  el("raporIndir").href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(rapor,null,2));
  const select=document.createElement("select");
  select.setAttribute("aria-label","Gerekçeleri karşılaştırmak için işlem seç");
  const chart=document.createElement("div");
  chart.className="comparison";
  const detay=document.createElement("div");
  detay.className="audit";
  for(const r of [...rows].reverse()) select.add(new Option(r.islem_id+" · "+para.format(r.tutar_try.deger),r.islem_id));
  function goster(){
    const r=rows.find(i=>i.islem_id===select.value), d=r.hesaplama_denetimi;
    detay.replaceChildren();
    chart.replaceChildren();
    const tutar=Number(r.tutar_try.deger), esik=Number(d.islem_esigi_try);
    const fark=Math.round((tutar-esik)*100)/100;
    const durum=fark===0?"Tam eşikte":para.format(Math.abs(fark))+(fark>0?" eşik üzerinde":" eşik altında");
    const sonuc=document.createElement("strong");
    sonuc.textContent=durum;
    chart.append(sonuc);
    for(const [etiket,deger] of [["İşlem tutarı",tutar],["Uygulanan eşik",esik]]){
      const satir=document.createElement("div");
      const ad=document.createElement("span");
      ad.textContent=etiket;
      const alan=document.createElement("div");
      const cubuk=document.createElement("div");
      cubuk.style.width=(deger/Math.max(tutar,esik)*100)+"%";
      cubuk.className=etiket==="İşlem tutarı"?(fark>=0?"risk":"normal"):"limit";
      alan.append(cubuk);
      const sayi=document.createElement("b");
      sayi.textContent=para.format(deger);
      satir.append(ad,alan,sayi);
      chart.append(satir);
    }
    for(const [baslik,aciklama] of [
      ["Ajan 2 · Analiz",map.get(r.islem_id).gerekce],
      ["Ajan 3 · Denetim",r.denetim_gerekcesi],
      ["İşlem eşiği · "+para.format(d.islem_esigi_try),d.onceki_islem_sayisi+" önceki işlem · "+
        (d.gecmis_medyan_try==null?"Medyan uygulanmadı":"Medyan "+para.format(d.gecmis_medyan_try))]]){
      const box=document.createElement("div");
      const title=document.createElement("strong");
      title.textContent=baslik;
      box.append(title);
      metin(box,aciklama||"Gerekçe bulunamadı.");
      detay.append(box);
    }
  }
  select.onchange=goster;
  yer.append(select,chart,detay);
  goster();
  dosya(el("rapor"),rapor,"Rapor");
}
