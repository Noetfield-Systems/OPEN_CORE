"""Bounded boundary acceptance on the dedicated MOS candidate only.

No concurrent traffic or automatic retries. One heavy REST and MCP call per
machine, then a capped sequential rate-limit probe. Synthetic input only.
"""
import hashlib,json,pathlib,sys,time,urllib.request,urllib.error
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from machines_open_core import invoke
BASE=sys.argv[1].rstrip("/")
assert urlsplit(BASE).scheme=="https" and urlsplit(BASE).hostname=="mos-open-core-edge.sina-kazemnezhad-ca.workers.dev" and not urlsplit(BASE).path and not urlsplit(BASE).username
LIMIT=262144
def encode(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
opener=urllib.request.build_opener(NoRedirect())
def post(path,payload,pad=False):
    data=encode(payload)
    size=len(data)
    if pad:
        assert size<=LIMIT,(path,size)
        data+=b" "*(LIMIT-size)
    start=time.monotonic()
    req=urllib.request.Request(BASE+path,data=data,headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream","User-Agent":"MOS-boundary-QA"})
    try:
        with opener.open(req,timeout=20) as res:status=res.status;raw=res.read(5_000_000);headers=res.headers
    except urllib.error.HTTPError as err:status=err.code;raw=err.read(4096);headers=err.headers
    elapsed=round((time.monotonic()-start)*1000)
    try:obj=json.loads(raw)
    except ValueError:obj={}
    return status,obj,elapsed,size,len(data),headers
s="Verified public fixture. "+"x"*261700
cases={
 "quote_integrity":{"text":s,"quote":"Verified public fixture.","expected_sha256":hashlib.sha256(s.encode()).hexdigest()},
 "parse_document":{"url":"https://example.org/fixture","media_type":"text/html","text":"<p>Public é evidence.</p>"*7800},
 "entity_candidates":{"records":[{"id":str(i),"name":"a"*49,"legal_id":str(i),"jurisdiction":"QA"} for i in range(80)],"threshold":0.8},
 "vector_retrieval":{"query":[1]*256,"vectors":[[1 if j==i%256 else 0 for j in range(256)] for i in range(500)],"limit":100},
 "outreach_signal_review":{"as_of":"2026-12-03","rows":[{"id":str(i),"relationship":"buyer","signals":[{"id":"s","kind":"buyer_request","scope":"named_workflow","source_ref":"synthetic:"+str(i),"observed_on":"2026-12-01","status":"active"}]} for i in range(1000)]},
 "opportunity_cost":{"founder_hour_value_usd":"50","rows":[{"id":str(i),"source_refs":["synthetic:"+str(i)],"conditional_net_cash_usd":"1000","founder_hours":"2","incremental_execution_cost_usd":"10","scenario_probability":"0.5","days_to_cash":7} for i in range(1000)]}
}
# Avoid assuming any maximum schema dimension fits the shared wire budget.
def rpc(i,method,params):return {"jsonrpc":"2.0","id":i,"method":method,"params":params}
def mcp(name,data):return rpc(4,"tools/call",{"name":name,"arguments":data})
init=post("/mcp",rpc(1,"initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"boundary-qa","version":"1"}}))
assert init[0]==200 and "result" in init[1]
failures=[]
for name,data in cases.items():
    if name in ("vector_retrieval","outreach_signal_review","opportunity_cost"):
        k="vectors" if name=="vector_retrieval" else "rows"
        while len(encode(mcp(name,data)))>LIMIT:data[k].pop()
    # Local result from the same engine is an independent parity oracle, not an accuracy benchmark.
    expected=invoke(name,data)
    for transport,path,payload in (("rest","/api/run/"+name,{"inputs":data}),("mcp","/mcp",mcp(name,data))):
        try:
            status,out,ms,semantic_bytes,wire_bytes,_=post(path,payload,True)
            if transport=="rest":actual=out.get("result")
            else:actual=out.get("result",{}).get("structuredContent")
            ok=status==200 and actual==expected
            print("MOS_BOUNDARY",json.dumps({"machine":name,"transport":transport,"status":status,"ms":ms,"json_bytes":semantic_bytes,"wire_bytes":wire_bytes,"parity":ok}),flush=True)
            if not ok:failures.append(name+":"+transport)
        except (OSError,ValueError) as exc:
            print("MOS_BOUNDARY_FAILURE",name,transport,type(exc).__name__,flush=True)
            failures.append(name+":"+transport)
# Probe within a single fixed minute when practical; no traffic to the official domain.
# Native rate limits are regional and approximate. Keep the hard 75-request cap.
# A genuine 429 must carry the limiter-specific response, not an unrelated error.
phase=time.time()%60
if phase>10:time.sleep(60-phase+1)
start=time.monotonic();window=int(time.time())//60;statuses={};pops=set();denial=False
for i in range(75):
    if time.monotonic()-start>45 or int(time.time())//60!=window:break
    code,obj,_,_,_,headers=post("/api/quote-check",{"text":"","quotes":[]})
    statuses[code]=statuses.get(code,0)+1
    ray=headers.get("CF-Ray","")
    if "-" in ray:pops.add(ray.rsplit("-",1)[1])
    if code==429:
        denial=obj.get("detail")=="Rate limited" and headers.get("Retry-After")=="60"
        break
    if code!=400:break
print("MOS_RATE_PROBE",json.dumps({"statuses":statuses,"elapsed_s":round(time.monotonic()-start,2),"observed_pops":sorted(pops),"same_fixed_minute":int(time.time())//60==window,"limiter_denial":denial}),flush=True)
assert not failures,failures
assert denial,"Expected limiter-specific HTTP 429 not observed within bounded probe; acceptance incomplete"
