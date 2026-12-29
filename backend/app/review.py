"""Contract in, draft review out. An advisor signs off before a client sees it."""
from . import rules, llm
from .ground import ground, unread
from .check import check, money
from .schema import KEYS

EXTRACTORS = {"rules": rules.extract, "llm": llm.extract}


def show(key, v):
    kind = KEYS[key][0]
    return money(v) if kind == "limit" and isinstance(v, (int, float)) else f"{v} days" if kind == "days" else str(v)


def review(contract, policy, extractor="rules"):
    ex = ground(contract, EXTRACTORS[extractor](contract))
    findings, missed = check(ex, policy), unread(contract, ex)
    held = [{"key": r.key, "value": r.value, "quote": r.quote, "why": why} for r, why in ex.rejected]
    n = {s: sum(f.status == s for f in findings) for s in ("met", "gap", "advisor")}
    clear = bool(findings) and n["met"] == len(findings) and not missed and not held
    return {"findings": [f.dict() for f in findings], "unread": missed, "held": held, "counts": n,
            "clear": clear, "email": carrier_email(policy, findings)}


def carrier_email(policy, findings):
    gaps = [f for f in findings if f.status == "gap"]
    if not gaps:
        return ""
    rows = "\n".join(f"- {f.label}" + ("" if f.required is True else f": {show(f.key, f.required)} required") for f in gaps)
    return (f"Subject: Change request for {policy['name']}\n\nHi,\n\n{policy['name']} is signing a contract that asks for more "
            f"than their current policies show. Could you quote or confirm the following?\n\n{rows}\n\n"
            "Please send the endorsement copies along with any change in premium.\n\nThank you")
