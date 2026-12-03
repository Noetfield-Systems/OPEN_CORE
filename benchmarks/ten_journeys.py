"""Live user-journey audit. Synthetic roles and inputs; NOT human participants."""
import hashlib,json,time,os
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE="https://machines-open-core.vercel.app"
OUT=Path("user-audit");OUT.mkdir(exist_ok=True)
results=[]
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def invoke(page,name,inputs):
    r=page.request.post(BASE+"/api/run/"+name,data={"inputs":inputs},timeout=20000)
    assert r.ok,(r.status,r.text()[:300])
    return r.json()["result"]
def visit(page,path):
    r=page.goto(BASE+path,wait_until="domcontentloaded")
    assert r and r.ok
def playground(page,name,data):
    visit(page,"/playground?machine="+name)
    page.wait_for_function("document.getElementById('input').value.length > 20")
    page.locator("#input").fill(json.dumps(data))
    page.locator("#run").click()
    page.wait_for_function("document.getElementById('runstatus').textContent.startsWith('Completed')")
    return json.loads(page.locator("#output").inner_text())["result"]
def researcher(p):
    text="The trial did not establish effectiveness. A previous pilot reported 12% improvement."
    r=playground(p,"quote_integrity",{"text":text,"quote":"12% improvement","expected_sha256":digest(text)})
    bad=invoke(p,"quote_integrity",{"text":text,"quote":"The trial proved effectiveness.","expected_sha256":digest(text)})
    assert r["local_integrity"] and not bad["local_integrity"]
    return "PARTIAL",{"literal_match":r["local_integrity"],"fabricated_quote_rejected":not bad["local_integrity"],"semantic_entailment_available":False}
def document(p):
    visit(p,"/playground")
    p.wait_for_function("document.getElementById('input').value.length > 20")
    p.locator("#local-file").set_input_files({"name":"report.html","mimeType":"text/html","buffer":b"<h1>Report</h1><p>Gross revenue rose 12%.</p><script>secret()</script>"})
    p.wait_for_function("document.getElementById('file-status').textContent.includes('Loaded locally')")
    p.locator("#run").click()
    p.wait_for_function("document.getElementById('runstatus').textContent.startsWith('Completed')")
    r=json.loads(p.locator("#output").inner_text())["result"]
    assert "secret()" not in r["text"] and "Gross revenue rose 12%." in r["text"]
    q=invoke(p,"quote_integrity",{"text":r["text"],"quote":"Gross revenue rose 12%.","expected_sha256":r["text_sha256"]})
    assert q["local_integrity"]
    return "PASS",{"normalized_text":r["text"],"script_removed":True,"chained_quote_check":True,"manual_or_api_chaining":True}
def entity(p):
    r=playground(p,"entity_candidates",{"records":[{"id":"a","name":"Acme Holdings","legal_id":"101","jurisdiction":"US"},{"id":"b","name":"Acme Holdings","legal_id":"102","jurisdiction":"US"}]})
    assert r["automatic_merges"]==0 and r["pairs"][0]["disposition"]=="DISTINCT_OR_CONFLICT_REVIEW"
    return "PASS",{"disposition":r["pairs"][0]["disposition"],"automatic_merges":0,"external_registry_lookup":False}
def rag(p):
    r=playground(p,"vector_retrieval",{"query":[1,0],"vectors":[[0,1],[1,0],[.8,.2]],"limit":2})
    assert [x["index"] for x in r["matches"]]==[1,2]
    return "PARTIAL",{"ranked_indices":[x["index"] for x in r["matches"]],"requires_precomputed_embeddings":True}
def sales(p):
    def s(id,kind,date,status="active"):return {"id":id,"kind":kind,"scope":"named_workflow","source_ref":"synthetic:"+id,"observed_on":date,"status":status}
    r=playground(p,"outreach_signal_review",{"as_of":"2026-12-03","rows":[{"id":"a","relationship":"buyer","signals":[s("1","buyer_request","2026-12-01")]},{"id":"b","relationship":"buyer","signals":[s("2","buyer_request","2026-12-01"),s("3","need_resolved","2026-12-02")]},{"id":"c","relationship":"buyer","signals":[s("4","buyer_request","2026-06-01")]}]})
    levels=[x["signal_level"] for x in r["rows"]]
    assert levels==["SPECIFIC_PURCHASE_SIGNAL","COUNTEREVIDENCE","INSUFFICIENT_SIGNAL"]
    assert not any(x["buyer_confirmed"] for x in r["rows"])
    return "PARTIAL",{"levels":levels,"raw_email_classification":False,"buyer_confirmation":False}
def founder(p):
    def row(id,cash,hours,prob):return {"id":id,"source_refs":["synthetic:"+id],"conditional_net_cash_usd":cash,"founder_hours":hours,"incremental_execution_cost_usd":"10","scenario_probability":prob}
    r=playground(p,"opportunity_cost",{"founder_hour_value_usd":"50","rows":[row("A","1000","2","0.5"),row("B","600","1","0.5"),row("C","10000","1",None)]})
    assert [x["id"] for x in r["rows"]]==["A","B","C"] and r["rows"][0]["scenario_net_value_usd"]=="390" and r["rows"][2]["scenario_net_value_usd"] is None
    return "PASS",{"ranked":[x["id"] for x in r["rows"]],"net_values":[x["scenario_net_value_usd"] for x in r["rows"]],"probability_calibrated":False}
def agent(p):
    visit(p,"/connect")
    assert p.locator("#endpoint").input_value()==BASE+"/mcp"
    h={"Accept":"application/json, text/event-stream","Content-Type":"application/json"}
    def rpc(i,method,params=None):
        b={"jsonrpc":"2.0","id":i,"method":method}
        if params is not None:b["params"]=params
        res=p.request.post(BASE+"/mcp",headers=h,data=b)
        assert res.ok,(res.status,res.text()[:200])
        d=res.json();assert "result" in d,d
        return d["result"]
    init=rpc(1,"initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"journey-audit","version":"1"}})
    h["MCP-Protocol-Version"]=init["protocolVersion"]
    tools=rpc(2,"tools/list")["tools"]
    result=rpc(3,"tools/call",{"name":"quote_integrity","arguments":{"text":"Hello","quote":"Hello","expected_sha256":digest("Hello")}})
    assert len(tools)==6 and json.loads(result["content"][0]["text"])["local_integrity"]
    return "PASS",{"protocol":init["protocolVersion"],"tools":len(tools),"call_success":True,"named_client_tested":False}
def novice(p):
    visit(p,"/")
    p.locator("#demo-run").click()
    p.wait_for_function("document.getElementById('demo-state').textContent.startsWith('Completed')")
    assert json.loads(p.locator("#demo-output").inner_text())["local_integrity"]
    dims=p.evaluate("({w:innerWidth,h:innerHeight,scroll:document.documentElement.scrollWidth,runY:document.getElementById('demo-run').getBoundingClientRect().top+scrollY,ctaY:document.querySelector('.hero-copy .primary').getBoundingClientRect().top+scrollY})")
    assert dims["scroll"]<=dims["w"]+1
    return "PARTIAL",{"mobile_viewport":dims,"first_demo_success":True,"requires_scroll_to_demo":dims["runY"]>dims["h"],"plain_language_form":False}
def academic(p):
    visit(p,"/playground")
    p.wait_for_function("document.getElementById('input').value.length > 20")
    p.locator("#local-file").set_input_files({"name":"paper.pdf","mimeType":"application/pdf","buffer":b"%PDF-1.4 synthetic test"})
    p.wait_for_function("document.getElementById('file-status').textContent.includes('Unsupported')")
    return "BLOCKED",{"observed_message":p.locator("#file-status").inner_text(),"pdf_upload":False,"epub_upload":False}
def ops(p):
    visit(p,"/connections")
    body=p.locator("#connections").inner_text()
    assert "Gmail" in body and "Salesforce" in body and "Direct account OAuth" in body
    return "BLOCKED",{"provider_guides_visible":True,"direct_oauth":False,"account_data_read":False}
cases=[("researcher",researcher),("document_analyst",document),("crm_data_steward",entity),("rag_engineer",rag),("sales_operator",sales),("founder",founder),("mcp_developer",agent),("mobile_first_time_user",novice),("academic_pdf_reader",academic),("gmail_crm_operator",ops)]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for name,fn in cases:
        ctx=browser.new_context(viewport={"width":390,"height":844} if name=="mobile_first_time_user" else {"width":1440,"height":900})
        page=ctx.new_page();page.set_default_timeout(20000);errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        start=time.perf_counter()
        try:
            status,evidence=fn(page)
        except Exception as e:
            status,evidence="ERROR",{"error":str(e)[:1000]}
        elapsed=round(time.perf_counter()-start,2)
        try:page.screenshot(path=str(OUT/(name+".png")),full_page=True,animations="disabled",timeout=10000)
        except Exception:pass
        row={"role":name,"status":status,"elapsed_seconds":elapsed,"evidence":evidence,"page_errors":errors,"human_participant":False}
        results.append(row);print("JOURNEY "+json.dumps(row,ensure_ascii=False),flush=True);ctx.close()
    browser.close()
(OUT/"results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False))
print("AUDIT_SUMMARY "+json.dumps({s:sum(r["status"]==s for r in results) for s in ["PASS","PARTIAL","BLOCKED","ERROR"]}),flush=True)
