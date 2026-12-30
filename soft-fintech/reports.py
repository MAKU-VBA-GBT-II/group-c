from pathlib import Path
"""Offline PDF and Excel generation. No third-party web services."""
from datetime import datetime
from html import escape
from io import BytesIO
import re
import json
from zipfile import ZipFile, ZIP_DEFLATED
from zoneinfo import ZoneInfo


def tables(s):
    def clock(t):
        return datetime.fromtimestamp(t,ZoneInfo("Europe/Istanbul")).strftime("%d.%m.%Y %H:%M:%S") if t else "—"
    metrics=[["Rol","Profil","Durum","Yanıt (sn)","Araç","Son yanıt (TSİ)"]]
    for a in s["agents"]:
        metrics.append([a["role"],a["used"] or "—",a["status"],a["latency"],a["calls"],clock(a["reply"])])
    events=[["Zaman (TSİ)","Gönderen","Olay","Açıklama"]]
    for e in s["events"]:
        detail=next((e.get(k) for k in ("gerekce","baslik","kaynak","yol","girdi","durum","karar","adaptor","neden") if e.get(k)),"")
        events.append([clock(datetime.fromisoformat(e["zaman"]).timestamp()),e.get("ajan","Çekirdek"),e["olay"],detail])
    from decimal import Decimal
    rows=[["İşlem","Döviz","Tutar (TL)","Analiz","Denetim","Tarih","Döviz tutarı","TCMB alış","Medyan TL","Çarpan","Sabit eşik TL","Eşik TL","Tutar − eşik TL","Kontrol","Ajan 2 gerekçesi","Kur değişimi","Ajan 3 gerekçesi","Aşım TL","Aşım (%)","Geçmiş işlem sayısı","Önceki kur","Piyasa sinyalleri","Eksik bilgiler","Nihai değerlendirme"]]
    def number(v):
        return None if v is None else float(v)
    for r in s["transactions"]:
        rows.append([r["islem_id"],r["doviz_cinsi"],r["tutar_try"]["deger"],r["analiz_sonucu"],r.get("denetim_etiketi","—"),
                     r.get("islem_zamani"),number(r["original"]),(r.get("referans_kur") or {}).get("deger"),
                     *[number(r[k]) for k in ("median","factor","fixed","limit","diff")],
                     r["control"],r.get("gerekce"),r["change"],r.get("denetim_gerekcesi"),
                     number(r["over"]),number(r["pct"]),r["previous"],r["prior"],r["signals"],r["missing"],r["final"]])
    status=next((h["status"] for h in s["history"] if h["id"]==s["session"]),"—")
    summary=[["Alan","Değer"],["Oturum",s["session"]],["Durum",status],["İşlem",len(rows)-1],
             ["Örneklem",s["events"][0].get("orneklem_sha256","—")],*s["counts"].items()]
    review=[rows[0]]+[r for r in rows[1:] if r[3]=="inceleme_gerekli"]
    summary[:0]=[["VBA Bankacılık","Multi-Agent Banking Intelligence"],["Kaynak","Sunum örneği, gerçek ACP kaydı değildir" if s.get("demo") else "Kayıtlı oturum"]]
    if len(rows)>1:
        for title,group in [("Hacim TL",rows),("İnceleme TL",review)]:
            summary.append([title,float(sum(Decimal(str(r[2])) for r in group[1:] if r[2] is not None))])
        for k,n in s["counts"].items():
            summary.append([k+" (%)",round(100*n/(len(rows)-1),2)])
    for r in s["data"].get("rates",[]):
        summary.append([r["doviz_cinsi"]+" / TRY · "+r["tarih"],r["alis_kuru_try"]["deger"]])
    z=s["summary"]
    summary += [["Başlangıç",clock(z["start"])],["Bitiş veya son kayıt",clock(z["stop"])],
                ["Süre (sn)",round((z["stop"] or s["now"])-z["start"],2)],
                ["Aktarımlar",len(z["transfers"])],["Doğrulanan eşikler",z["audit"]["thresholds"] or "—"],
                ["Kontrol kaydı",z["audit"]["count"] or "—"],["Denetim",s["data"].get("ajan3",{}).get("gerekce")]]
    for currency,stat in z["sample"].items():
        summary.extend([[currency+" "+k,stat[k]] for k in ("n","mean","low","median","high")])
    tasks=[["Rol","Tur","Başlangıç","Bitiş","Sonuç"]]+[[t["role"],t["turn"],clock(t["start"]),clock(t["end"]),t["result"]] for t in z["tasks"]]
    from collections import Counter
    summary.append(["Denetim kapsamı","Raporun onaylanması her işlemin uyumlu bulunduğu anlamına gelmez."])
    reasons=[["Ajan 2 inceleme gerekçesi","İşlem sayısı"]]+list(Counter(r[14] or "Gerekçe kaydı yok" for r in review[1:]).items())
    compare=[["İşlem","Ölçüm","TL"]]
    for row in review[1:]:
        if row[11] is not None and row[2] is not None:
            compare.extend([[row[0],"Tutar",row[2]],[row[0],"Eşik",row[11]]])
    return {"Özet":summary,"Görevler":tasks,"Performans":metrics,"Hata kayıtları":[["Hata"]]+[[x] for x in s["errors"]],
            "Olaylar":events,"İşlemler":rows,"İnceleme":review,"Gerekçeler":reasons,"Eşik karşılaştırması":compare}


def workbook(sheets, picture=None):
    buf=BytesIO()
    ns="http://schemas.openxmlformats.org/"
    main=ns+"spreadsheetml/2006/main"
    rel=ns+"officeDocument/2006/relationships"
    def relationships(items):
        return '<Relationships xmlns="'+ns+'package/2006/relationships">' + ''.join(
            f'<Relationship Id="rId{i}" Type="{rel}/{kind}" Target="{path}"/>' for i,(kind,path) in enumerate(items,1))+'</Relationships>'
    def cell(x):
        if isinstance(x,(int,float)):
            return f'<c><v>{x}</v></c>'
        value=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',str(x if x is not None else '—'))[:32767]
        return '<c t="inlineStr"><is><t>'+escape(value)+'</t></is></c>'
    with ZipFile(buf,"w",ZIP_DEFLATED) as z:
        types='<Types xmlns="'+ns+'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        book=f'<workbook xmlns="{main}" xmlns:r="{rel}"><sheets>'
        items=[]
        for i,(name,rows) in enumerate(sheets.items(),1):
            file=f'worksheets/sheet{i}.xml'
            types+=f'<Override PartName="/xl/{file}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            book+=f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>'
            items.append(("worksheet",file))
            widths=''.join(f'<col min="{j}" max="{j}" width="{min(80,max(14,max(len(str(v)) for v in col)+3))}" customWidth="1"/>' for j,col in enumerate(zip(*rows),1))
            lines=''.join('<row>'+''.join(map(cell,row))+'</row>' for row in rows)
            bars=[]
            def bar(ref,maximum,color):
                bars.append(f'<conditionalFormatting sqref="{ref}"><cfRule type="dataBar" priority="{len(bars)+1}"><dataBar minLength="0" maxLength="100"><cfvo type="num" val="0"/><cfvo type="num" val="{maximum}"/><color rgb="FF{color}"/></dataBar></cfRule></conditionalFormatting>')
            if name=="Gerekçeler" and len(rows)>1:
                bar(f"B2:B{len(rows)}",sum(r[1] for r in rows[1:]),"F3BD62")
            if name=="Eşik karşılaştırması":
                widths=widths.replace('max="3" width="14"', 'max="3" width="48"')
                for j in range(1,len(rows),2):
                    maximum=max(rows[j][2],rows[j+1][2])
                    if maximum>0:
                        bar(f"C{j+1}",maximum,"F3BD62")
                        bar(f"C{j+2}",maximum,"70C5A6")
            drawing=""
            if picture and name=="Grafikler":
                import struct
                width,height=struct.unpack(">II",picture[16:24])
                types+='<Default Extension="png" ContentType="image/png"/><Override PartName="/xl/drawings/stats.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>'
                drawing='<drawing r:id="rId1"/>'
                z.writestr(f'xl/worksheets/_rels/sheet{i}.xml.rels',relationships([("drawing","../drawings/stats.xml")]))
                z.writestr('xl/drawings/_rels/stats.xml.rels',relationships([("image","../media/stats.png")]))
                z.writestr('xl/media/stats.png',picture)
                z.writestr('xl/drawings/stats.xml',f"""<xdr:wsDr xmlns:xdr="{ns}drawingml/2006/spreadsheetDrawing" xmlns:a="{ns}drawingml/2006/main" xmlns:r="{rel}">
                <xdr:oneCellAnchor><xdr:from><xdr:col>0</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>1</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>
                <xdr:ext cx="{width*9525}" cy="{height*9525}"/>
                <xdr:pic><xdr:nvPicPr><xdr:cNvPr id="1" name="İstatistikler"/><xdr:cNvPicPr/></xdr:nvPicPr>
                <xdr:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>
                <xdr:spPr><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic>
                <xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>""")
            z.writestr('xl/'+file,f'<worksheet xmlns="{main}" xmlns:r="{rel}"><cols>{widths}</cols><sheetData>{lines}</sheetData>{"".join(bars)}{drawing}</worksheet>')
        z.writestr('xl/workbook.xml',book+'</sheets></workbook>')
        z.writestr('_rels/.rels',relationships([("officeDocument","xl/workbook.xml")]))
        z.writestr('xl/_rels/workbook.xml.rels',relationships(items))
        z.writestr('[Content_Types].xml',types+'<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/></Types>')
    return buf.getvalue()


def browser_export(s,kind):
    sheets=tables(s)
    if kind=="xlsx" and not s["transactions"]:
        return workbook(sheets)
    from playwright.sync_api import sync_playwright
    import shutil
    from pathlib import Path
    base=Path(__file__).resolve().parent
    with sync_playwright() as pw:
        browser=pw.chromium.launch(**({"executable_path": shutil.which("chromium")} if not Path(pw.chromium.executable_path).is_file() and shutil.which("chromium") else {}))
        page=browser.new_page()
        page.route("**/*",lambda route:route.abort())
        page.set_content('<!doctype html><meta charset="utf-8"><div id="print"></div>')
        page.add_style_tag(path=str(base/"studio.css"))
        page.add_script_tag(path=str(base/"visuals.js"))
        if kind=="xlsx":
            page.set_viewport_size({"width":1100,"height":900})
            sheets.update(page.evaluate("""raw=>{
                const rows=JSON.parse(raw)
                document.getElementById('print').innerHTML=bankingCharts(rows,rows.filter(review),true)
                return statSheets(rows)
            }""",json.dumps(s["transactions"],ensure_ascii=False)))
            sheets["Grafikler"]=[["VBA Bankacılık · "+s["session"]]]
            picture=page.locator(".statistics").screenshot(animations="disabled")
            browser.close()
            return workbook(sheets,picture)
        page.evaluate("raw => document.getElementById('print').innerHTML=report(JSON.parse(raw),true)",json.dumps({k:v for k,v in s.items() if k not in ("terminal","externalLines")},ensure_ascii=False))
        pdf=page.pdf(format="A4",print_background=True,margin=dict.fromkeys(["top","bottom","left","right"],"13mm"))
        browser.close()
        return pdf


def portable_export(s, kind):
    """Browser unavailable: use the project's existing matplotlib dependency."""
    from collections import Counter
    from statistics import mean, median, pvariance
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_pdf import PdfPages
    from textwrap import wrap

    sheets = tables(s)
    rows = [r for r in s["transactions"] if r["tutar_try"]["deger"] is not None]
    review = [r for r in rows if r["analiz_sonucu"] == "inceleme_gerekli"]
    def stats(group):
        vals = sorted(r["tutar_try"]["deger"] for r in group)
        if not vals:
            return []
        def q(p):
            at = (len(vals)-1)*p
            i = int(at)
            return vals[i]+(at-i)*(vals[min(i+1,len(vals)-1)]-vals[i])
        avg, var = mean(vals), pvariance(vals)
        sd = var**.5
        q1, q3 = q(.25), q(.75)
        iqr = q3-q1
        out = sum(v<q1-1.5*iqr or v>q3+1.5*iqr for v in vals)
        return [len(vals), avg, median(vals), sd, var, vals[0], vals[-1],
                mean(((v-avg)/sd)**3 for v in vals) if sd else None,q1,q3,iqr,out]
    names = ["İşlem","Ortalama","Medyan","Standart sapma","Varyans","Minimum","Maksimum",
             "Çarpıklık","Q1","Q3","Çeyrekler açıklığı","İstatistiksel aykırı"]
    units = ["adet","TL","TL","TL","TL²","TL","TL","","TL","TL","TL","adet"]
    a,b = stats(rows),stats(review)
    if a:
        sheets["İstatistikler"] = [["Ölçüm","Birim","Tüm işlemler","İnceleme"]] + [
            [name,unit,a[i],b[i] if b else None] for i,(name,unit) in enumerate(zip(names,units))]
        q1,q3,iqr=a[8:11]
        sheets["İstatistiksel aykırılar"]=[["İşlem","Tutar TL","Ajan 2 kararı"]]+[
            [r["islem_id"],r["tutar_try"]["deger"],r["analiz_sonucu"]] for r in rows
            if r["tutar_try"]["deger"]<q1-1.5*iqr or r["tutar_try"]["deger"]>q3+1.5*iqr]
        sheets["En yüksek incelemeler"]=[["İşlem","Tutar TL"]]+[
            [r["islem_id"],r["tutar_try"]["deger"]] for r in sorted(review,key=lambda r:r["tutar_try"]["deger"],reverse=True)[:10]]
    if kind == "xlsx":
        if not a:
            return workbook(sheets)
        figure = Figure(figsize=(10,4), facecolor="#0a2419")
        ax = figure.subplots()
        ax.boxplot([r["tutar_try"]["deger"] for r in rows],vert=False)
        ax.set_title("Tüm işlemler · TL"); ax.set_xlabel("TL")
        pic=BytesIO();figure.savefig(pic,format="png",dpi=110,bbox_inches="tight")
        sheets["Grafikler"] = [["İstatistikler · TL karşılığı"]]
        return workbook(sheets,pic.getvalue())
    output=BytesIO()
    # Readable Turkish fallback with distinct headers and wrapped table text.
    with PdfPages(output) as pdf:
        lines=[]
        def add(text):
            lines.extend(wrap(str(text),width=90) or [""])
        def page(title, content):
            fig=Figure(figsize=(8.27,11.69), facecolor="#0a2419")
            fig.text(.07,.95,"VBA Bankacılık",color="#42c993",fontsize=21,weight="bold")
            fig.text(.07,.922,"Multi-Agent Banking Intelligence",color="#c4ded1",fontsize=10)
            fig.text(.07,.879,title,color="#f5f7f4",fontsize=15,weight="bold")
            for j,line in enumerate(content):
                fig.text(.07,.846-j*.021,line,color="#f5f7f4",fontsize=9, family="DejaVu Sans")
            fig.text(.07,.04,"Örnek oturum · gerçek ACP kanıtı değildir" if s.get("demo") else s["session"],
                     color="#a3b8ae",fontsize=9)
            pdf.savefig(fig)
        for title in ("Özet","Görevler","İstatistikler","İnceleme","Olaylar"):
            lines=[]
            for row in sheets.get(title, []):
                if title=="İnceleme":
                    add(" · ".join(str(v if v is not None else "—") for v in row[:5]))
                else:
                    add(" · ".join(str(v if v is not None else "—") for v in row))
            for i in range(0,len(lines),37):
                page(title,lines[i:i+37])
    return output.getvalue()


def export(s,kind):
    if s["data"].get("invalid") or (s["summary"]["status"]=="onay" and not s["summary"]["complete"]):
        raise ValueError("Kanıt doğrulanamadı. Rapor dışa aktarılamaz.")
    # Main launch installs Playwright Chromium; this fallback also works offline
    # without a browser on presentation computers.
    try:
        return browser_export(s,kind)
    except (ImportError, OSError):
        return portable_export(s,kind)
    except Exception as exc:
        if type(exc).__module__.startswith("playwright"):
            return portable_export(s,kind)
        raise
