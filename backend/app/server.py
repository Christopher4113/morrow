import io, json, pathlib
from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field
from typing import Literal
from pypdf import PdfReader
from .llm import ReaderError
from .review import review
from .schema import KEYS
from evals.cases import CASES

ROOT = pathlib.Path(__file__).parent.parent
POLICIES = json.loads((ROOT / "data/policies.json").read_text())
TITLES = {"sub-standard": "Plumbing subcontract", "msa-consulting": "IT consulting agreement",
          "lease": "Office lease", "amended": "Subcontract with an amendment"}
app = FastAPI()


class Ask(BaseModel):
    contract: str = Field(min_length=20, max_length=200_000)
    policy: str
    extractor: Literal["rules", "llm"] = "llm"


class Correction(BaseModel):
    contract: str
    policy: str
    key: str
    status: Literal["met", "gap", "advisor"]


@app.get("/api/setup")
def setup():
    return {"policies": POLICIES, "labels": {k: v for k, v in KEYS.items()},
            "samples": [{"id": c["id"], "title": TITLES[c["id"]], "policy": c["policy"], "text": c["text"]}
                        for c in CASES if c["id"] in TITLES]}


@app.post("/api/review")
def run(a: Ask):
    if a.policy not in POLICIES:
        raise HTTPException(404, "No such client.")
    try:
        return review(a.contract, POLICIES[a.policy], a.extractor)
    except ReaderError as e:
        raise HTTPException(400, str(e))
    except Exception:
        raise HTTPException(502, "The model call failed or returned something unreadable. Try again or use the keyword reader.")


@app.post("/api/pdf")
async def pdf(file: UploadFile):
    data = await file.read(20_000_001)
    if len(data) > 20_000_000:
        raise HTTPException(413, "The file is over 20 MB.")
    try:
        text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    except Exception:
        raise HTTPException(400, "Could not open that PDF.")
    if len(text.strip()) < 20:
        raise HTTPException(400, "No text in that PDF. It is probably a scan.")
    return {"text": text}


@app.post("/api/correct")
def correct(c: Correction):
    if c.policy not in POLICIES or c.key not in KEYS:
        raise HTTPException(404, "Unknown client or requirement.")
    with open(ROOT / "data/corrections.jsonl", "a") as f:
        f.write(c.model_dump_json() + "\n")
    return {"saved": True}
