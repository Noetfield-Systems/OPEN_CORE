"use strict";
(()=>{
const by=id=>document.getElementById(id);
const source=by("qc-source"),quotes=by("qc-quotes"),run=by("qc-run"),status=by("qc-status"),results=by("qc-results");
if(!run)return;
let last=null;
function node(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
async function check(){
    run.disabled=true;by("qc-sample").disabled=true;by("qc-export").disabled=true;last=null;results.replaceChildren();status.textContent="Checking quotations…";
    try{
        const input={text:source.value,quotes:quotes.value.split(/\r?\n/).filter(q=>q.trim())};
        const res=await fetch("/api/quote-check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(input)});
        const data=await res.json();
        if(!res.ok)throw Error(typeof data.detail==="string"?data.detail:"Check failed");
        last=data;status.textContent=data.found+" of "+data.checked+" found · "+data.failed+" failed";
        for(const row of data.quotes){
            const card=node("article","qc-result "+row.status);
            card.append(node("strong","qc-verdict",row.status==="found"?"FOUND":row.status==="not_found"?"NOT FOUND":"DIGEST MISMATCH"),node("p","qc-quote",row.quote));
            if(row.location){const context=node("div","qc-context");context.append(node("span","",row.location.before),node("mark","",row.location.match),node("span","",row.location.after));card.append(node("small","","First exact occurrence · line "+row.location.line),context)}
            else card.append(node("small","",row.normalized_match?"Normalized match only; exact quotation absent.":"No exact occurrence in the supplied source."));
            results.append(card);
        }
        by("qc-export").disabled=false;
    }catch(e){status.textContent=e.message;results.append(node("p","notice","Check the source, quotation lines and connection, then retry."))}
    finally{run.disabled=false;by("qc-sample").disabled=false}
}
run.onclick=check;
by("qc-sample").onclick=()=>{source.value="Quarterly update (synthetic example)\nRevenue grew 12% year over year.\nOperating costs fell 4%.\nThe report does not establish the cause of either change.";quotes.value="Revenue grew 12% year over year.\nOperating costs fell 4%.\nRevenue grew 21% year over year.";check()};
by("qc-export").onclick=()=>{if(!last)return;const u=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=u;a.download="quote-check.json";a.click();URL.revokeObjectURL(u)};
const demo=by("qc-hero");if(demo)demo.onclick=()=>{location.href="/quote-check?demo=1"};
if(location.pathname==="/quote-check"&&new URLSearchParams(location.search).get("demo")==="1")by("qc-sample").click();
})();
