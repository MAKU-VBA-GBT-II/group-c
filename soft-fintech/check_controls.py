"""Exercise isolation, pause, resume and stop in a dedicated server instance."""
from pathlib import Path
import os
import sys
import json
import tempfile
import time
import subprocess
import re
import urllib.request
import server
from urllib.parse import urlparse

def main():
    temp=tempfile.mkdtemp(prefix="acp-proof-",dir=server.BASE/"checks")
    print("Test oturumu:",Path(temp).name)
    run(temp)


def run(temp):
    code="import server,sys;server.STORE=server.Path(sys.argv[1]);s=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);s.host='127.0.0.1:'+str(s.server_port);print(s.host,flush=True);s.serve_forever()"
    child=subprocess.Popen([sys.executable,"-B","-c",code,temp],cwd=server.BASE,stdout=subprocess.PIPE)
    live=False
    try:
        url="http://"+child.stdout.readline().decode().strip()
        assert urlparse(url).hostname=="127.0.0.1"
        token=re.search(rb'name="token" content="(\w+)"',urllib.request.urlopen(url).read())[1].decode()
        def request(action,payload=None):
            req=urllib.request.Request(url+'/'+action,headers={"X-Center":token},
                data=json.dumps(payload).encode() if payload is not None else None)
            return json.load(urllib.request.urlopen(req,timeout=20))
        start={"profiles":["codex"]*3,"target":"all","fallback":""}
        request("start",start)
        live=True
        state=request("state")
        ident={"id":state["id"]}
        request("pause",ident)
        assert request("state")["paused"]
        request("resume",ident)
        assert not request("state")["paused"]
        for _ in range(30):
            state=request("state")
            if any(e["olay"]=="session/prompt" for e in state["events"]) or not state["running"]:
                break
            time.sleep(1)
        print("ACP:",state["agents"][0]["session"],"errors:",state["errors"],flush=True)
        assert state["agents"][0]["session"]
        request("restart",dict(start,**ident))
        other=request("state")
        assert ident["id"]!=other["id"]
        request("stop",{"id":other["id"]})
        assert not request("state")["running"]
        live=False
        print("start, ACP session, pause, resume, restart, stop OK")
    finally:
        if live:
            s=request("state")
            if s["running"]:
                request("stop",{"id":s["id"]})
        child.terminate()
        child.wait()

if __name__=="__main__":
    (server.BASE/"checks").mkdir(exist_ok=True)
    main()
