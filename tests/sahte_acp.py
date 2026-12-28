"""Yerel ACP test adaptörü. Kaynak ağ istekleri ve model çağrıları yapmaz."""

import json
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


def oku(metot=None):
    mesaj = json.loads(sys.stdin.readline())
    assert mesaj["jsonrpc"] == "2.0"
    if metot:
        assert mesaj["method"] == metot
    return mesaj


def yaz(**mesaj):
    print(json.dumps({"jsonrpc": "2.0", **mesaj}), flush=True)


def sonuc(istek, **alanlar):
    yaz(id=istek["id"], result=alanlar)


def bildirim(oturum, **update):
    yaz(method="session/update", params={"sessionId": oturum, "update": update})


def bulten_uret(cikti, bayat):
    sys.path.insert(0, str(Path.cwd() / "src"))
    from ajan1_topla import normalize_tcmb, publish

    gun = datetime.now(ZoneInfo("Europe/Istanbul")).date() - timedelta(days=10 if bayat else 1)
    kurlar = "".join(
        f'<Currency CurrencyCode="{kod}"><Unit>1</Unit><ForexBuying>40</ForexBuying></Currency>'
        for kod in ("USD", "EUR")
    )
    xml = f'<Tarih_Date Tarih="{gun:%d.%m.%Y}">{kurlar}</Tarih_Date>'
    data = normalize_tcmb(xml, enforce_freshness=not bayat)
    for offset in range(1, 5):
        day = gun - timedelta(days=offset)
        prior = xml.replace(gun.strftime("%d.%m.%Y"), day.strftime("%d.%m.%Y"))
        data["kurlar"].extend(normalize_tcmb(prior, enforce_freshness=False)["kurlar"])
    publish(Path(cikti), data)


def main():
    senaryo = sys.argv[1]
    istek = oku("initialize")
    assert istek["params"]["protocolVersion"] == 1
    sonuc(istek, protocolVersion=1, agentInfo={"name": "sahte-acp", "version": "1"})
    istek = oku("session/new")
    assert Path(istek["params"]["cwd"]).resolve() == Path.cwd().resolve()
    oturum = "yerel-test"
    sonuc(istek, sessionId=oturum)
    istek = oku("session/prompt")
    assert istek["params"]["sessionId"] == oturum
    istem = istek["params"]["prompt"][0]["text"]
    eslesme = re.search(r"(?m)^(.+) (src/ajan[123]_[a-z0-9_]+\.py) (.+)$", istem)
    assert eslesme, istem
    python_metni, betik, arguman_metni = eslesme.groups()
    python = shlex.split(python_metni, posix=os.name != "nt")[0].strip('"')
    assert Path(python).resolve() == Path(sys.executable).resolve()
    argumanlar = shlex.split(arguman_metni)
    komut = [python, betik, *argumanlar]
    arac = {"toolCallId": "yerel-komut", "title": "Çevrimdışı rol betiği", "kind": "execute",
            "rawInput": {"command": komut}}
    bildirim(oturum, sessionUpdate="tool_call", status="pending", **arac)
    yaz(id=50, method="session/request_permission", params={
        "sessionId": oturum, "toolCall": {"toolCallId": arac["toolCallId"]}, "options": [
            {"kind": "allow_once", "optionId": "izin"},
            {"kind": "reject_once", "optionId": "red"},
        ],
    })
    izin = oku()
    assert izin["id"] == 50
    if izin["result"]["outcome"].get("optionId") != "izin":
        sonuc(istek, stopReason="cancelled")
        return

    if betik == "src/ajan1_topla.py":
        if senaryo == "sinir" and "-t0." not in arguman_metni:
            assert "--red" in argumanlar
        bulten_uret(argumanlar[argumanlar.index("--cikti") + 1], senaryo == "sinir")
        kod = 0
    else:
        surec = subprocess.run(komut, capture_output=True, text=True, encoding="utf-8", timeout=20)
        kod = surec.returncode
        assert kod in (0, 2), (surec.stdout, surec.stderr)
    bildirim(oturum, sessionUpdate="tool_call_update", status="completed",
             rawOutput={"exit_code": kod}, **arac)
    bildirim(oturum, sessionUpdate="agent_message_chunk",
             content={"type": "text", "text": "Çevrimdışı adım tamamlandı."})
    sonuc(istek, stopReason="end_turn")
    assert sys.stdin.read() == ""


if __name__ == "__main__":
    main()
