"""Only observes and starts the demo. It never grants agent permissions."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import time
import json
import sys
import os
path=Path("checks")
path.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    page=b.new_page(viewport={"width":1366,"height":768})
    page.on("pageerror",lambda e:print("ERROR",str(e),flush=True))
    page.goto("http://127.0.0.1:8795/studio")
    page.set_default_timeout(10000)
    page.locator(".node").first.wait_for()
    page.click("#fullscreen")
    page.evaluate("""() => {
      window.packets=[]
      new MutationObserver(changes=>changes.forEach(c=>c.addedNodes.forEach(n=>{
        if(n.nodeName==='circle'&&n.dataset.event)packets.push([n.dataset.session,n.dataset.event])
      }))).observe(document.getElementById("routes"),{childList:true})
    }""")
    page.click("#start")
    old=None
    for _ in range(600):
        page.wait_for_timeout(1500)
        state=page.evaluate("""()=>({id:s.session,live:s.running,full:!!document.fullscreenElement,packets,
          agents:s.agents.map(a=>a.status),count:s.events.length,permit:!$('permit').hidden,view:tab,
          height:document.documentElement.scrollHeight,width:document.documentElement.scrollWidth,
          graphs:['times','tools','activity','tasks','sample'].map(id=>$(id).querySelectorAll('i,svg').length)})""")
        if state!=old:
            print(json.dumps(state,ensure_ascii=False),flush=True)
            old=state
            page.screenshot(path=path/("live-"+state["view"]+".png"))
        if not state["live"] and state["view"]=="report":
            break
    b.close()
