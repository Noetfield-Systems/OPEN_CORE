"""Build a Cloudflare Python Worker from the existing MOS source, not a new engine.

Usage: python deploy/cloudflare/prepare.py BUILD_DIR CANARY_HOST SOURCE_SHA
Generated files stay outside the repository. The official domain is not changed.
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
dest = pathlib.Path(sys.argv[1]).resolve()
host = sys.argv[2]
sha = sys.argv[3]
if not re.fullmatch(r"mos-open-core-edge\.[a-z0-9-]+\.workers\.dev",host) or not re.fullmatch(r"[0-9a-f]{40}",sha):
    raise SystemExit("Unexpected release identity")
if dest.exists():
    raise SystemExit("Use a new build directory")
dest.mkdir(parents=True)
src=dest/"src"
src.mkdir()
pkg=src/"machines_open_core"
shutil.copytree(ROOT/"machines_open_core",pkg,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
shutil.copytree(ROOT/"web",dest/"public")
# Embed only immutable, versioned source data; no runtime dependence on local files.
examples={p.stem:json.loads(p.read_text()) for p in (ROOT/"examples").glob("*.json")}
spec=json.loads((pkg/"spec.json").read_text())
(src/"embedded_data.py").write_text("EXAMPLES="+repr(examples)+"\nINDEX="+repr((ROOT/"web/index.html").read_text())+"\nLLMS="+repr((ROOT/"web/llms.txt").read_text())+"\n")
(pkg/"embedded_spec.py").write_text("SPEC="+repr(spec)+"\n")
def change(s,old,new):
    if s.count(old)!=1:
        raise RuntimeError("Source contract changed: "+old[:80])
    return s.replace(old,new,1)
p=pkg/"__init__.py"
s=p.read_text()
s=change(s,'SPEC=json.loads(files(__package__).joinpath("spec.json").read_text(encoding="utf-8"))',"from .embedded_spec import SPEC")
p.write_text(s)
# Provider-specific I/O adaptation; preserve REST, schemas, tool registry and MCP SDK.
s=(ROOT/"app.py").read_text()
s=change(s,"from starlette.concurrency import run_in_threadpool","from embedded_data import EXAMPLES, INDEX, LLMS\nasync def run_in_threadpool(fn,*args,**kwargs):\n    return fn(*args,**kwargs)")
s=change(s,'allowed_hosts=["mos.noetfield.com"','allowed_hosts=['+repr(host)+',"mos.noetfield.com"')
s=change(s,'allowed_origins=["https://mos.noetfield.com"','allowed_origins=['+repr("https://"+host)+',"https://mos.noetfield.com"')
s=change(s,'    manager=new_manager()\n    app.state.mcp_manager=manager\n    async with manager.run():\n        yield','    yield')
s=change(s,'        manager=scope["app"].state.mcp_manager','        manager=new_manager()\n        async with manager.run():\n            await self.handle(manager,scope,receive,send)\n    async def handle(self,manager,scope,receive,send):')
for name in ("health","catalog","example","llms","discovery","page"):
    s=change(s,"\ndef "+name+"(","\nasync def "+name+"(")
s=change(s,'json.loads((ROOT/"examples"/(names[machine]+".json")).read_text())','EXAMPLES[names[machine]]')
s=change(s,'(ROOT/"web"/"llms.txt").read_text()','LLMS')
s=change(s,'(ROOT/"web"/"index.html").read_text()','INDEX')
s=change(s,'await run_in_threadpool(forward_adoption,event)','await forward_adoption(event)')
s=change(s,'app.mount("/assets",StaticFiles(directory=ROOT/"web"/"assets"),name="assets")','')
s=change(s,'"public_controls":"bounded-v1"','"public_controls":"bounded-v1","runtime":"cloudflare-python","source_sha":'+repr(sha))
# Release identity and optional analytics pause for the hosted Worker.
s=s.replace('"version":"0.1.0a3"','"version":"0.1.0a4","engine_version":"0.1.0a3"')
s=s.replace('version="0.1.0a3"','version="0.1.0a4"')
s=s.replace('"runtime":"cloudflare-python"','"runtime":"cloudflare-python","adoption_status":"paused"')
s=change(s,'    try:\n        return JSONResponse(await forward_adoption(event),headers={"Cache-Control":"no-store"})\n    except Exception:\n        raise HTTPException(503,"Analytics temporarily unavailable") from None','    return JSONResponse({"ok":False,"status":"paused"},headers={"Cache-Control":"no-store"})')
html=(ROOT/"web/index.html").read_text().replace("Optional usage analytics: off","Optional usage analytics: temporarily unavailable")
html=html.replace('<button class="outline" id="mos-analytics-manage">Privacy preferences</button>','<a href="/privacy">Privacy</a>')
html=html.replace("<h2>Optional usage analytics</h2>","<h2>Optional usage analytics</h2><p>Central browser analytics is paused on this release. No browser adoption events are collected here. Local usage counters and voluntary feedback remain available.</p>")
html=html.replace('<script src="/assets/adoption.js" defer></script>','')
html=re.sub(r'<aside class="mos-analytics-banner"[^>]*>.*?</aside>',"",html,flags=re.S)
(src/"embedded_data.py").write_text("EXAMPLES="+repr(examples)+"\nINDEX="+repr(html)+"\nLLMS="+repr((ROOT/"web/llms.txt").read_text())+"\n")
(dest/"public"/"assets"/"adoption.js").write_text('"use strict";window.mosTrack=()=>{};\n')

(src/"app.py").write_text(s)
p=pkg/"adoption.py"
s=p.read_text()
s=change(s,"import urllib.request","import asyncio\nfrom js import fetch, Object\nfrom pyodide.ffi import to_js")
s=change(s,"def forward(event: AdoptionEvent):","async def forward(event: AdoptionEvent):")
start=s.index("    req=urllib.request.Request(")
end=s.index('    if result.get("ok")',start)
s=s[:start]+'''    async def send():
        response=await fetch("https://platform.noetfield.com/api/analytics/event",to_js({"method":"POST","body":json.dumps(body),"headers":{"Content-Type":"application/json","Accept":"application/json","User-Agent":"MOS-adoption-proxy/1"},"redirect":"error"},dict_converter=Object.fromEntries))
        if response.status!=200:
            print("MOS_ANALYTICS_UPSTREAM_HTTP",int(response.status),flush=True)
            raise RuntimeError("Analytics unavailable")
        return json.loads((await response.text())[:4096])
    try:
        result=await asyncio.wait_for(send(),timeout=8)
    except Exception as exc:
        print("MOS_ANALYTICS_FAILURE_TYPE",type(exc).__name__,flush=True)
        raise RuntimeError("Analytics unavailable") from None
'''+s[end:]
p.write_text(s)
(src/"entry.py").write_text('''"""Native Cloudflare entry; ASGI keeps the existing application and MCP SDK."""
from urllib.parse import urlsplit
import time, hashlib
from workers import WorkerEntrypoint, Response, asgi
from pyodide.ffi import to_js
from js import Object
from app import app

# Per-isolate guard complements the regional approximate provider limiter.
# Bounded ephemeral keys; no persistent identifiers or request contents.
_bursts={}
_window=-1
def local_allow(ip):
    global _window
    window=int(time.time())//60
    if window!=_window:
        _bursts.clear()
        _window=window
    key=hashlib.sha256(ip.encode()).digest()
    if key not in _bursts and len(_bursts)>=4096:
        return True
    count=_bursts.get(key,0)
    if count>=60:return False
    _bursts[key]=count+1
    return True

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        path=urlsplit(request.url).path
        if path.startswith("/assets/"):
            return await self.env.ASSETS.fetch(request)
        if request.method=="POST" and (path=="/mcp" or path.startswith("/api/")):
            limit=2048 if path=="/api/adoption/event" else 262144
            length=request.headers.get("content-length")
            if length is not None:
                try:
                    if int(length)>limit or int(length)<0:return Response.json({"detail":"Payload too large"},status=413)
                except (ValueError,TypeError):return Response.json({"detail":"Invalid content length"},status=400)
            ip=request.headers.get("cf-connecting-ip") or "local"
            result=await self.env.MOS_RATE_LIMIT.limit(to_js({"key":str(ip)},dict_converter=Object.fromEntries))
            if not result.success or not local_allow(str(ip)):return Response.json({"detail":"Rate limited"},status=429,headers={"Retry-After":"60"})
        return await asgi.fetch(app,request,self.env)
''')
config={
    "name":"mos-open-core-edge",
    "main":"src/entry.py",
    "compatibility_date":"2026-09-18",
    "compatibility_flags":["python_workers"],
    "workers_dev":True,
    "preview_urls":False,
    "assets":{"directory":"./public","binding":"ASSETS","run_worker_first":True},
    "vars":{"MOS_RELEASE_OWNER":"Noetfield-Systems/OPEN_CORE","MOS_SOURCE_SHA":sha},
    "ratelimits":[{"name":"MOS_RATE_LIMIT","namespace_id":"1850462371","simple":{"limit":60,"period":60}}],
    "observability":{"enabled":False}
}
(dest/"wrangler.jsonc").write_text(json.dumps(config,indent=2)+"\n")
(dest/"pyproject.toml").write_text("""[project]
name = "mos-cloudflare-runtime"
version = "0.1.0"
requires-python = ">=3.14,<3.15"
dependencies = ["fastapi==0.165.1", "mcp==1.30.0", "jsonschema==4.26.0"]
[dependency-groups]
dev = ["workers-py==1.17.9", "workers-runtime-sdk==1.9.7"]
""")
# Reject generator syntax errors before any cloud deployment.
for p in src.rglob("*.py"):
    compile(p.read_text(),str(p),"exec")
print("MOS_CF_BUILD_PREPARED",sha,host)
