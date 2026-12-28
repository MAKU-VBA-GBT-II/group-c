// Son tur için özeti ve tabloyu aynı işlem listesinden türet.
function ajan2Goster(kok, veri, durum, aktif) {
  const bekliyor = durum.calisiyor && aktif?.ajan === "ajan2";
  const hata = !veri && !durum.calisiyor && Boolean(durum.cikis);
  const imza = JSON.stringify([durum.oturum, aktif?.tur, veri, !veri && bekliyor, hata]);
  if (kok.sonImza === imza) return kok.hata;
  kok.sonImza = imza;
  kok.hata = false;
  kok.replaceChildren();
  kok.closest("article")?.classList.toggle("a2-genis", Boolean(veri?.islemler?.length));

  function ekle(yer, tur, yazi = "", sinif = "") {
    const oge = document.createElement(tur);
    oge.className = sinif;
    oge.textContent = yazi;
    yer.append(oge);
    return oge;
  }
  function mesaj(yazi, sorun = false) {
    kok.hata = sorun;
    ekle(kok, "p", yazi, sorun ? "error" : "empty").setAttribute("role", "status");
    return sorun;
  }
  if (!veri) {
    if (hata) return mesaj("Koşu durdu. Bu turda analiz üretilemedi.", true);
    return mesaj(bekliyor ? "İşlemler analiz ediliyor…" : "Analiz çıktısı bekleniyor.");
  }
  if (veri.durum === "red") {
    dosya(kok, veri, "Ajan 2");
    return false;
  }
  const sonuc = {
    piyasa_ile_uyumlu: ["Uyumlu", "uyum"],
    inceleme_gerekli: ["İnceleme gerekli", "incele"],
    yetersiz_veri: ["Yetersiz veri", "eksik"]
  };
  const tumu = veri.islemler;
  if (!Array.isArray(tumu) || tumu.some(i => !i || !Object.hasOwn(sonuc, i.analiz_sonucu)
      || !Number.isFinite(i.doviz_tutari?.deger) || typeof i.islem_id !== "string"
      || !i.islem_id.trim() || typeof i.doviz_cinsi !== "string" || !i.doviz_cinsi.trim())) {
    return mesaj("Analiz verisi eksik veya geçersiz. JSON çıktısını kontrol edin.", true);
  }
  if (!tumu.length) return mesaj("Bu turda gösterilecek işlem yok.", true);
  if (new Set(tumu.map(i => i.islem_id.trim())).size !== tumu.length) {
    return mesaj("Tekrarlanan işlem kimliği bulundu. Ajan 2 çıktısını kontrol edin.", true);
  }
  const kartlar = ekle(kok, "div", "", "a2-kartlar");
  const grafik = ekle(kok, "div", "", "a2-grafik");
  grafik.setAttribute("role", "img");
  const aciklama = [];
  const oran = new Intl.NumberFormat("tr-TR", {style:"percent", maximumFractionDigits:1});
  let secili = "", sayfa = 0;
  const gruplar = [["", ["Toplam işlem", "toplam"]], ...Object.entries(sonuc)];
  for (const [kod, [ad, renk]] of gruplar) {
    const adet = kod ? tumu.filter(i => i.analiz_sonucu === kod).length : tumu.length;
    const kart = ekle(kartlar, "button", "", renk);
    kart.dataset.kod = kod;
    ekle(kart, "span", ad);
    ekle(kart, "strong", adet);
    if (kod) {
      const pay = oran.format(adet / tumu.length);
      ekle(kart, "small", pay);
      aciklama.push(ad + " " + adet + " işlem · " + pay);
      const dilim = ekle(grafik, "span", "", renk);
      dilim.style.width = (100 * adet / tumu.length) + "%";
      dilim.title = ad + " · " + adet + " / " + tumu.length + " işlem · " + pay + " · Ajan 2 hesabı";
    }
    kart.onclick = () => { secili = kod; sayfa = 0; ciz(); };
  }
  grafik.setAttribute("aria-label", "İşlem dağılımı. " + aciklama.join(", "));
  ekle(kok, "p", "İnceleme kararı, işlem için ek kontrol gerektiğini gösterir.", "a2-not");
  const arac = ekle(kok, "div", "", "a2-arac");
  const baslik = ekle(arac, "h4", "İşlemler");
  const arama = ekle(arac, "input");
  arama.type = "search";
  arama.placeholder = "İşlem kimliği ara";
  arama.setAttribute("aria-label", arama.placeholder);
  const doviz = ekle(arac, "select");
  doviz.setAttribute("aria-label", "Döviz filtresi");
  for (const kod of ["", ...new Set(tumu.map(i => i.doviz_cinsi))]) {
    ekle(doviz, "option", kod || "Tüm dövizler").value = kod;
  }
  arama.oninput = doviz.onchange = () => { sayfa = 0; ciz(); };
  const tablo = ekle(kok, "table");
  tablo.setAttribute("aria-label", "İşlem analizi");
  const ust = tablo.createTHead().insertRow();
  for (const ad of ["İşlem kimliği", "Döviz", "Tutar", "Karar", "Gerekçe"]) {
    ekle(ust, "th", ad).scope = "col";
  }
  const satirlar = tablo.createTBody();
  const alt = ekle(kok, "div", "", "a2-alt");
  const bilgi = ekle(alt, "span");
  bilgi.setAttribute("aria-live", "polite");
  const geri = ekle(alt, "button", "Önceki");
  const ileri = ekle(alt, "button", "Sonraki");
  geri.onclick = () => { sayfa--; ciz(); };
  ileri.onclick = () => { sayfa++; ciz(); };
  const boyut = 5;
  function ciz() {
    for (const kart of kartlar.children) kart.setAttribute("aria-pressed", String(kart.dataset.kod === secili));
    const aranan = arama.value.trim().toUpperCase();
    const liste = tumu.filter(i => (!secili || i.analiz_sonucu === secili)
      && (!doviz.value || i.doviz_cinsi === doviz.value)
      && String(i.islem_id).toUpperCase().includes(aranan));
    const ilk = sayfa * boyut;
    baslik.textContent = secili ? sonuc[secili][0] : "Tüm işlemler";
    satirlar.replaceChildren();
    for (const i of liste.slice(ilk, ilk + boyut)) {
      const satir = satirlar.insertRow();
      const [ad, renk] = sonuc[i.analiz_sonucu];
      ekle(satir, "th", i.islem_id).scope = "row";
      ekle(satir, "td", i.doviz_cinsi);
      ekle(satir, "td", para(i.doviz_tutari.deger,i.doviz_cinsi));
      ekle(satir.insertCell(), "span", ad, "a2-etiket " + renk);
      const neden = ekle(satir.insertCell(), "details");
      ekle(neden, "summary", "Gerekçe");
      ekle(neden, "p", i.gerekce || "Gerekçe belirtilmedi.");
    }
    tablo.hidden = !liste.length;
    bilgi.textContent = liste.length ? (ilk + 1) + "–" + Math.min(ilk + boyut, liste.length)
      + " / " + liste.length : "Eşleşen işlem yok.";
    geri.disabled = !ilk;
    ileri.disabled = ilk + boyut >= liste.length;
  }
  ciz();
  const ham = ekle(kok, "details");
  ekle(ham, "summary", "Ajan 2 JSON çıktısı");
  ham.ontoggle = () => {
    if (ham.open && !ham.querySelector("pre")) ekle(ham, "pre", JSON.stringify(veri, null, 2));
  };
  return false;
}
