"""python -m evals.run [--extractor rules|llm]"""
import argparse, json, pathlib
from app.review import EXTRACTORS
from app.ground import ground, unread, norm
from app.check import check
from app.schema import KEYS
from evals.cases import CASES, SECOND_SET

ROOT = pathlib.Path(__file__).parent.parent
POLICIES = json.loads((ROOT / "data/policies.json").read_text())


def score(extractor, cases):
    t = dict(gold=0, found=0, predicted=0, correct=0, status_ok=0, false_met=0, silent=0, must=0, surfaced=0)
    rows = []
    for c in cases:
        ex = ground(c["text"], EXTRACTORS[extractor](c["text"]))
        got = {f.key: f for f in check(ex, POLICIES[c["policy"]])}
        leftovers = " ".join(norm(s) for s in unread(c["text"], ex)) + " " + " ".join(norm(r.quote) for r, _ in ex.rejected)
        bad = []
        for k, (value, status, words) in c["gold"].items():
            t["gold"] += 1
            f = got.get(k)
            if f and str(f.required) == str(value):
                t["found"] += 1; t["correct"] += 1
                t["status_ok"] += f.status == status
                if f.status != status: bad.append(f"{k}: said {f.status}, should be {status}")
            else:
                bad.append(f"{k}: " + (f"read {f.required}, should be {value}" if f else "missed"))
                if status != "met" and not (f and f.status != "met") and norm(words) not in leftovers:
                    t["silent"] += 1; bad[-1] += "  << SILENT"
            if f and f.status == "met" and status != "met":
                t["false_met"] += 1; bad[-1] += "  << FALSE MET"
        t["predicted"] += len(got)
        for k in got.keys() - c["gold"].keys():
            bad.append(f"{k}: not in the contract")
        for w in c.get("must_surface", []):
            t["must"] += 1; t["surfaced"] += norm(w) in leftovers
        rows.append((c["id"], bad))
    return t, rows


def corrections(extractor):
    """Every advisor correction made in the app becomes a regression case."""
    path = ROOT / "data/corrections.jsonl"
    ok = n = 0
    for ln in path.read_text().splitlines() if path.exists() else []:
        c = json.loads(ln); n += 1
        ex = ground(c["contract"], EXTRACTORS[extractor](c["contract"]))
        got = {f.key: f.status for f in check(ex, POLICIES[c["policy"]])}
        ok += got.get(c["key"]) == c["status"]
    return ok, n


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--extractor", default="rules", choices=EXTRACTORS)
    a = p.parse_args()
    pct = lambda x, y: f"{x}/{y} ({x / y:.0%})" if y else "none"
    for name, cases in (("development set", CASES), ("second set", SECOND_SET)):
        t, rows = score(a.extractor, cases)
        print(f"\n== {name}: {len(cases)} contracts, extractor: {a.extractor}")
        for cid, bad in rows:
            print(("ok    " if not bad else "WRONG ") + cid); [print("        " + b) for b in bad]
        print("requirements read correctly  ", pct(t["correct"], t["gold"]))
        print("precision                    ", pct(t["correct"], t["predicted"]))
        print("final status correct         ", pct(t["status_ok"], t["gold"]))
        print("told client MET, was not     ", t["false_met"])
        print("problem missed, nobody told  ", t["silent"])
        print("unlisted asks surfaced       ", pct(t["surfaced"], t["must"]))
    print("\nadvisor corrections passing  ", pct(*corrections(a.extractor)))
