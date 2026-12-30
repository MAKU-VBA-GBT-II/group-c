"""Mevcut canlı demo oturumunu çevrimdışı doğrula. Panele veri göndermez."""
import argparse
import json
from datetime import datetime
from pathlib import Path

from canli import ROOT, SAMPLE, chain, verified


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(folder):
    folder = folder.resolve()
    check(folder.parent == ROOT / "runs", "runs altındaki oturum klasörünü seçin.")
    events = [json.loads(line) for line in (folder / "oturum.jsonl").read_text(encoding="utf-8").splitlines()]
    check(events and events[0].get("tam_hesaplama_denetimi"), "Tam denetim kaydı bulunamadı.")
    check(events[0].get("orneklem_sha256") == chain.dosya_ozeti(SAMPLE), "SAML-D özeti uyuşmuyor.")
    outputs, roles, sessions = {}, {}, set()
    for event in events:
        name = event["olay"]
        role = event.get("ajan")
        if name == "ajan_basladi":
            for field in ("girdi", "piyasa", "banka"):
                if event.get(field):
                    check(outputs.get(event[field]) == event[field + "_sha256"], "Girdi özeti uyuşmuyor.")
            roles[role] = {"start": datetime.fromisoformat(event["zaman"]), "allowed": set()}
        elif name == "session/new":
            session = event["acp_oturum"]
            check(session and session not in sessions, "Ayrı ACP oturumu doğrulanamadı.")
            sessions.add(session)
            roles[role]["session"] = session
        elif name == "session/prompt":
            check(roles[role].get("session"), "Görev öncesinde ACP oturumu eksik.")
            roles[role]["prompt"] = True
        elif name == "izin_karari" and event["karar"] == "izin":
            roles[role]["allowed"].add(event["arac_id"])
        elif name in ("ara_dosya", "sentetik_demo_banka"):
            data = verified(folder, event)
            outputs[event["yol"]] = event["sha256"]
            if name == "sentetik_demo_banka":
                check(data["adet"] == 500, "500 banka işlemi bekleniyor.")
                print("SAML-D", data["adet"])
                continue
            state = roles[role]
            check(state.get("prompt") and event["arac_id"] in state["allowed"], "İzinli görev eşleşmedi.")
            elapsed = (datetime.fromisoformat(event["zaman"]) - state["start"]).total_seconds()
            print(role, Path(event["yol"]).name, round(elapsed, 1), "sn", data.get("dagilim", ""))
            if role == "ajan1":
                check(data.get("veri_turu") == "canli", "Canlı piyasa verisi eksik.")
            if Path(event["yol"]).name.startswith("rapor-"):
                check(data.get("adet") == 500 and data.get("hesaplama_sinirlari") == [],
                      "Rapor tam denetim koşullarını sağlamıyor.")
    end = events[-1]
    check(end["olay"] == "zincir_bitti" and end.get("durum") == "onay" and
          end.get("rapor") in outputs and set(roles) == set(chain.ROLLER), "Tamamlanmış onay yok.")
    print("Doğrulandı.", len(sessions), "ayrı ACP oturumu.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oturum", type=Path)
    try:
        audit(parser.parse_args().oturum)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, str(exc) + "\n")
