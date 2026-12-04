"""Portable input-only instruments. No network or telemetry."""
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import unicodedata

def normalize_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).split())

def quote_integrity(text: str, quote: str, expected_sha256: str):
    digest=sha256(text.encode("utf-8")).hexdigest()
    exact=bool(quote and quote in text)
    normalized=bool(normalize_text(quote) and normalize_text(quote) in normalize_text(text))
    return {"actual_sha256":digest,"digest_matches":digest==expected_sha256,
            "exact_quote_matches":exact,"normalized_quote_matches":normalized,
            "local_integrity":digest==expected_sha256 and exact,
            "limitations":["No authorship, independence, freshness or external claim truth established."]}

LANES = {
    "buyer": ("sales", "incoming"),
    "procurement": ("contracts", "incoming"),
    "prime": ("contracts", "potential_incoming"),
    "referral_partner": ("partnerships", "conditional_incoming"),
    "api_provider": ("integrations", "unknown"),
    "vendor": ("vendors", "outgoing"),
    "investor": ("capital", "capital"),
    "professional": ("network", "none"),
    "unknown": ("research", "unknown"),
}
def _date(value):
    return date.fromisoformat(value)
def _unique(rows, key):
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError("invalid batch")
    ids = [r[key] for r in rows]
    if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("duplicate or empty identity")

def review_outreach_signals(rows, *, as_of):
    """Review scoped buyer evidence; recommendations are advisory, not send authority."""
    now = _date(as_of)
    _unique(rows, "id")
    direct = {"buyer_request", "open_procurement", "funded_work_package", "explicit_subcontract_need"}
    triggers = {"affected_transition", "active_project"}
    weak = {"generic_partnership", "general_capability", "industry_deadline", "historical_award", "hiring"}
    negative = {"need_resolved", "opt_out", "no_external_vendors"}
    kinds = direct | triggers | weak | negative
    scopes = {"named_transaction", "named_workflow", "company_general", "market"}
    out = []
    for row in rows:
        role = row["relationship"]
        if role not in LANES:
            raise ValueError("unknown relationship")
        signals = row["signals"]
        _unique(signals, "id")
        supported = []
        rejected = []
        stops = []
        for signal in signals:
            kind, scope = signal["kind"], signal["scope"]
            ref = signal["source_ref"]
            observed = _date(signal["observed_on"])
            expires = _date(signal["expires_on"]) if signal.get("expires_on") else None
            if kind not in kinds or scope not in scopes or signal["status"] not in {"active", "unknown", "closed"}:
                raise ValueError("invalid signal")
            if not isinstance(ref, str) or not ref.strip() or observed > now or (expires and expires < observed):
                raise ValueError("invalid source or dates")
            scoped = scope in {"named_transaction", "named_workflow"}
            if kind in negative and (kind == "opt_out" or scoped) and signal["status"] == "active":
                stops.append(ref)
                continue
            fresh = (now - observed).days <= 90 and (not expires or expires >= now)
            if scoped and fresh and signal["status"] == "active" and kind in direct | triggers:
                supported.append(signal)
            else:
                rejected.append(ref)
        buyer_route = role in {"buyer", "procurement", "prime"}
        if stops:
            level, action = "COUNTEREVIDENCE", "STOP_OR_REASSESS_SCOPED_NEED"
        elif not buyer_route:
            level, action = "NON_BUYER_ROUTE", "KEEP_SEPARATE_FROM_SALES"
        elif any(s["kind"] in direct for s in supported):
            level, action = "SPECIFIC_PURCHASE_SIGNAL", "REVIEW_SCOPED_PAID_OFFER"
        elif supported:
            level, action = "SPECIFIC_TRIGGER", "QUALIFY_UNASSIGNED_PAID_WORK"
        else:
            level, action = "INSUFFICIENT_SIGNAL", "RESEARCH_OR_DEFER"
        if "transaction_readiness" in row:
            raise ValueError("Private readiness scoring is not part of the public contract")
        out.append({"id": row["id"], "signal_level": level, "recommended_action": action,
                    "supporting_refs": sorted({s["source_ref"] for s in supported}),
                    "excluded_refs": sorted(set(rejected)), "counterevidence_refs": sorted(set(stops)),
                    "buyer_confirmed": False, "budget_confirmed": False, "send_authorized": False})
    return {"rows": out, "policy": "scoped-outreach-evidence-v1", "independent_verification": False}

def amount(value, *, signed=False):
    if value is None:
        return None
    if isinstance(value,bool) or not isinstance(value,(int,str,Decimal)):
        raise ValueError("exact decimal required")
    if isinstance(value,str) and len(value)>80:
        raise ValueError("decimal length exceeds bound")
    if isinstance(value,int) and value.bit_length()>128:
        raise ValueError("integer magnitude exceeds bound")
    try:
        v=Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc
    if not v.is_finite() or (not signed and v<0):
        raise ValueError("invalid amount")
    parts=v.as_tuple()
    if len(parts.digits)>28 or not -18<=parts.exponent<=18 or v.adjusted()>18:
        raise ValueError("decimal precision or exponent exceeds bound")
    return v

def fmt(value):
    return None if value is None else format(value.normalize(),"f")

def identity(value):
    if not isinstance(value,str) or not value.strip() or len(value)>500:
        raise ValueError("invalid identity")
    return value

def batch(rows, key="id", limit=1000):
    if not isinstance(rows,list) or len(rows)>limit:
        raise ValueError("batch bounds")
    ids=[identity(x[key]) for x in rows]
    if len(ids)!=len(set(ids)):
        raise ValueError("duplicate identity")
    return rows

def refs(value):
    if not isinstance(value,list) or not value or len(value)>100:
        raise ValueError("source references required")
    return [identity(v) for v in value]

def opportunity_cost(rows, *, founder_hour_value_usd):
    """Compare mutually exclusive scoped next actions on explicit scenarios."""
    rate=amount(founder_hour_value_usd)
    if rate is None:raise ValueError("founder hour value required")
    out=[]
    for r in batch(rows):
        source=refs(r["source_refs"])
        cash=amount(r["conditional_net_cash_usd"],signed=True)
        hours=amount(r["founder_hours"]); cost=amount(r["incremental_execution_cost_usd"])
        p=amount(r.get("scenario_probability"))
        if p is not None and p>1:raise ValueError("probability outside 0..1")
        days=r.get("days_to_cash")
        if days is not None and (type(days) is not int or days<0):raise ValueError("days")
        value=cash*p-hours*rate-cost if None not in (cash,p,hours,cost) else None
        out.append({"id":r["id"],"scenario_net_value_usd":fmt(value),"conditional_net_cash_usd":fmt(cash),
                    "days_to_cash":days,"founder_hours":fmt(hours),"source_refs":source,
                    "actual_cash":None,"probability_calibrated":False})
    known=[Decimal(x["scenario_net_value_usd"]) for x in out if x["scenario_net_value_usd"] is not None]
    best=max(known) if known else None
    for x in out:
        v=x["scenario_net_value_usd"]
        x["opportunity_cost_vs_best_usd"]=fmt(best-Decimal(v)) if best is not None and v is not None else None
    out.sort(key=lambda x:(x["scenario_net_value_usd"] is None,-Decimal(x["scenario_net_value_usd"] or 0),x["id"]))
    return {"rows":out,"basis":"EXPLICIT_CONDITIONAL_SCENARIOS_NOT_FORECAST","independent_verification":False}

