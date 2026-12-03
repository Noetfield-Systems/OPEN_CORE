"""Fixed synthetic correctness suite, not semantic or market validation."""
import json,hashlib,time,statistics
from machines_open_core.quote_check import check_quotes
cases=[
 ("exact","Revenue grew 12%.","Revenue grew 12%.",True),
 ("altered_number","Revenue grew 12%.","Revenue grew 21%.",False),
 ("altered_negation","Did not establish efficacy.","Did establish efficacy.",False),
 ("case_change","Hello World","hello world",False),
 ("unicode","درآمد ۱۲٪ رشد کرد","درآمد ۱۲٪ رشد کرد",True),
 ("unicode_digit_change","درآمد ۱۲٪ رشد کرد","درآمد ۲۱٪ رشد کرد",False),
 ("line_break","first\nsecond","first second",False),
 ("punctuation","Revenue grew.","Revenue grew!",False),
 ("repeated","abc abc","abc",True),
 ("context_limit","No causal evidence. A prior study found 12%.","A prior study found 12%.",True),
 ("emoji","😀\nhello","hello",True),
 ("empty_absent","one","two",False),
]
results=[];elapsed=[]
for id,text,quote,expected in cases:
    start=time.perf_counter_ns();r=check_quotes(text,[quote]);elapsed.append((time.perf_counter_ns()-start)/1e6)
    got=r["quotes"][0]["status"]=="found"
    baseline=quote in text
    assert got==expected==baseline,id
    if got:
        loc=r["quotes"][0]["location"];assert text[loc["start"]:loc["end"]]==quote,id
    results.append({"case":id,"expected":expected,"result":got,"stdlib_baseline":baseline})
mismatch=check_quotes("hello",["hello"],"0"*64)
assert mismatch["quotes"][0]["status"]=="digest_mismatch"
print(json.dumps({"fixture":"fixed synthetic cases","cases":len(cases),"matched_expected":len(results),"stdlib_agreement":len(results),"digest_mismatch_rejected":True,"median_local_ms":statistics.median(elapsed),"semantic_accuracy_measured":False,"results":results},ensure_ascii=False))
