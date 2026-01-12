import pytest
import httpx
from backend.app import alphagenome


class DummyResponse:
    def __init__(self, status_code=200, json_data=None):
        self.status_code = status_code
        self._json = json_data or {}

    def raise_for_status(self):
        if 400 <= self.status_code:
            raise httpx.HTTPStatusError("err", request=None, response=None)

    def json(self):
        return self._json


def test_parse_various_payload_shapes():
    p1 = {"sequences": ["ATGC", {"id": "x", "sequence": "GGCC"}]}
    p2 = {"data": [{"id": "a", "sequence": "ATAT"}]}
    p3 = [{"id": "b", "sequence": "CCGG"}]

    res1 = alphagenome.AlphaGenomeClient._parse_sequences_from_payload(p1)
    res2 = alphagenome.AlphaGenomeClient._parse_sequences_from_payload(p2)
    res3 = alphagenome.AlphaGenomeClient._parse_sequences_from_payload(p3)

    assert any(d["sequence"] == "ATGC" for d in res1)
    assert any(d["id"] == "a" for d in res2)
    assert any(d["id"] == "b" for d in res3)


def test_fetch_gene_stores_raw_and_returns_normalized(monkeypatch):
    sample_payload = {"sequences": ["ATGC"]}

    class FakeClient:
        def get(self, url, params=None, headers=None):
            return DummyResponse(200, sample_payload)

    client = alphagenome.AlphaGenomeClient(api_key="test", api_base="http://x")
    client.client = FakeClient()

    stored = {}

    async def fake_insert_raw_log(source, query, data):
        stored['called'] = True
        stored['payload'] = data

    monkeypatch.setattr(alphagenome.db, "insert_raw_log", fake_insert_raw_log)

    res = client.fetch_gene("BRCA1")

    # ensure we called insert_raw_log and normalized sequences exist
    assert stored.get('called') is True
    assert res.get("_normalized_sequences")


def test_retries_and_backoff(monkeypatch):
    calls = []

    class FailingClient:
        def __init__(self):
            self.attempts = 0

        def get(self, url, params=None, headers=None):
            self.attempts += 1
            calls.append(self.attempts)
            if self.attempts < 3:
                raise httpx.RequestError("fail")
            return DummyResponse(200, {"sequences": ["ATGC"]})

    client = alphagenome.AlphaGenomeClient(api_key="k", max_retries=4, backoff_factor=0.01)
    client.client = FailingClient()

    # monkeypatch insert_raw_log to a no-op
    async def noop(*args, **kwargs):
        return True

    monkeypatch.setattr(alphagenome.db, "insert_raw_log", noop)

    res = client.fetch_gene("X")
    assert res.get("_normalized_sequences")
    assert len(calls) >= 3
