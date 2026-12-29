"""Plain-code comparison of contract requirements with the client's policies.

Unknown is never treated as met. It goes to an advisor.
"""
from .schema import KEYS, Finding

GRADES = ["B", "B+", "B++", "A-", "A", "A+", "A++"]
ROMAN = dict(zip("I II III IV V VI VII VIII IX X XI XII XIII XIV XV".split(), range(1, 16)))
UMBRELLA_TOPS_UP = {"gl.each_occurrence", "gl.general_aggregate", "auto.csl", "wc.el_each_accident"}


def money(n):
    return f"${n:,.0f}"


def check_one(req, policy, combo):
    kind, label = KEYS[req.key]
    line, fld = req.key.split(".")
    cover = policy.get(line)

    def f(status, reason, have=None):
        return Finding(req.key, label, req.value, have, status, reason, req.quote)

    if cover is None:
        return f("gap", "The client does not carry this coverage.")
    have = cover.get(fld)
    if have is None:
        return f("advisor", "The policy record does not say. Someone needs to check the policy itself.")

    if kind == "endorsement":
        return f("met", "On the policy.", True) if have else f("gap", "Not on the policy. Ask the carrier to endorse it.", False)
    if kind == "days":
        return f("met", "On the policy.", have) if have >= req.value else f("gap", f"The policy gives {have} days.", have)
    if kind == "rating":
        def parse(s):
            p = str(s).upper().split()
            return (GRADES.index(p[0]) if p and p[0] in GRADES else None, ROMAN.get(p[1]) if len(p) > 1 else 0)
        (g, c), (hg, hc) = parse(req.value), parse(have)
        if None in (g, c, hg, hc):
            return f("advisor", "Could not compare these ratings.", have)
        return f("met", "Rating meets the minimum.", have) if hg >= g and hc >= c else f("gap", "Rating is below the minimum.", have)

    if have >= req.value:
        return f("met", "Limit meets the requirement.", have)
    extra = (policy.get("umbrella") or {}).get("each_occurrence") or 0
    if req.key in UMBRELLA_TOPS_UP and have + extra >= req.value:
        if combo:
            return f("met", f"{money(have)} primary plus {money(extra)} umbrella. The contract allows combining them.", have)
        return f("advisor", f"{money(have)} primary is short. The {money(extra)} umbrella would cover it, but the contract does not say combining is allowed.", have)
    return f("gap", f"Short by {money(req.value - have)}.", have)


def check(ex, policy):
    out = []
    for r in ex.requirements:
        f = check_one(r, policy, ex.combination_allowed)
        if r.key in ex.conflicts:
            other = ex.conflicts[r.key]
            other = money(other) if KEYS[r.key][0] == "limit" else other
            f.status, f.reason = "advisor", f"The contract also says {other}. Someone needs to decide which one governs."
        out.append(f)
    order = {"gap": 0, "advisor": 1, "met": 2}
    return sorted(out, key=lambda x: order[x.status])
