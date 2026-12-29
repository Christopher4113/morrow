"""Nothing an extractor says is trusted until its quote is found in the contract."""
import re
from .schema import KEYS, Extraction


def norm(s):
    s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def amounts(text):
    out = []
    # "$1,000,000", "$1 million", and the broker shorthand "1M/2M/2M"
    for m in re.finditer(r"\$\s?(\d[\d,]*(?:\.\d+)?)\s*(million|mm|m|k|thousand)?\b|(?<![\w.])(\d+(?:\.\d+)?)(mm|m|k)\b", text, re.I):
        n = float((m[1] or m[3]).replace(",", ""))
        unit = (m[2] or m[4] or "").lower()
        mult = {"million": 1e6, "mm": 1e6, "m": 1e6, "k": 1e3, "thousand": 1e3}.get(unit, 1)
        out.append((int(n * mult), m.start(), m.end()))
    return out


def supports(req):
    """Does the quote itself contain the value claimed for it?"""
    kind = KEYS[req.key][0]
    if kind == "limit":
        return req.value in [a for a, _, _ in amounts(req.quote)]
    if kind == "days":
        return re.search(rf"\b{req.value}\b", req.quote) is not None
    if kind == "rating":
        return norm(str(req.value)).split()[0] in norm(req.quote)
    return req.value is True


def ground(contract, ex: Extraction) -> Extraction:
    body, kept, rejected, seen, conflicts = norm(contract), [], list(ex.rejected), {}, {}
    for r in ex.requirements:
        if r.key not in KEYS:
            rejected.append((r, "unknown requirement type"))
        elif not norm(r.quote) or norm(r.quote) not in body:
            rejected.append((r, "quote is not in the contract"))
        elif not supports(r):
            rejected.append((r, "quote does not contain this value"))
        elif r.key in seen:
            if seen[r.key].value != r.value:
                conflicts[r.key] = r.value
                rejected.append((r, "the contract gives two different values"))
        else:
            seen[r.key] = r
            kept.append(r)
    return Extraction(kept, ex.combination_allowed, rejected, conflicts)


INSURANCE = re.compile(
    r"\$\s?\d|insur|coverage|polic(y|ies)|endorse|subrogat|deductible|retention|certificate|a\.?m\.? best|bond", re.I)


def sentences(text):
    parts = re.split(r"(?<=[.;])(?<!A\.M\.)\s+(?=[A-Z(\d\-])|\n+", text)
    return [p.strip() for p in parts if p.strip()]


# Requirements that live in a document we were not given.
ELSEWHERE = re.compile(r"(comply with|set forth in|required by|requirements of|attached as)[^.;]{0,80}(prime contract|exhibit|schedule|addendum|master agreement)", re.I)


def unread(contract, ex: Extraction):
    """Wording no requirement was pulled from. Shown to the advisor so a miss is visible.

    Includes the neighbours of insurance sentences, because shorthand such as
    "WOS on GL, Auto" carries a requirement without using any insurance word.
    """
    ss = sentences(contract)
    hot = [bool(INSURANCE.search(s) or amounts(s)) for s in ss]
    out = []
    for i, s in enumerate(ss):
        n = norm(s)
        if len(n) < 12 or not any(hot[max(0, i - 1):i + 2]):
            continue
        used = [r for r in ex.requirements if norm(r.quote) in n or n in norm(r.quote)]
        limits = sum(KEYS[r.key][0] == "limit" for r in used)
        if not used or limits < len(amounts(s)) or ELSEWHERE.search(s):   # a sentence can be half read
            out.append(s)
    return out
