"""Keyword baseline. Runs with no API key and gives the LLM extractor a score to beat."""
import re
from .schema import Requirement, Extraction
from .ground import amounts, sentences

LINES = [
    ("umbrella", r"umbrella|excess liability"),
    ("professional", r"professional liability|errors (?:and|&) omissions|e&o"),
    ("cyber", r"cyber|network security"),
    ("wc", r"workers.? comp|employer.?s.? liability"),
    ("auto", r"\bauto(?:mobile)?\b|vehicle"),
    ("gl", r"general liability|\bcgl\b"),
]
FIELDS = {
    "gl": [("gl.products_aggregate", r"products"), ("gl.personal_injury", r"personal"),
           ("gl.general_aggregate", r"aggregate"), ("gl.each_occurrence", r"occurrence")],
    "auto": [("auto.csl", r"combined single|accident|occurrence|limit")],
    "wc": [("wc.el_each_accident", r"accident|employer")],
    "umbrella": [("umbrella.each_occurrence", r"occurrence|umbrella|excess")],
    "professional": [("professional.each_claim", r"claim|professional|omissions")],
    "cyber": [("cyber.each_claim", r"claim|cyber|occurrence")],
}


def extract(contract):
    out, line = [], None
    for s in sentences(contract):
        low = s.lower().replace("\u2019", "'")
        found = [k for k, rx in LINES if re.search(rx, low)]
        if found:
            line = found[0] if len(found) == 1 or amounts(s) else line
        am = amounts(s)
        for i, (val, a, b) in enumerate(am):
            after = low[b:am[i + 1][1] if i + 1 < len(am) else len(low)]
            before = low[am[i - 1][2] if i else 0:a]
            for text in (after, before):
                hit = next((k for k, rx in FIELDS.get(line, []) if re.search(rx, text)), None)
                if hit:
                    out.append(Requirement(hit, val, s))
                    break
        if "additional insured" in low:
            if re.search(r"completed operations|20 ?37", low):
                out.append(Requirement("gl.ai_completed", True, s))
            out.append(Requirement("gl.ai_ongoing", True, s))
        if "subrogation" in low:
            for k in ("gl", "auto", "wc"):
                if k in found or (not found and k == "gl"):
                    out.append(Requirement(f"{k}.waiver", True, s))
        if re.search(r"primary and non-?contributory", low):
            out.append(Requirement("gl.primary", True, s))
        if re.search(r"per[- ]project|each project", low):
            out.append(Requirement("gl.per_project", True, s))
        if "statutory" in low:
            out.append(Requirement("wc.statutory", True, s))
        m = re.search(r"\b(\d{2})\)? days", low)
        if m and re.search("cancel", low):
            out.append(Requirement("general.notice_days", int(m[1]), s))
        m = re.search(r"\b(A[+-]?)[\s,:/]*(?:\(?(?:class |size )?([XVI]+)\)?)?", s[s.lower().find("best"):]) if "best" in low else None
        if m:
            out.append(Requirement("general.am_best", " ".join(x for x in m.groups() if x), s))
    combo = bool(re.search(r"combination of (?:primary|underlying)", contract, re.I))
    return Extraction(out, combo)
