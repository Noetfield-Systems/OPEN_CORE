"""Portable input-only evidence instruments. No network."""
from dataclasses import asdict,dataclass
from difflib import SequenceMatcher
from hashlib import sha256
from urllib.parse import urlsplit
from html.parser import HTMLParser
from math import sqrt,isfinite
import unicodedata,re
from .core import normalize_text

def cosine(a: list[float],b: list[float]) -> float:
    if not a or len(a)!=len(b) or any(not isfinite(x) for x in [*a,*b]):
        raise ValueError("invalid embedding vectors")
    na=sqrt(sum(x*x for x in a))
    nb=sqrt(sum(x*x for x in b))
    if not na or not nb or not isfinite(na) or not isfinite(nb):
        raise ValueError("invalid embedding norm")
    return max(-1.,min(1.,sum(x*y for x,y in zip(a,b))/(na*nb)))

@dataclass(frozen=True)
class Response:
    url: str
    status: int
    media_type: str
    body: bytes

@dataclass(frozen=True)
class Document:
    url: str
    media_type: str
    raw_sha256: str
    text: str
    text_sha256: str

class _HTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in {"script","style","template"}:
            self.hidden += 1
        if not self.hidden and tag in {"p","div","br","li","tr","h1","h2","h3","td"}:
            self.parts.append(" ")
    def handle_endtag(self, tag):
        if tag in {"script","style","template"} and self.hidden:
            self.hidden -= 1
        if not self.hidden:
            self.parts.append(" ")
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

def parse(response: Response, *, max_bytes: int = 2_000_000) -> Document:
    if response.status != 200:
        raise ValueError("source unavailable")
    if max_bytes < 1 or len(response.body) > max_bytes:
        raise ValueError("document exceeds size bound")
    media = response.media_type.split(";")[0].strip().lower()
    if media not in {"text/plain","text/html","application/json"}:
        raise ValueError("unsupported document format; use an explicit adapter")
    content = response.body.decode("utf-8", errors="strict")
    if media == "text/html":
        parser = _HTML()
        parser.feed(content)
        parser.close()
        content = "".join(parser.parts)
    content = normalize_text(content)
    return Document(response.url, media, sha256(response.body).hexdigest(),
                    content, sha256(content.encode()).hexdigest())

def _name(s):
    if not isinstance(s,str):
        raise ValueError("organization name must be text")
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",s).casefold()))

def entity_candidates(records: list[dict], threshold: float=.8):
    """Pairwise review candidates; score is similarity, not calibrated probability."""
    if not 0 <= threshold <= 1 or len(records)>500:
        raise ValueError("invalid threshold or size")
    ids=[r["id"] for r in records]
    if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids):
        raise ValueError("unique record ids required")
    def domain(d):
        if not d:
            return None
        u=urlsplit(d if "://" in d else "//"+d)
        if not u.hostname or u.username or u.password or u.path not in ("","/") or u.query or u.fragment:
            raise ValueError("invalid domain")
        return u.hostname.rstrip(".").encode("idna").decode("ascii").lower()
    prepared=[]
    for r in records:
        names=[_name(r["name"]), *[_name(n) for n in r.get("aliases",[])]]
        if not names[0]:
            raise ValueError("nonempty name required")
        prepared.append((r,[n for n in names if n],domain(r.get("domain"))))
    # Bound pairwise name-character comparisons before SequenceMatcher work.
    work=0; prior=0
    for _, names, _ in prepared:
        size=sum(len(n) for n in names)
        work+=prior*size
        if work>8_000_000: raise ValueError("entity comparison work budget exceeded")
        prior+=size
    out=[]
    for i,(a,an,ad) in enumerate(prepared):
        for b,bn,bd in prepared[i+1:]:
            score=max(SequenceMatcher(None,x,y,autojunk=False).ratio() for x in an for y in bn)
            same_domain=bool(ad and bd and ad==bd)
            same_legal=bool(a.get("legal_id") and a.get("jurisdiction") and
                            a.get("legal_id")==b.get("legal_id") and a.get("jurisdiction")==b.get("jurisdiction"))
            legal_conflict=bool(a.get("legal_id") and b.get("legal_id") and a.get("jurisdiction") and
                a.get("jurisdiction")==b.get("jurisdiction") and a["legal_id"]!=b["legal_id"])
            related=(a.get("parent_id")==b["id"] or b.get("parent_id")==a["id"])
            if score>=threshold or same_domain or same_legal or related:
                out.append({"left":a["id"],"right":b["id"],"name_similarity":score,
                    "same_domain":same_domain,"same_supplied_legal_id":same_legal,
                    "legal_id_conflict":legal_conflict,"supplied_parent_relationship":related,
                    "disposition":"DISTINCT_OR_CONFLICT_REVIEW" if legal_conflict or related else "CANDIDATE_REVIEW"})
    return {"pairs":out,"automatic_merges":0,"limitations":["Uncalibrated string similarity; domain or parent relationships do not establish legal identity."]}

def vector_retrieval(query: list[float], vectors: list[list[float]], limit: int=10):
    if type(limit) is not int or not 1<=limit<=1000 or len(vectors)>10000 or len(query)>4096 or len(vectors)*len(query)>5_000_000:
        raise ValueError("invalid retrieval bounds")
    cosine(query,query)
    scores=[{"index":i,"cosine":cosine(query,v)} for i,v in enumerate(vectors)]
    scores.sort(key=lambda r:(-r["cosine"],r["index"]))
    return {"matches":scores[:limit],"limitations":["Caller-supplied embedding provenance and model quality not verified."]}

def parse_document(url: str, media_type: str, text: str):
    return asdict(parse(Response(url,200,media_type,text.encode("utf-8"))))

