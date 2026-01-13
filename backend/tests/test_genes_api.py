from fastapi.testclient import TestClient
from backend.app.main import app

import backend.app.db_postgres as db_pg

client = TestClient(app)


def test_list_genes(monkeypatch):
    sample = {
        "items": [
            {"id": 1, "query": "BRCA1", "seq_id": "s1", "sequence": "ATGC", "gc_content": 50.0, "length": 4}
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
    }

    monkeypatch.setattr(db_pg, "list_genes", lambda page, page_size, query, seq_id: sample)
    resp = client.get("/genes/?page=1&page_size=20")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert len(body["items"]) == 1


def test_get_gene(monkeypatch):
    sample_row = {"id": 1, "query": "BRCA1", "seq_id": "s1", "sequence": "ATGC", "gc_content": 50.0, "length": 4}
    monkeypatch.setattr(db_pg, "get_gene_by_id", lambda gid: sample_row if gid == 1 else None)

    resp = client.get("/genes/1")
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == 1

    resp2 = client.get("/genes/9999")
    assert resp2.status_code == 404
