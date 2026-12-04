"""Local, source-bound quote report. No network, no model, no telemetry."""
import argparse
import hashlib
import html
import io
import json
import posixpath
import sys
import zipfile
import stat
import subprocess
import os
from pathlib import Path
from urllib.parse import unquote,urlsplit
from .quote_check import check_quotes, nearest_passage

MAX_FILE=8*1024*1024
MAX_TEXT=1_000_000
MAX_UNITS=200

def bounded_read(path,limit):
    if not path.is_file():raise ValueError("Regular file required")
    with path.open("rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("Regular file required")
        data=f.read(limit+1)
    if len(data)>limit:raise ValueError("File exceeds documented size limit")
    return data

def epub_units(raw):
    try:
        from defusedxml.ElementTree import fromstring
    except ImportError:raise ValueError("Install the documents extra for EPUB") from None
    def xml(data):return fromstring(data,forbid_dtd=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist()
        if len(infos)>2000 or len({i.filename for i in infos})!=len(infos) or sum(i.file_size for i in infos)>32*1024*1024:
            raise ValueError("EPUB archive bounds")
        if any(i.flag_bits&1 for i in infos) or "META-INF/encryption.xml" in z.namelist():
            raise ValueError("Encrypted or protected EPUB is unsupported")
        def read(name):
            info=z.getinfo(name)
            if info.file_size>2*1024*1024:raise ValueError("EPUB member too large")
            return z.read(info)
        container=xml(read("META-INF/container.xml"))
        rootfile=container.find(".//{*}rootfile")
        if rootfile is None:raise ValueError("Missing EPUB rootfile")
        opf=rootfile.attrib["full-path"]
        package=xml(read(opf))
        items={e.attrib["id"]:e for e in package.findall("./{*}manifest/{*}item")}
        spine=package.findall("./{*}spine/{*}itemref")
        if not 1<=len(spine)<=MAX_UNITS:raise ValueError("EPUB spine bounds")
        units=[]
        def extract(node):
            tag=node.tag.rsplit("}",1)[-1]
            if tag in ("script","style","head","template"):return ""
            chunks=[node.text or ""]
            for child in node:
                chunks.extend([extract(child),child.tail or ""])
            return "".join(chunks)+("\n" if tag in ("p","div","li","h1","h2","h3","br","section","tr") else "")
        for index,ref in enumerate(spine,1):
            item=items[ref.attrib["idref"]]
            if item.attrib.get("media-type")!="application/xhtml+xml":raise ValueError("Unsupported EPUB spine resource")
            href=urlsplit(item.attrib["href"])
            if href.scheme or href.netloc or href.query or href.fragment:raise ValueError("Unsupported EPUB resource URI")
            name=posixpath.normpath(posixpath.join(posixpath.dirname(opf),unquote(href.path)))
            if name.startswith(("../","/")) or "\\" in name:raise ValueError("Unsafe EPUB resource path")
            doc=xml(read(name))
            body=doc.find(".//{*}body")
            if body is None:raise ValueError("Missing EPUB body")
            units.append(("section",index,extract(body)))
        return units

def _load_source(path):
    raw=bounded_read(path,MAX_FILE)
    suffix=path.suffix.lower()
    if suffix==".pdf":
        try:from pypdf import PdfReader
        except ImportError:raise ValueError("Install the documents extra for PDF") from None
        reader=PdfReader(io.BytesIO(raw))
        if reader.is_encrypted:raise ValueError("Encrypted PDF is unsupported")
        if not 1<=len(reader.pages)<=MAX_UNITS:raise ValueError("PDF page bounds")
        units=[]
        total=0
        for i,page in enumerate(reader.pages,1):
            value=page.extract_text() or ""
            total+=len(value)
            if total>MAX_TEXT:raise ValueError("Extracted text exceeds source limit")
            units.append(("page",i,value))
    elif suffix==".epub":units=epub_units(raw)
    elif suffix in (".txt",".md"):units=[("text",1,raw.decode("utf-8"))]
    else:raise ValueError("Use UTF-8 TXT/MD, text-layer PDF or unprotected EPUB")
    if sum(len(x[2]) for x in units)>MAX_TEXT:raise ValueError("Extracted text exceeds source limit")
    if not any(x[2].strip() for x in units):raise ValueError("No extractable text; OCR is not included")
    return {"units":units,"sha256":hashlib.sha256(raw).hexdigest(),"empty_units":sum(not x[2].strip() for x in units)}

def load_source(path):
    # Isolate document parsing in a short-lived process. No shell, no network
    # operations in the parser. This is not a security sandbox.
    if path.suffix.lower() not in (".pdf",".epub"):
        return _load_source(path)
    try:
        proc=subprocess.run([sys.executable,"-m","machines_open_core.verify","--parse-worker",str(path)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=20,check=False)
    except subprocess.TimeoutExpired:
        raise ValueError("Document parsing timed out after 20 seconds") from None
    if proc.returncode or len(proc.stdout)>8*1024*1024:raise ValueError("Unsupported document or extraction resource limit")
    return json.loads(proc.stdout)

def verify(bundle,base):
    if not isinstance(bundle,dict) or set(bundle)-{"sources","citations"}:raise ValueError("Invalid bundle")
    sources=bundle["sources"];citations=bundle["citations"]
    if not isinstance(sources,dict) or not 1<=len(sources)<=10 or not isinstance(citations,list) or not 1<=len(citations)<=100:
        raise ValueError("Use 1–10 sources and 1–100 citations")
    loaded={}
    total=0
    for sid,source in sources.items():
        if not isinstance(sid,str) or not sid or len(sid)>160 or not isinstance(source,dict) or set(source)-{"file","expected_sha256"}:
            raise ValueError("Invalid source declaration")
        name=source["file"]
        if not isinstance(name,str) or not name or Path(name).is_absolute() or urlsplit(name).scheme:raise ValueError("Local relative source path required")
        target=(base/name).resolve()
        if not target.is_relative_to(base.resolve()):raise ValueError("Source must be inside bundle directory")
        doc=load_source(target)
        total+=sum(len(x[2]) for x in doc["units"])
        if total>2*MAX_TEXT:raise ValueError("Bundle text limit exceeded")
        digest=source.get("expected_sha256")
        if digest is not None and (not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError("Invalid file SHA-256")
        loaded[sid]=(doc,digest)
    rows=[]
    for c in citations:
        if not isinstance(c,dict) or set(c)!={"source_id","quote"}:raise ValueError("Invalid citation")
        sid,q=c["source_id"],c["quote"]
        if not isinstance(sid,str) or not isinstance(q,str) or not q.strip() or len(q)>10000:raise ValueError("Invalid quote")
        row={"source_id":sid,"quote":q,"status":"missing_source","location":None,"normalized_match":False}
        if sid in loaded:
            doc,digest=loaded[sid]
            row.update(file_sha256=doc["sha256"],digest_origin="caller_supplied" if digest else "computed_from_file",empty_units=doc["empty_units"])
            if digest and digest!=doc["sha256"]:row["status"]="digest_mismatch"
            else:
                row["status"]="not_found"
                for kind,index,value in doc["units"]:
                    if not value.strip():continue
                    result=check_quotes(value,[q])["quotes"][0]
                    row["normalized_match"]|=result["normalized_match"]
                    if result["status"]=="found":
                        row.update(status="found",location={"kind":kind,"index":index,**result["location"]})
                        break
        # Advisory comparison only, bounded across the first 10 units and 250k characters.
        if row["status"]=="not_found" and len(citations)<=5 and not row["normalized_match"]:
            budget=250000
            best=None
            for kind,index,value in doc["units"][:10]:
                if budget<=0:break
                value=value[:budget]
                budget-=len(value)
                candidate=nearest_passage(value,q)
                if candidate and (best is None or candidate["similarity"]>best["similarity"]):
                    best={**candidate,"kind":kind,"index":index}
            row["nearby_passage"]=best
        rows.append(row)
    found=sum(r["status"]=="found" for r in rows)
    return {"checked":len(rows),"found":found,"failed":len(rows)-found,"citations":rows,
            "limitations":["Literal containment in extracted text within one page or section, not factual truth or source authenticity.","Formatting-normalized matches are advisory, not exact passes. Cross-page quotes, OCR and contextual distortion are not resolved.","PDF page is physical page index; EPUB location is spine section, not a fixed page. Offsets refer to extracted Unicode text, not PDF coordinates.","A locally computed file digest does not establish independent provenance.","Advisory lexical comparison is limited to bundles of at most five citations and the first ten units or 250,000 characters per source; a suggestion is not a verified match."]}

def render_report(result):
    esc=lambda v:html.escape(str(v),quote=True)
    rows=[]
    for row in result["citations"]:
        loc=row["location"]
        excerpt=""
        if loc:
            excerpt=f'<p>{esc(loc["kind"])} {loc["index"]}, line {loc["line"]}, offset {loc["start"]}</p><pre>{esc(loc["before"])}<mark>{esc(loc["match"])}</mark>{esc(loc["after"])}</pre>'
        nearby=row.get("nearby_passage")
        if nearby:
            changes="".join(f'<p><del>{esc(d["quote"] or "∅")}</del> → <ins>{esc(d["source"] or "∅")}</ins></p>' for d in nearby["changes"])
            excerpt+=f'<p>Possible nearby wording (not verified): {esc(nearby["kind"])} {nearby["index"]}, line {nearby["line"]}, offset {nearby["start"]}</p><pre>{esc(nearby["passage"])}</pre>'+changes
        rows.append(f'<article><h2>{esc(row["status"])} · {esc(row["source_id"])}</h2><blockquote>{esc(row["quote"])}</blockquote>{excerpt}<small>Normalized match: {row["normalized_match"]}; file SHA-256: {esc(row.get("file_sha256","unavailable"))}</small></article>')
    limits="".join("<li>"+esc(x)+"</li>" for x in result["limitations"])
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>MACHINES | Local quote report</title><style>body{font:16px system-ui;max-width:900px;margin:48px auto;padding:0 20px;color:#17212e;background:#f5f6f8}article{background:white;border:1px solid #dce0e7;padding:20px;margin:12px 0;border-radius:8px;overflow-wrap:anywhere}pre{white-space:pre-wrap;font:inherit}mark,ins{background:#c9edbb}del{background:#fce3e3}small{color:#515b68}h1{font-size:38px}</style><h1>Quote verification</h1><p>'+str(result["found"])+" / "+str(result["checked"])+" exact matches</p><p>Local report. Review before sharing; source excerpts may be sensitive.</p>"+ "".join(rows)+"<h2>Limits</h2><ul>"+limits+"</ul><footer>Noetfield Machines · mos.noetfield.com</footer></html>"

def badge(result):
    passed=result["failed"]==0
    label=f'Quote-checked: {result["found"]}/{result["checked"]}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="190" height="24" role="img" aria-label="{label}"><rect width="190" height="24" rx="4" fill="{("#287449" if passed else "#93622c")}"/><text x="95" y="16" fill="white" text-anchor="middle" font-family="sans-serif" font-size="12">{label}</text></svg>'

def main(argv=None):
    p=argparse.ArgumentParser(prog="machines verify",description="Verify explicitly supplied quotations against local cited files.")
    p.add_argument("bundle",type=Path)
    p.add_argument("--report",type=Path)
    p.add_argument("--badge",type=Path)
    a=p.parse_args(argv)
    try:
        result=verify(json.loads(bounded_read(a.bundle,256*1024)),a.bundle.resolve().parent)
        if a.report:
            with a.report.open("x",encoding="utf-8") as f:f.write(render_report(result))
        if a.badge:
            with a.badge.open("x",encoding="utf-8") as f:f.write(badge(result))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 1 if result["failed"] else 0
    except Exception as exc:
        print("Verification failed: "+type(exc).__name__+"; check local bundle, supported formats, bounds and output paths.",file=sys.stderr)
        return 2

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--parse-worker":
        try:
            if sys.platform.startswith("linux"):
                import resource
                resource.setrlimit(resource.RLIMIT_AS,(768*1024*1024,768*1024*1024))
                resource.setrlimit(resource.RLIMIT_CPU,(15,16))
            print(json.dumps(_load_source(Path(sys.argv[2])),ensure_ascii=False))
        except Exception:
            sys.exit(2)
    else:sys.exit(main())
