"""Compare actual worker REST/MCP responses to the original Python SDK."""
import argparse
import json
import pathlib
import sys
import time
import urllib.request
import urllib.error
from urllib.parse import urlsplit

ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from machines_open_core import invoke, TOOLS

p=argparse.ArgumentParser()
p.add_argument("base")
p.add_argument("sha")
p.add_argument("--analytics",action="store_true")
args=p.parse_args()
base=args.base.rstrip("/")
parsed=urlsplit(base)
assert not parsed.username and not parsed.password and not parsed.query and not parsed.fragment
assert (parsed.scheme=="https" and parsed.hostname in ("mos.noetfield.com","mos-open-core-edge.sina-kazemnezhad-ca.workers.dev") and parsed.port is None and not parsed.path) or base=="http://127.0.0.1:8787"
names={"quote_integrity":"quote","outreach_signal_review":"signals","opportunity_cost":"economics","parse_document":"parse_document","entity_candidates":"entity_candidates","vector_retrieval":"vector_retrieval"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect())
def request(path,body=None,headers=None,status=200,raw=False):
    h={"Accept":"application/json","User-Agent":"mos-cloudflare-parity-qa",**(headers or {})}
    if body is not None:h["Content-Type"]="application/json"
    payload=None if body is None else body if isinstance(body,bytes) else json.dumps(body).encode()
    req=urllib.request.Request(base+path,data=payload,headers=h)
    try:
        with opener.open(req,timeout=20) as r:
            assert r.status==status,(path,r.status)
            data=r.read(2_000_000)
    except urllib.error.HTTPError as e:
        assert e.code==status,(path,e.code,status)
        data=e.read(4096)
    return data if raw else json.loads(data)
for attempt in range(20):
    try:
        h=request("/api/health")
        if h.get("source_sha")==args.sha:break
    except Exception:
        pass
    time.sleep(2)
else:raise RuntimeError("Cloudflare source release not available")
assert h["runtime"]=="cloudflare-python" and h["machines"]==len(TOOLS) and h["public_controls"]=="bounded-v1"
assert h["version"]=="0.1.0a5" and h["adoption_status"]=="paused"
print("MOS_CF_SOURCE_PASS",args.sha,flush=True)
for path in ("/","/connect","/catalog","/privacy","/terms","/quote-check","/docs"):
    html=request(path,raw=True)
    assert ('<section id="'+(path.strip("/") or "home")+'">').encode() in html,path
assert b"https://mos.noetfield.com/mcp" in request("/llms.txt",raw=True)
assert len(request("/assets/site.js",raw=True))>1000
assert len(request("/api/machines")["machines"])==len(TOOLS)
assert "paths" in request("/api/openapi.json")
h={"Accept":"application/json, text/event-stream"}
def rpc(id,method,params=None):
    d={"jsonrpc":"2.0","id":id,"method":method}
    if params is not None:d["params"]=params
    r=request("/mcp",d,h)
    assert "error" not in r,method
    return r["result"]
init=rpc(1,"initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"mos-cloudflare-parity-qa","version":"1"}})
h["MCP-Protocol-Version"]=init["protocolVersion"]
listed=rpc(2,"tools/list")["tools"]
assert {t["name"] for t in listed}==set(TOOLS)
for i,t in enumerate(listed,3):
    name=t["name"]
    assert t["annotations"]["readOnlyHint"] is True and t["annotations"]["destructiveHint"] is False
    data=json.loads((ROOT/"examples"/(names[name]+".json")).read_text())
    assert request("/api/examples/"+name)==data,name
    expected=invoke(name,data)
    rest=request("/api/run/"+name,{"inputs":data})["result"]
    out=rpc(i,"tools/call",{"name":name,"arguments":data})
    assert not out.get("isError"),name
    assert out["structuredContent"]==json.loads(out["content"][0]["text"])==rest==expected,name
    print("MOS_CF_REST_MCP_PARITY",name,flush=True)
marker="MOS_SYNTHETIC_INVALID_INPUT_9876"
invalid=rpc(20,"tools/call",{"name":"quote_integrity","arguments":{"text":marker,"quote":marker,"expected_sha256":marker}})
assert invalid.get("isError") is True and marker not in json.dumps(invalid),"MCP error redaction failed"
print("MOS_CF_MCP_ERROR_REDACTION_PASS",flush=True)
r=request("/api/quote-check",{"text":"A. B.","quotes":["A.","C."]})
assert r["found"]==1 and r["failed"]==1
request("/api/run/quote_integrity",b"x"*262145,status=413)
request("/api/adoption/event",{"event":"page_view"},headers={"Origin":"https://unrelated.example"},status=403)
if args.analytics:
    r=request("/api/adoption/event",{"event":"qa_probe","page":"/quote-check","channel":"direct","browser_id":"00000000000000000000000000000001"},headers={"Origin":"https://mos.noetfield.com"})
    assert r=={"ok":False,"status":"paused"}
    assert b"mos-analytics-allow" not in request("/",raw=True)
    assert b"window.mosTrack=()=>{}" in request("/assets/adoption.js",raw=True)
    print("MOS_CF_ANALYTICS_PAUSED_NO_COLLECTION",flush=True)
    assert request("/api/quote-check",{"text":"After optional pause.","quotes":["After optional pause."]})["found"]==1
print("MOS_CF_PARITY_PASS",base,flush=True)
