"""Example integration: verify quotations against the cited source, before publishing.
Local execution only. Uses the existing MACHINES quote checker; not a new engine.
Usage: python examples/research_agent_gate.py examples/research-agent-bundle.json
Exit 0: all quotes found in their cited sources; 1: failed; 2: invalid bundle.
"""
import json,sys
from pathlib import Path
from machines_open_core.quote_check import check_quotes

def gate(bundle):
    sources=bundle["sources"]
    citations=bundle["citations"]
    if not isinstance(sources,dict) or not isinstance(citations,list) or not 1<=len(citations)<=100:
        raise ValueError("Expected source mapping and 1–100 citations")
    rows=[]
    for c in citations:
        source_id=c["source_id"]
        quote=c["quote"]
        if not isinstance(source_id,str) or not isinstance(quote,str) or not quote.strip():
            raise ValueError("Invalid citation")
        if source_id not in sources:
            rows.append({"source_id":source_id,"status":"missing_source","location":None})
            continue
        source=sources[source_id]
        r=check_quotes(source["text"],[quote],source.get("expected_sha256"))
        rows.append({"source_id":source_id,**r["quotes"][0],"source_sha256":r["source_sha256"],"digest_origin":r["digest_origin"]})
    return {"checked":len(rows),"failed":sum(r["status"]!="found" for r in rows),"citations":rows,"limitation":"Literal containment in the cited supplied snapshot only; not source authenticity, semantic support, or claim truth."}

if __name__=="__main__":
    try:
        if len(sys.argv)!=2:raise ValueError("Supply one bundle JSON path")
        result=gate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        sys.exit(1 if result["failed"] else 0)
    except (ValueError,KeyError,TypeError,OSError) as e:
        print("Invalid bundle: "+str(e),file=sys.stderr);sys.exit(2)
