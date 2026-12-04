"use strict";
(()=>{
const key="mos.analytics.consent.v1", idKey="mos.analytics.browser.v1", visitKey="mos.analytics.lastday.v1";
const channels=new Set(["direct","reddit","hackernews","github","skills","mcp_registry","linkedin","x","email","other"]);
const pages=new Set(["/","/quote-check","/catalog","/playground","/docs","/integrations","/benchmarks","/connect","/community","/connections","/privacy","/terms"]);
const page=pages.has(location.pathname)?location.pathname:"/";
const $=id=>document.getElementById(id);
let permitted=false, browserId=null, channel="direct", lastDay=null;
function read(k){try{return localStorage.getItem(k)}catch{return null}}
function write(k,v){try{localStorage.setItem(k,v)}catch{}}
function remove(k){try{localStorage.removeItem(k)}catch{}}
function getChannel(){
 const raw=new URLSearchParams(location.search).get("utm_source");
 if(raw)return channels.has(raw)?raw:"other";
 try{const host=new URL(document.referrer).hostname.toLowerCase();
 if(host==="mos.noetfield.com"||host==="machines-open-core.vercel.app")return sessionStorage.getItem("mos.channel")||"direct";
 if(host==="news.ycombinator.com")return "hackernews";
 if(host==="github.com")return "github";
 if(host==="skills.sh")return "skills";
 if(host==="registry.modelcontextprotocol.io"||host==="glama.ai")return "mcp_registry";
 if(host==="reddit.com"||host.endsWith(".reddit.com"))return "reddit";
 if(host==="linkedin.com"||host.endsWith(".linkedin.com"))return "linkedin";
 if(["x.com","twitter.com","t.co"].includes(host))return "x";
 return "other";
 }catch{return "direct"}
}
channel=getChannel();if(!channels.has(channel))channel="direct";
function track(event,extra={}){
 if(!permitted||!browserId)return;
 const payload={event,page,channel,browser_id:browserId,...extra};
 fetch("/api/adoption/event",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload),keepalive:true,credentials:"omit"}).catch(()=>{});
}
window.mosTrack=track;
function activate(){
 if(permitted){$("mos-analytics-banner").hidden=true;return}
 if(typeof crypto.randomUUID!=="function"){deactivate();return}
 permitted=true;
 const old=read(idKey);browserId=/^[0-9a-f]{32}$/.test(old||"")?old:crypto.randomUUID().replaceAll("-","");
 write(idKey,browserId);write(key,"yes");
 try{sessionStorage.setItem("mos.channel",channel)}catch{}
 const today=new Date().toISOString().slice(0,10);lastDay=read(visitKey);
 track("page_view");if(lastDay&&lastDay!==today)track("return_visit");
 write(visitKey,today);$("mos-analytics-banner").hidden=true;$("mos-analytics-state").textContent="Optional usage analytics: on";
}
function deactivate(){
 permitted=false;browserId=null;write(key,"no");remove(idKey);remove(visitKey);
 try{sessionStorage.removeItem("mos.channel")}catch{}
 $("mos-analytics-banner").hidden=true;$("mos-analytics-state").textContent="Optional usage analytics: off";
}
$("mos-analytics-allow").onclick=activate;$("mos-analytics-decline").onclick=deactivate;
$("mos-analytics-manage").onclick=()=>{$("mos-analytics-banner").hidden=false};
if(read(key)==="yes")activate();else if(read(key)==="no")deactivate();else $("mos-analytics-banner").hidden=false;
let feedbackStarted=false;
for(const id of ["qc-rating","qc-goal","qc-comment"]){$(id)?.addEventListener("change",()=>{if(!feedbackStarted){feedbackStarted=true;track("feedback_start")}})}
document.addEventListener("click",e=>{
 const t=e.target.closest("a,button");if(!t)return;
 if(t.id==="qc-share-feedback"||t.id==="qc-email-feedback"){track("feedback_handoff",{action:t.id==="qc-share-feedback"?"github":"email"});return}
 if(t.dataset.copy){const c=t.dataset.copy;if(c.includes("quote-check?demo"))track("share_click",{action:"demo"});else if(c.includes("skills add"))track("install_copy",{action:"skill"});else if(c.includes("uvx")||c.includes("pip install"))track("install_copy",{action:"cli"});else if(c.includes("/mcp"))track("connect_click",{action:"mcp"});return}
 if(t.tagName==="A"){const h=t.getAttribute("href")||"";if(h.includes("cursor.com/install-mcp")||h==="/connect")track("connect_click",{action:"mcp"});else if(h.includes("github.com/Noetfield-Systems/OPEN_CORE"))track("github_click",{action:"github"});}
});
if("IntersectionObserver" in window&&$("qc-feedback")){const observer=new IntersectionObserver(entries=>{if(entries.some(x=>x.isIntersecting)&&permitted){track("feedback_open");observer.disconnect()}},{threshold:.25});observer.observe($("qc-feedback"))}
})();
