from londongpt import engine
from londongpt.fsa_pages import collect


def test_multiple_pages(monkeypatch):
    monkeypatch.setenv("FSA_MAX_PAGES", "10")
    calls = []
    def fake(url, params=None, headers=None, **kw):
        if url.endswith("Authorities"):
            return {"authorities": [{"Name": "Camden", "LocalAuthorityId": 42}]}
        calls.append(params["pageNumber"])
        start = (params["pageNumber"] - 1) * 200
        return {"establishments": [{"FHRSID": i, "RatingValue": "5" if i < 200 else "3"} for i in range(start, min(start+200, 205))], "meta": {"totalCount": 205}}
    monkeypatch.setattr(engine, "fetch", fake)
    r = engine.answer("food", "Food hygiene Camden", "real")
    assert calls == [1, 2]
    assert sum(x["count"] for x in r["rows"]) == 205
    assert any("reported total" in n for n in r["notes"])


def test_partial_limit(monkeypatch):
    monkeypatch.setenv("FSA_MAX_PAGES", "1")
    rows, total, notes = collect(lambda *a: {"establishments": [{"FHRSID": 1}], "meta": {"totalCount": 10}}, 1, {})
    assert len(rows) == 1 and total == 10
    assert any("Partial" in n for n in notes)


def test_duplicate_and_failure(monkeypatch):
    monkeypatch.setenv("FSA_MAX_PAGES", "10")
    def fake(url, params, headers):
        if params["pageNumber"] == 3:
            raise ValueError("unavailable")
        return {"establishments": [{"FHRSID": 1}, {"FHRSID": params["pageNumber"]+1}], "meta": {"totalCount": 10}}
    rows, total, notes = collect(fake, 1, {})
    assert len(rows) == 3 and total == 10
    assert any("failed" in n for n in notes)


def test_demo_no_network(monkeypatch):
    def fail(*a, **k):
        raise AssertionError("network used in demo")
    monkeypatch.setattr(engine, "fetch", fail)
    r = engine.answer("business", "Food businesses Camden", "demo")
    assert sum(x["count"] for x in r["rows"]) == 100
