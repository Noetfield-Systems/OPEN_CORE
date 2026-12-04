"""Public remote acceptance from outside the hosting platform."""
import json,time,urllib.request,os
BASE=os.environ.get("MACHINES_PUBLIC_BASE","https://mos.noetfield.com")
assert BASE in ("https://mos.noetfield.com","https://machines-open-core.vercel.app")
print("PUBLIC_BASE",BASE)
def request(path,body=None,headers=None):
    h={"Accept":"application/json",**(headers or {})}
    if body is not None:h["Content-Type"]="application/json"
    req=urllib.request.Request(BASE+path,data=None if body is None else json.dumps(body).encode(),headers=h)
    with urllib.request.urlopen(req,timeout=20) as r:return json.loads(r.read())
for attempt in range(12):
    try:
        health=request("/api/health")
        if health["version"]=="0.1.0a5" and health["machines"]==6 and health.get("quote_check") is True and health.get("public_controls")=="bounded-v1" and health.get("source_sha")==os.environ.get("GITHUB_SHA",health.get("source_sha")):break
    except Exception:pass
    time.sleep(10)
else:raise RuntimeError("Expected production version/source identity not available")
h={"Accept":"application/json, text/event-stream"}
init=request("/mcp",{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"public-release-smoke","version":"1"}}},h)
h["MCP-Protocol-Version"]=init["result"]["protocolVersion"]
listed=request("/mcp",{"jsonrpc":"2.0","id":2,"method":"tools/list"},h)["result"]["tools"]
assert len(listed)==6
for i,t in enumerate(listed,3):
    name=t["name"];data=request("/api/examples/"+name)
    rest=request("/api/run/"+name,{"inputs":data})["result"]
    rpc=request("/mcp",{"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":name,"arguments":data}},h)["result"]
    assert not rpc.get("isError"),rpc
    assert json.loads(rpc["content"][0]["text"])==rest,name
    assert rpc["structuredContent"]==rest,name
    print("PUBLIC_REST_MCP_MATCH",name)
print("PUBLIC_PROTOCOL_ACCEPTANCE 6/6")

r=request("/api/quote-check",{"text":"A. B.","quotes":["A.","B.","C."]})
assert r["found"]==2 and r["failed"]==1 and r["quotes"][0]["location"]["line"]==1
print("PUBLIC_QUOTE_CHECK 2 found / 1 rejected")
source="The source requires probable cause before issuance."
q="The source requires reasonable suspicion before issuance."
r=request("/api/quote-check",{"text":source,"quotes":[q],"suggestions":True})
assert r["found"]==0 and r["quotes"][0]["status"]=="not_found"
assert "probable cause" in r["quotes"][0]["nearby_passage"]["passage"]
print("PUBLIC_EVIDENCE_DIFF_PASS",health.get("source_sha"))
for path in ("catalog","docs","benchmarks","playground","privacy","terms"):
    with urllib.request.urlopen(BASE+"/"+path,timeout=15) as response:
        html=response.read().decode()
        assert response.status==200 and '<section id="'+path+'">' in html and '<section id="home" hidden>' in html,path
print("PUBLIC_ROUTE_SELECTION_PASS")
