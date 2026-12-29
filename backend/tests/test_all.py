import json, os, pathlib, sys
import httpx, pytest
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from app import llm
from app.check import check
from app.ground import ground, unread, amounts
from app.review import review
from app.schema import Extraction, Requirement as R
from evals.cases import CASES, SECOND_SET

P = json.loads((pathlib.Path(__file__).parent.parent / "data/policies.json").read_text())


@pytest.mark.parametrize("c", CASES + SECOND_SET, ids=lambda c: c["id"])
def test_comparison_matches_hand_labels(c):
    """Given a perfect reading, the comparison must agree with every hand label."""
    got = {f.key: f.status for f in check(Extraction([R(k, v[0], "") for k, v in c["gold"].items()], c["combo"]), P[c["policy"]])}
    assert got == {k: v[1] for k, v in c["gold"].items()}


@pytest.mark.parametrize("c", CASES + SECOND_SET, ids=lambda c: c["id"])
def test_gold_evidence_is_really_in_the_contract(c):
    for v in c["gold"].values():
        assert v[2].lower() in c["text"].lower()


def test_invented_quote_and_wrong_value_are_held():
    text = "Vendor shall carry general liability of $1,000,000 per occurrence."
    ex = ground(text, Extraction([R("umbrella.each_occurrence", 5000000, "Umbrella of $5,000,000"),
                                  R("gl.each_occurrence", 2000000, text)]))
    assert ex.requirements == [] and len(ex.rejected) == 2


def test_two_values_never_say_met():
    text = "General liability of $1,000,000 per occurrence.\nGeneral liability of $5,000,000 per occurrence."
    r = review(text, P["cedar"])
    assert r["findings"][0]["status"] == "advisor" and not r["clear"]


def test_reference_to_missing_document_blocks_clear():
    text = "Vendor shall comply with the requirements of the Prime Contract and carry general liability of $1,000,000 per occurrence."
    r = review(text, P["cedar"])
    assert r["unread"] and not r["clear"]


def test_shorthand_amounts():
    assert [a for a, _, _ in amounts("CGL 1M/2M/2M, $1.5 million, CG 20 10, 30 days")] == [1000000, 2000000, 2000000, 1500000]


TEXT = "CGL 1M/2M. Umbrella $10M. Carriers A.M. Best A VIII. WOS on GL."


def fake(*replies):
    replies, sent = list(replies), []

    def handle(q):
        sent.append(json.loads(q.content))
        return replies.pop(0)
    return httpx.Client(transport=httpx.MockTransport(handle)), sent


def reply(rows):
    data = {"requirements": [dict(zip(("key", "amount", "rating", "quote"), r)) for r in rows], "combination_allowed": False}
    return httpx.Response(200, json={"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(data)}}]})


@pytest.fixture
def groq(monkeypatch, tmp_path):
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.setattr(llm, "CACHE", tmp_path)


def test_groq_reader_with_a_fake_model(groq):
    client, sent = fake(reply([("gl.each_occurrence", 1000000, "", "CGL 1M/2M"), ("gl.waiver", 0, "", "WOS on GL"),
                               ("general.am_best", 0, "A VIII", "Carriers A.M. Best A VIII"),
                               ("umbrella.each_occurrence", 9000000, "", "Umbrella $10M")]))
    ex = ground(TEXT, llm.extract(TEXT, client))
    assert {r.key: r.value for r in ex.requirements} == {"gl.each_occurrence": 1000000, "gl.waiver": True, "general.am_best": "A VIII"}
    assert len(ex.rejected) == 1 and unread(TEXT, ex)
    js = sent[0]["response_format"]["json_schema"]
    assert js["strict"] is True and js["schema"]["additionalProperties"] is False


def test_groq_waits_on_rate_limit_then_caches(groq):
    client, sent = fake(httpx.Response(429, headers={"retry-after": "7"}), reply([("gl.each_occurrence", 1000000, "", "CGL 1M/2M")]))
    waits = []
    llm.extract(TEXT, client, sleep=waits.append)
    llm.extract(TEXT, client)            # served from cache, no third reply is queued
    assert waits == [7.0] and len(sent) == 2


def test_groq_errors_are_readable(groq, monkeypatch):
    for code in (401, 413):
        with pytest.raises(llm.ReaderError):
            llm.extract(TEXT, fake(httpx.Response(code))[0])
    monkeypatch.delenv("GROQ_API_KEY")
    with pytest.raises(llm.ReaderError):
        llm.extract("another contract")


def test_api():
    from fastapi.testclient import TestClient
    from app.server import app
    c = TestClient(app)
    s = c.get("/api/setup").json()
    assert len(s["samples"]) == 4 and all(x["title"] for x in s["samples"])
    x = s["samples"][0]
    r = c.post("/api/review", json={"contract": x["text"], "policy": x["policy"], "extractor": "rules"}).json()
    assert r["counts"] == {"met": 5, "gap": 4, "advisor": 2} and r["email"]
    assert c.post("/api/review", json={"contract": x["text"], "policy": "nobody", "extractor": "rules"}).status_code == 404
