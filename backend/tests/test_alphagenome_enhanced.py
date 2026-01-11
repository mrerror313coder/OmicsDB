import types
import time
import httpx
import pytest
from backend.app.alphagenome import AlphaGenomeClient


class DummyResp:
    def __init__(self, json_data):
        self._json = json_data

    def json(self):
        return self._json

    def raise_for_status(self):
        return None


def test_parse_various_shapes():
    client = AlphaGenomeClient()

    payload1 = {"sequences": ["ATGC", {"id": "s1", "sequence": "GGCC"}]}
    seqs1 = client._parse_sequences_from_payload(payload1)
    assert any(s["sequence"] == "ATGC" for s in seqs1)
    assert any(s.get("id") == "s1" for s in seqs1)

    payload2 = {"data": [{"sequence": "AAAA"}, {"seq": "CCCC"}]}
    seqs2 = client._parse_sequences_from_payload(payload2)
    assert len(seqs2) == 2

    payload3 = [{"id": "s1", "sequence": "GGCC"}, "TTTT"]
    seqs3 = client._parse_sequences_from_payload(payload3)
    assert len(seqs3) == 2


def test_fetch_gene_retries(monkeypatch):
    # simulate transient failure on first call then success
    client = AlphaGenomeClient(max_retries=3, backoff_factor=0.01, timeout=1)

    calls = {"n": 0}

    def fake_get(url, params=None, headers=None):
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectError("connection failed")
        return DummyResp({"sequences": ["ATGC"]})

    monkeypatch.setattr(client, "client", types.SimpleNamespace(get=fake_get))
    data = client.fetch_gene("BRCA1")
    assert data is not None
    assert data.get("_normalized_sequences")


def test_fetch_gene_fails_after_retries(monkeypatch):
    client = AlphaGenomeClient(max_retries=2, backoff_factor=0.01, timeout=1)

    def always_fail(url, params=None, headers=None):
        raise httpx.ConnectError("nope")

    monkeypatch.setattr(client, "client", types.SimpleNamespace(get=always_fail))
    with pytest.raises(httpx.RequestError):
        client.fetch_gene("BRCA1")
