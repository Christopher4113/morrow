# Contract check

An unofficial prototype made for a job application to Morrow. It is not Morrow's product and uses made-up clients and contracts only.

1. **Contract check** (`/contracts`): reads a contract, compares it with the client's policies, and sends anything uncertain to an advisor. The model only reads. Plain code in `backend/app/check.py` decides met, gap or advisor, and every quote must be found in the contract.
2. **Three application form fixes** (`/apply`): one clear address block at a time, steps that always respond, and a "Back to portal" link that depends only on the session.

## Run it

Backend (Mac/Linux: `source .venv/bin/activate`):

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.server:app --reload
```

The AI reader needs `backend/.env` with `GROQ_API_KEY=your_key`. It sends contract text to Groq. The keyword reader needs no key.

Frontend, then open http://localhost:5173:

```
cd frontend
npm install
npm run dev
```

## Test it

```
cd backend && python -m pytest -q
cd backend && python -m evals.run --extractor llm
cd frontend && npx playwright install chromium && npm test
```

## Scores

Treat these as a smoke test. The 14 short contracts were written for this project, and both the code and the prompt were changed after seeing the results, so no contract is unseen. Live answers also vary between runs.

| Reader | Read correctly | False "met" | Missed with no warning |
|---|---|---|---|
| Keyword | 53 of 73 | 0 | 1 |
| AI, original prompt | 61 of 73 | 0 | 4 |
| AI, first prompt edit | 65 of 73 | 0 | 4 |
| AI, current prompt | 66 of 73 | 0 | 1 |

The remaining silent miss is one limit that covers two policies in a single sentence (`h-saas`).

The prompt edits ask for one entry per policy when a term is shared, whole unbroken quotes, and no limits that belong to the other party. Eval answers and checks were not changed.

Current prompt, `openai/gpt-oss-120b` on Groq, December 28, 2026, output as it came out:

```
== development set: 10 contracts, extractor: llm
ok    sub-standard
ok    combo-allowed
ok    msa-consulting
ok    lease
ok    janitorial-clean
WRONG amended
        gl.per_project: missed
WRONG slash-limits
        wc.statutory: missed
        general.am_best: missed
WRONG prose-heavy
        gl.waiver: missed
WRONG mutual
        gl.ai_ongoing: missed
ok    outside-list
requirements read correctly   50/55 (91%)
precision                     50/50 (100%)
final status correct          50/55 (91%)
told client MET, was not      0
problem missed, nobody told   0
unlisted asks surfaced        3/3 (100%)

== second set: 4 contracts, extractor: llm
ok    h-warehouse
WRONG h-saas
        cyber.each_claim: missed  << SILENT
        general.am_best: missed
ok    h-city
ok    h-flowdown
requirements read correctly   16/18 (89%)
precision                     16/16 (100%)
final status correct          16/18 (89%)
told client MET, was not      0
problem missed, nobody told   1
unlisted asks surfaced        1/1 (100%)

advisor corrections passing   none
```

## Not covered

Scanned PDFs, policy exclusions, endorsement form editions, reading policies from PDFs, and coverages outside the 19 keys in `backend/app/schema.py`.
