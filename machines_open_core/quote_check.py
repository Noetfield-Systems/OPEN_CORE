"""Batch quotation containment using the existing quote_integrity instrument."""
import argparse
import hashlib
import re
from difflib import SequenceMatcher
import json
import sys
from pathlib import Path
from .core import quote_integrity

def nearest_passage(text, quote):
    """Bounded lexical suggestion; never a verified match or truth assessment."""
    tokens=re.findall(r"\S+",quote)
    if not 3<=len(tokens)<=80:return None
    # Token offsets retain original source spelling and line information.
    words=list(re.finditer(r"\S+",text[:250000]))
    if not words:return None
    target=[t.casefold() for t in tokens]
    anchors={t for t in target if len(t)>=4}
    candidates=[]
    for i,w in enumerate(words):
        if w.group().casefold() in anchors:
            for j,t in enumerate(target):
                if t==w.group().casefold():
                    start=max(0,i-j)
                    if start not in candidates:candidates.append(start)
                    if len(candidates)>=120:break
        if len(candidates)>=120:break
    best=None
    for start in candidates:
        for size in sorted({max(1,len(tokens)-1),len(tokens),len(tokens)+1}):
            chunk=words[start:start+size]
            if not chunk:continue
            original=[w.group() for w in chunk]
            matcher=SequenceMatcher(None,target,[t.casefold() for t in original],autojunk=False)
            score=matcher.ratio()
            if best is not None and score<=best["similarity"]:continue
            if score<0.55:continue
            # Diff is quote -> supplied source; original spelling retained.
            diff=SequenceMatcher(None,tokens,original,autojunk=False)
            changes=[{"operation":op,"quote":" ".join(tokens[a:b]),"source":" ".join(original[c:d])} for op,a,b,c,d in diff.get_opcodes() if op!="equal"]
            best={"similarity":score,"passage":text[chunk[0].start():chunk[-1].end()],"line":text.count("\n",0,chunk[0].start())+1,"start":chunk[0].start(),"changes":changes,"limitation":"Bounded lexical suggestion, not necessarily the closest passage or intended source."}
    return best

def check_quotes(text, quotes, expected_sha256=None, *, suggestions=False):
    if not isinstance(text,str) or not text or len(text)>1000000:
        raise ValueError("Source must be nonempty text, at most 1 million characters")
    if not isinstance(quotes,list) or not 1<=len(quotes)<=30:
        raise ValueError("Provide 1 to 30 quotations")
    if any(not isinstance(q,str) or not q.strip() or len(q)>10000 for q in quotes):
        raise ValueError("Each quotation must be nonblank text, at most 10000 characters")
    digest=hashlib.sha256(text.encode("utf-8")).hexdigest()
    if expected_sha256 is not None and (not isinstance(expected_sha256,str) or len(expected_sha256)!=64 or any(c not in "0123456789abcdef" for c in expected_sha256)):
        raise ValueError("Expected SHA-256 must contain 64 lowercase hex characters")
    expected=expected_sha256 if expected_sha256 is not None else digest
    rows=[]
    for q in quotes:
        result=quote_integrity(text,q,expected)
        pos=text.find(q)
        location=None
        if pos>=0:
            end=pos+len(q)
            location={"start":pos,"end":end,"line":text.count("\n",0,pos)+1,
                      "before":text[max(0,pos-100):pos],"match":text[pos:end],"after":text[end:end+100]}
        row={"quote":q,"status":"found" if result["local_integrity"] else "digest_mismatch" if not result["digest_matches"] else "not_found","location":location,"normalized_match":result["normalized_quote_matches"]}
        if suggestions and row["status"]=="not_found" and len(quotes)<=5:row["nearby_passage"]=nearest_passage(text,q)
        rows.append(row)
    found=sum(r["status"]=="found" for r in rows)
    return {"source_sha256":digest,"digest_origin":"caller_supplied" if expected_sha256 is not None else "computed_from_supplied_text","digest_matches":digest==expected,"checked":len(rows),"found":found,"failed":len(rows)-found,"quotes":rows,"limitations":["Exact containment only, not semantic support or source authenticity. A digest computed from the input is not independent provenance.","Offsets are Unicode code-point indices; only the first exact occurrence is shown."]}

def main():
    p=argparse.ArgumentParser(description="Check quotations before publication. Exit 1 if any exact quotation fails.")
    p.add_argument("source",type=Path,nargs="?");p.add_argument("quotes",type=Path,nargs="?",help="JSON array of strings");p.add_argument("--expected-sha256");p.add_argument("--demo",action="store_true",help="Run a built-in synthetic example; exit 0 if expected results are observed")
    args=p.parse_args()
    if args.demo:
        if args.source or args.quotes or args.expected_sha256:
            p.error("--demo cannot be combined with source, quotes or digest")
        r=check_quotes("Quarterly update (synthetic example)\nRevenue grew 12% year over year.\nOperating costs fell 4%.",["Revenue grew 12% year over year.","Operating costs fell 4%.","Revenue grew 21% year over year."])
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return 0 if (r["found"],r["failed"])==(2,1) else 1
    if not args.source or not args.quotes:
        p.error("source and quotes are required unless --demo is used")
    try:
        r=check_quotes(args.source.read_bytes().decode("utf-8"),json.loads(args.quotes.read_text(encoding="utf-8")),args.expected_sha256)
    except (ValueError,OSError,UnicodeError) as e:
        print(str(e),file=sys.stderr);return 2
    print(json.dumps(r,ensure_ascii=False,indent=2))
    return 1 if r["failed"] else 0

if __name__=="__main__":raise SystemExit(main())
