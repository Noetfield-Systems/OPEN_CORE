import hashlib,json,time,statistics
from machines_open_core import invoke
results=[]
for i in range(100):
    text=f"synthetic document {i}";digest=hashlib.sha256(text.encode()).hexdigest();expected=i%2==0;start=time.perf_counter_ns()
    r=invoke("quote_integrity",{"text":text,"quote":text if expected else "missing","expected_sha256":digest});results.append((r["local_integrity"]==expected,time.perf_counter_ns()-start))
print(json.dumps({"fixture":"synthetic","cases":len(results),"correct":sum(r[0] for r in results),"median_ms":statistics.median(r[1] for r in results)/1e6,"independent":False}))
