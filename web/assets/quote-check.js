"use strict";
(()=>{
const by=id=>document.getElementById(id);
const source=by("qc-source"),quotes=by("qc-quotes"),run=by("qc-run"),status=by("qc-status"),results=by("qc-results");
if(!run)return;
const sampleText="Quarterly update (synthetic example)\nRevenue grew 12% year over year.\nOperating costs fell 4%.\nThe report does not establish the cause of either change.";
const sampleQuotes="Revenue grew 12% year over year.\nOperating costs fell 4%.\nRevenue grew 21% year over year.";
const key="machines.quote-check.counts.v1",remember=by("qc-remember"),localCount=by("qc-local-count");
const empty=()=>({runs:0,own_runs:0,days:[]});
let counts=empty(),session=empty(),last=null,lastRun=null,busy=false,loadSeq=0;
try{
  const saved=JSON.parse(localStorage.getItem(key)||"null");
  if(saved&&Number.isSafeInteger(saved.runs)&&saved.runs>=0&&Number.isSafeInteger(saved.own_runs)&&saved.own_runs>=0&&saved.own_runs<=saved.runs&&Array.isArray(saved.days)){
    counts={runs:saved.runs,own_runs:saved.own_runs,days:saved.days.filter(d=>typeof d==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(d)).slice(-90)};remember.checked=true;
  }
}catch{}
function store(){if(remember.checked){try{localStorage.setItem(key,JSON.stringify(counts))}catch{remember.checked=false;counts=empty()}}}
function summary(){localCount.textContent=remember.checked?"Browser-only counts: "+counts.runs+" successful runs · "+counts.own_runs+" own-source runs · "+counts.days.length+" distinct UTC days.":"Session only: "+session.runs+" successful runs · "+session.own_runs+" own-source runs. No persistent tracking."}
function increment(c,mode){c.runs++;if(mode==="own_source")c.own_runs++;const day=new Date().toISOString().slice(0,10);if(!c.days.includes(day))c.days.push(day);c.days=c.days.slice(-90)}
remember.onchange=()=>{if(remember.checked){counts={...session,days:[...session.days]};store()}else{try{localStorage.removeItem(key)}catch{}counts=empty()}summary()};
by("qc-reset-count").onclick=()=>{try{localStorage.removeItem(key)}catch{}remember.checked=false;counts=empty();session=empty();summary()};
summary();
function node(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
function invalidate(){last=null;lastRun=null;by("qc-export").disabled=true;if(by("qc-export-html"))by("qc-export-html").disabled=true;by("qc-elapsed").textContent="";results.replaceChildren(node("p","","Inputs changed. Run the check to inspect the result."));status.textContent="Ready to check."}
source.addEventListener("input",invalidate);quotes.addEventListener("input",invalidate);
const answer=by("qc-answer"), extraction=by("qc-extract-status");
function suggest(){
    if(busy)return;
    const input=answer.value.slice(0,20000);
    const candidates=[];
    const add=t=>{const q=t.trim();if(q.length>=3&&q.length<=10000&&!candidates.includes(q)&&candidates.length<30)candidates.push(q)};
    for(const m of input.matchAll(/“([^”\n]+)”|"([^"\n]+)"|«([^»\n]+)»/g))add(m[1]||m[2]||m[3]);
    for(const line of input.split(/\r?\n/))if(/^\s*>\s+/.test(line))add(line.replace(/^\s*>\s+/,""));
    if(!candidates.length){extraction.textContent="No explicit quotations found. Add quotations manually; paraphrases are not checked.";return}
    quotes.value=candidates.join("\n");invalidate();
    extraction.textContent=candidates.length+" suggestions. Review and edit before checking; no source attribution inferred.";
}
by("qc-extract").onclick=suggest;
by("qc-public-sample").onclick=()=>{
    ++loadSeq;source.value="The right of the people to be secure in their persons, houses, papers, and effects, against unreasonable searches and seizures, shall not be violated, and no Warrants shall issue, but upon probable cause, supported by Oath or affirmation, and particularly describing the place to be searched, and the persons or things to be seized.";
    answer.value="Illustrative altered answer (not a recorded model output): The Fourth Amendment says “no Warrants shall issue, but upon reasonable suspicion, supported by Oath or affirmation”.";
    by("qc-file").value="";by("qc-file-status").replaceChildren(node("span","","Public US Bill of Rights, Fourth Amendment — "),Object.assign(node("a","","National Archives transcript"),{href:"https://www.archives.gov/founding-docs/bill-of-rights-transcript",target:"_blank",rel:"noopener noreferrer"}));
    suggest();
};
by("qc-own").onclick=()=>{++loadSeq;source.value="";quotes.value="";answer.value="";extraction.textContent="Review suggested wording before checking.";by("qc-file").value="";by("qc-file-status").textContent="Paste a public passage or import a text file.";invalidate();source.focus()};
by("qc-file").onchange=async()=>{const seq=++loadSeq,file=by("qc-file").files[0];if(!file)return;try{if(!/\.(txt|md)$/i.test(file.name)||file.size>120000)throw Error("Choose a TXT or Markdown file under 120 KB.");const data=await file.text();if(seq!==loadSeq||busy)return;source.value=data;invalidate();by("qc-file-status").textContent="Loaded in this browser. Review before running."}catch(e){if(seq===loadSeq)by("qc-file-status").textContent=e.message}};
function setBusy(v){busy=v;for(const id of ["qc-run","qc-sample","qc-own","qc-file","qc-source","qc-quotes","qc-answer","qc-extract","qc-public-sample"])by(id).disabled=v;}
async function check(){
    if(busy)return;++loadSeq;setBusy(true);by("qc-export").disabled=true;if(by("qc-export-html"))by("qc-export-html").disabled=true;last=null;lastRun=null;results.replaceChildren();status.textContent="Checking quotations…";by("qc-elapsed").textContent="";
    const input={text:source.value,quotes:quotes.value.split(/\r?\n/).filter(q=>q.trim()),suggestions:true};
    const mode=source.value===sampleText&&quotes.value===sampleQuotes?"sample":"own_source";
    const start=performance.now();
    window.mosTrack?.("run_start",{machine:"quote_check",mode});
    try{
        if(!input.text.trim()||!input.quotes.length)throw Error("Add source text and at least one quotation.");
        if(input.quotes.length>30)throw Error("Check up to 30 quotations at a time.");
        const body=JSON.stringify(input);
        if(new TextEncoder().encode(body).length>262144)throw Error("Source and quotations exceed the 256 KiB hosted limit. Use a shorter passage or the local CLI.");
        const res=await fetch("/api/quote-check",{method:"POST",headers:{"Content-Type":"application/json"},body});
        const data=await res.json();
        if(!res.ok)throw Error(typeof data.detail==="string"?data.detail:"Check failed");
        last=data;lastRun={mode,outcome:"success",elapsed_ms:Math.round(performance.now()-start),checked:data.checked,found:data.found,failed:data.failed};
        window.mosTrack?.("run_success",{machine:"quote_check",mode,latency:lastRun.elapsed_ms<1000?"under_1s":lastRun.elapsed_ms<5000?"1_to_5s":"over_5s"});
        increment(session,mode);if(remember.checked){increment(counts,mode);store()}summary();
        status.textContent=data.found+" of "+data.checked+" found · "+data.failed+" failed";
        by("qc-elapsed").textContent=(lastRun.elapsed_ms/1000).toFixed(2)+" s · round trip";
        for(const row of data.quotes){
            const card=node("article","qc-result "+row.status);
            card.append(node("strong","qc-verdict",row.status==="found"?"FOUND":row.status==="not_found"?"NOT FOUND":"DIGEST MISMATCH"),node("p","qc-quote",row.quote));
            if(row.location){const context=node("div","qc-context");context.append(node("span","",row.location.before),node("mark","",row.location.match),node("span","",row.location.after));card.append(node("small","","First exact occurrence · line "+row.location.line),context)}
            else card.append(node("small","",row.normalized_match?"Normalized match only; exact quotation absent.":"No exact occurrence in the supplied source."));
            if(row.nearby_passage){
                const p=row.nearby_passage;
                card.append(node("small","","Possible nearby wording · lexical suggestion, not verified · line "+p.line),node("p","qc-context",p.passage));
                for(const d of p.changes){const diff=node("div","qc-diff");diff.append(node("span","qc-removed",d.quote||"∅"),node("span",""," → "),node("span","qc-added",d.source||"∅"));card.append(diff)}
            }
            results.append(card);
        }
        by("qc-export").disabled=false;if(by("qc-export-html"))by("qc-export-html").disabled=false;
    }catch(e){window.mosTrack?.("run_error",{machine:"quote_check",mode});lastRun={mode,outcome:"error",elapsed_ms:Math.round(performance.now()-start)};status.textContent=e.message;results.append(node("p","notice","Check the source, quotation lines and connection, then retry."))}
    finally{setBusy(false)}
}
run.onclick=check;
by("qc-sample").onclick=()=>{++loadSeq;source.value=sampleText;quotes.value=sampleQuotes;answer.value="";extraction.textContent="Synthetic sample.";by("qc-file").value="";by("qc-file-status").textContent="Synthetic example loaded.";check()};
by("qc-export").onclick=()=>{if(!last)return;const u=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=u;a.download="quote-check.json";a.click();URL.revokeObjectURL(u)};
// Create a self-contained evidence report locally. No uploads, scripts or external resources.
const htmlExport=by("qc-export-html");
if(htmlExport)htmlExport.onclick=async()=>{
    if(!last)return;
    const snapshot=JSON.stringify(last,null,2);
    const report=JSON.parse(snapshot);
    const esc=v=>String(v??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
    let digest;
    try{
        const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(snapshot));
        digest=Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,"0")).join("");
    }catch{status.textContent="Report digest unavailable. JSON export remains available.";return}
    const rows=report.quotes.map(row=>{
        const loc=row.location;
        const passage=row.nearby_passage;
        const verdict=row.status==="found"?"Exact match":row.status==="digest_mismatch"?"Insufficient evidence: digest mismatch":row.normalized_match?"Normalized match only":passage?"Quote mismatch":"Not found";
        return "<article><h2>"+esc(verdict)+"</h2><blockquote>"+esc(row.quote)+"</blockquote>"+
        (loc?"<p>Exact source location: line "+esc(loc.line)+", offset "+esc(loc.start)+"</p><pre>"+esc(loc.before)+"<mark>"+esc(loc.match)+"</mark>"+esc(loc.after)+"</pre>":"")+
        (passage?"<p>Possible nearby wording (not verified), line "+esc(passage.line)+", offset "+esc(passage.start)+"</p><pre>"+esc(passage.passage)+"</pre>"+passage.changes.map(d=>"<p><del>"+esc(d.quote||"∅")+"</del> → <ins>"+esc(d.source||"∅")+"</ins></p>").join(""):"")+"</article>";
    }).join("");
    const body='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; style-src &apos;unsafe-inline&apos;; base-uri &apos;none&apos;; form-action &apos;none&apos;"><title>Machines | Evidence report</title><style>body{font:16px system-ui;max-width:900px;margin:40px auto;padding:0 20px;color:#17212e}article{border:1px solid #ccc;padding:20px;margin:16px 0}pre,blockquote{white-space:pre-wrap;overflow-wrap:anywhere}del{background:#fce3e3}ins,mark{background:#dcefdc}code{overflow-wrap:anywhere}</style><h1>Quote verification</h1><p>'+esc(report.found)+' / '+esc(report.checked)+' exact matches</p><p>Machines checks whether a quotation appears in the supplied source. It does not independently establish the truth of the underlying claim or the authenticity of the source.</p><p>Source SHA-256: <code>'+esc(report.source_sha256)+'</code></p><p>Result JSON SHA-256: <code>'+esc(digest)+'</code> (digest of the exported JSON, not an independent attestation)</p>'+rows+'<h2>Limitations</h2><ul>'+report.limitations.map(x=>"<li>"+esc(x)+"</li>").join("")+'</ul><p>Review before sharing: this report contains supplied excerpts. Canonical product: https://mos.noetfield.com</p></html>';
    const url=URL.createObjectURL(new Blob([body],{type:"text/html;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download="machines-evidence.html";a.click();URL.revokeObjectURL(url);
};
function feedback(){
    const c=remember.checked?counts:session;
    return ["MACHINES quote-check feedback","Task outcome: "+by("qc-goal").value,"Usefulness (1–5): "+(by("qc-rating").value||"not reported"),"Last attempt: "+JSON.stringify(lastRun||{outcome:"not_run"}),"Reported counts ("+(remember.checked?"opt-in browser":"current page session")+"): "+JSON.stringify({runs:c.runs,own_source_runs:c.own_runs,distinct_utc_days:c.days.length}),"Comments: "+(by("qc-comment").value.trim()||"none"),"Note: client-reported receipt; not independently verified. No source or quote text included automatically."].join("\n");
}
by("qc-share-feedback").onclick=()=>{location.href="https://github.com/Noetfield-Systems/OPEN_CORE/issues/new?"+new URLSearchParams({title:"[Workflow feedback] Quote check",body:feedback()})};
by("qc-email-feedback").onclick=()=>{location.href="mailto:operations@noetfield.com?subject="+encodeURIComponent("MACHINES quote-check feedback")+"&body="+encodeURIComponent(feedback())};
const demo=by("qc-hero");if(demo)demo.onclick=()=>{location.href="/quote-check?demo=1"};
if(location.pathname==="/quote-check"&&new URLSearchParams(location.search).get("demo")==="1")by("qc-sample").click();
if(location.pathname==="/quote-check"&&new URLSearchParams(location.search).get("demo")==="public"){by("qc-public-sample").click();check()}
})();
