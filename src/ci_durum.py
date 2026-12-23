"""Yalnız bu paketin commit'ine ait çapraz işletim sistemi sonuçlarını oku."""
import json
import re
import subprocess
from urllib.request import Request, urlopen

API = "https://api.github.com/repos/MAKU-VBA-GBT-II/group-c/actions"
SISTEMLER = {"ubuntu-latest":"Linux", "macos-latest":"macOS", "windows-latest":"Windows"}


def surum(kok):
    belge = kok / "docs/surum.txt"
    if (kok / ".git").exists():
        def git(*args):
            return subprocess.check_output(["git", *args],cwd=kok,timeout=4,
                                           stderr=subprocess.DEVNULL,text=True).strip()
        if git("status","--porcelain","--untracked-files=no"):
            return None
        sha = git("rev-parse","HEAD")
    else:
        sha = belge.read_text(encoding="ascii").strip() if belge.is_file() else ""
    return sha if re.fullmatch("[0-9a-f]{40}",sha) else None


def getir(yol):
    istek = Request(API + yol,headers={"Accept":"application/vnd.github+json","User-Agent":"Group-C-demo"})
    with urlopen(istek,timeout=6) as response:
        return json.load(response)


def ci_durum(kok):
    try:
        sha = surum(kok)
        if not sha:
            return {}
        kosular = getir("/workflows/capraz-os-test.yml/runs?head_sha="+sha+"&per_page=10")
        run = next((r for r in kosular["workflow_runs"] if r["head_sha"]==sha),None)
        if not run:
            return {}
        jobs = getir(f"/runs/{int(run['id'])}/jobs?filter=latest&per_page=100")
        sonuc = {}
        for j in jobs["jobs"]:
            if j.get("head_sha")!=sha:
                continue
            for key,os_ad in SISTEMLER.items():
                if key not in j["name"]:
                    continue
                sonuc[os_ad] = {"success":"Başarılı","failure":"Başarısız","cancelled":"İptal edildi",
                                "timed_out":"Zaman aşımı","skipped":"Atlandı"}.get(j.get("conclusion"),
                                "Devam ediyor" if j["status"]=="in_progress" else "Doğrulanmadı")
        return {"sha":sha,"id":int(run["id"]),"sonuclar":sonuc}
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError):
        return {}
