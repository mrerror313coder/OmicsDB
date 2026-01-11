import types
from backend.app.alphagenome import AlphaGenomeClient


class DummyResp:
    def __init__(self, json_data):
        self._json = json_data

    def json(self):
        return self._json

    def raise_for_status(self):
        return None


def test_fetch_gene(monkeypatch):
    client = AlphaGenomeClient(api_key="dummy")

    def fake_get(url, params=None, headers=None):
        return DummyResp({"sequences": ["ATGC", {"id": "s1", "sequence": "GGCC"}]})

    monkeypatch.setattr(client, "client", types.SimpleNamespace(get=fake_get))
    data = client.fetch_gene("BRCA1")
    assert "sequences" in data
    assert data.get("_normalized_sequences") is not None
