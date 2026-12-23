"""Oturum kayıtlarına yazılan metinlerde yol ve kimlik bilgilerini maskele."""

import os
import re


def guvenli_ortam(ortam):
    sonlar = (
        "API_KEY", "APIKEY", "AUTH_TOKEN", "ACCESS_TOKEN", "API_TOKEN",
        "ADMIN_KEY", "SECRET_ACCESS_KEY", "SESSION_TOKEN", "BEARER_TOKEN",
    )
    return {k: v for k, v in ortam.items() if not k.upper().endswith(sonlar)}


GIZLI_AD = re.compile(
    r"(?i)(?:api[_-]?key|access[_-]?key|private[_-]?key|credential|token|secret|password|passwd|authorization|cookie)"
)
KIMLIK = re.compile(
    r"""(?ix)
    (\b(?:authorization|cookie|set-cookie)\s*:\s*)[^\r\n]+
    | (\b(?:bearer|basic)\s+)[A-Za-z0-9._~+/=-]+
    | (\b[\w-]*(?:api[_-]?key|token|secret|password|passwd)[\w-]*["']?\s*(?:[:=]|(?<=\w)\s)\s*)
      (?:"[^"\r\n]*"|'[^'\r\n]*'|[^\s,;]+)
    """
)
ANAHTAR = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{12,}|AKIA[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{25,})\b")
EPOSTA = re.compile(r"(?i)\b[\w.%+-]+@[\w.-]+\.[a-z]{2,}\b")
URL = re.compile(r"""(?i)https?://[^\s<>"']+""")
DOSYA_URI = re.compile(r"""(?i)file://[^\s<>"']+""")
OZEL_ANAHTAR = re.compile(
    r"-----BEGIN [^-\r\n]*PRIVATE KEY-----.*?-----END [^-\r\n]*PRIVATE KEY-----",
    re.DOTALL,
)
MUTLAK_YOL = re.compile(
    r"""(?ix)
    (?P<tirnak>["'])(?:[a-z]:[\\/]|\\\\|/(?=[^/]))[^"'\r\n]+(?P=tirnak)
    | (?<![\w/:.])(?:[a-z]:[\\/]+|\\\\)[^\s"'<>|;,]+
    | (?<![\w/:.])/(?:[^\s/"'<>|;,]+/)*[^\s/"'<>|;,]+
    """
)
KULLANICI_YOLU = re.compile(
    r"""(?ix)
    (?:[a-z]:[\\/]+users[\\/]+|(?<![\w/:])/(?:users|home)[/])
    [^/\\\r\n"'<>|;,]+(?=[/\\])
    """
)


def depo_yolunu_kisalt(metin, kok):
    parcalar = re.split(r"[\\/]+", str(kok).rstrip("/\\"))
    desen = r"[\\/]+".join(map(re.escape, parcalar))
    bayrak = re.IGNORECASE if os.name == "nt" else 0
    return re.sub(desen + r"(?=$|[\\/\s\"'])", ".", metin, flags=bayrak)


def kayit_verisini_temizle(deger, kok, ortam=None):
    gizli_degerler = sorted({
        deger for anahtar, deger in (os.environ if ortam is None else ortam).items()
        if GIZLI_AD.search(anahtar) and len(deger) >= 6
    }, key=len, reverse=True)

    def temizle(veri):
        if isinstance(veri, dict):
            return {
                temizle(anahtar): "[gizli]" if GIZLI_AD.search(anahtar) else temizle(icerik)
                for anahtar, icerik in veri.items()
            }
        if isinstance(veri, (list, tuple)):
            return [temizle(icerik) for icerik in veri]
        if not isinstance(veri, str):
            return veri
        for gizli in gizli_degerler:
            veri = veri.replace(gizli, "[gizli]")
        veri = depo_yolunu_kisalt(veri, kok)
        veri = OZEL_ANAHTAR.sub("[gizli]", veri)
        veri = KIMLIK.sub(lambda es: next(grup for grup in es.groups() if grup is not None)
                        + "[gizli]", veri)
        veri = ANAHTAR.sub("[gizli]", veri)
        veri = DOSYA_URI.sub("[yerel-yol]", veri)

        def yerel_metin(yazi):
            yazi = EPOSTA.sub("[e-posta]", yazi)
            yazi = KULLANICI_YOLU.sub("[kullanıcı-yolu]", yazi)
            return MUTLAK_YOL.sub("[yerel-yol]", yazi)

        parcalar = []
        konum = 0
        for adres in URL.finditer(veri):
            parcalar.append(yerel_metin(veri[konum:adres.start()]))
            sema, kalan = adres.group().split("://", 1)
            kalan = re.split(r"[?#]", kalan, maxsplit=1)[0]
            yetki, ayrac, yol = kalan.partition("/")
            parcalar.append(sema + "://" + yetki.rsplit("@", 1)[-1] + ayrac
                            + EPOSTA.sub("[e-posta]", yol))
            konum = adres.end()
        parcalar.append(yerel_metin(veri[konum:]))
        return "".join(parcalar)

    return temizle(deger)
