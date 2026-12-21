// Ajan 1 yeniden çalıştığında önceki turun dosyasına geri dönme.
function piyasaOzeti(s) {
  const baslangic = s.olaylar.findLastIndex(o => o.olay === "ajan_basladi" && o.ajan === "ajan1");
  const tur = s.olaylar[baslangic]?.tur;
  const veri = s.dosyalar["ajan1-t" + tur + ".json"];
  const son = s.olaylar.slice(Math.max(0, baslangic));
  const durum = (baslik, renk, mesaj) => ({baslik, renk, mesaj, kartlar: []});
  if (son.some(o => o.olay === "red_zarfi" && o.hedef_ajan === "ajan1") || veri?.durum === "red")
    return durum("Reddedildi", "error", "Piyasa girdisi reddedildi. Yeni bülten bekleniyor.");
  if (son.some(o => o.olay === "zincir_bitti" && o.durum === "iptal"))
    return durum("İptal", "warn", "Koşu iptal edildi.");
  if (son.some(o => o.olay === "zincir_bitti" && o.ajan === "ajan1" && o.durum === "hata") ||
      (!s.calisiyor && s.cikis && !veri))
    return durum("Hata", "error", "Bülten alınamadı. Koşu kaydını kontrol edin.");
  if (!veri) {
    if (s.izin?.ajan === "ajan1") return durum("İzin bekliyor", "warn", "Bülten için komut onayı gerekiyor.");
    if (s.calisiyor) return durum("Yükleniyor", "active", "TCMB bülteni bekleniyor…");
    if (tur == null && s.cikis == null) return durum("Bekliyor", "", "Koşu başladığında alış kurları burada görünecek.");
    return durum("Veri yok", "warn", "Bu turda bülten bulunamadı.");
  }
  if (!Array.isArray(veri.kurlar) || !["canli","ornek"].includes(veri.veri_turu))
    return durum("Hata", "error", "Piyasa çıktısı geçersiz.");
  const kartlar = ["USD", "EUR"].map(kod => {
    const kayitlar = veri.kurlar.filter(k => k?.doviz_cinsi === kod);
    if (!kayitlar.length) return {kod, hata:"Alış kuru eksik"};
    const k = kayitlar.sort((a,b) => String(b.tarih).localeCompare(String(a.tarih)))[0];
    const f = k.alis_kuru_try;
    const gecersiz = {kod, gecersiz:true, hata:"Kur veya kaynak doğrulanamadı"};
    if (kayitlar[1]?.tarih === k.tarih || !Number.isFinite(f?.deger) || f.deger <= 0 ||
        !/^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:\d\d)$/.test(f.uretim_zamani))
      return gecersiz;
    const an = new Date(f.uretim_zamani);
    if (!Number.isFinite(an.getTime())) return gecersiz;
    const bolge = {timeZone:"Europe/Istanbul"};
    const gun = an.toLocaleDateString("sv-SE", bolge);
    const [y,a,g] = gun.split("-");
    const url = "https://www.tcmb.gov.tr/kurlar/" + y+a + "/" + g+a+y + ".xml";
    if (gun !== k.tarih || f.kaynak !== url) return gecersiz;
    const saat = an.toLocaleTimeString("tr-TR", {...bolge, hour:"2-digit", minute:"2-digit"});
    return {kod, url, fiyat:f.deger, zaman:[g,a,y].join(".") + " · " + saat + " TSİ"};
  });
  const adet = kartlar.filter(k => k.url).length;
  const hata = kartlar.some(k => k.gecersiz);
  return {kartlar, veri, baslik:hata ? "Hata" : ["Veri yok","Eksik kur","Hazır"][adet],
          renk:hata ? "error" : adet === 2 ? "ok" : "warn",
          mesaj:(veri.veri_turu === "ornek" ? "Örnek veri · " : "") + "Tur " + tur};
}

function kurKartlari(alan, ozet) {
  const kartlar = document.createElement("div");
  kartlar.className = "kurlar";
  for (const k of ozet.kartlar) {
    const kart = document.createElement("section");
    kart.className = "kur-karti";
    const baslik = document.createElement("h4");
    baslik.textContent = k.kod + " alış";
    kart.append(baslik);
    if (k.hata) {
      metin(kart, k.hata).className = "kur-uyari";
    } else {
      const fiyat = document.createElement("strong");
      fiyat.textContent = k.fiyat.toLocaleString("tr-TR", {minimumFractionDigits:4, maximumFractionDigits:4}) + " TL";
      kart.append(fiyat);
      metin(kart, k.zaman);
      const link = document.createElement("a");
      link.href = k.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "TCMB bültenini aç";
      link.setAttribute("aria-label", k.kod + " için TCMB bültenini aç (yeni sekme)");
      kart.append(link);
    }
    kartlar.append(kart);
  }
  alan.prepend(kartlar);
}
