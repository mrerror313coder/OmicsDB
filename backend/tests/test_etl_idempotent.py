import types
import psycopg2
import builtins
from backend.scripts import etl


class FakeCursor:
    def __init__(self):
        self.executed = []
        self._rows = []

    def execute(self, sql, params=None):
        self.executed.append((sql, params))

    def fetchone(self):
        return (len(self._rows),)

    def close(self):
        pass


class FakeConn:
    def __init__(self):
        self.cursor_obj = FakeCursor()
        self.committed = 0

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        self.committed += 1

    def close(self):
        pass


def test_etl_uses_on_conflict(monkeypatch):
    # Prepare a raw_logs collection with two entries containing the same sequence (duplicate)
    raw_logs = [
        {"_id": 1, "query": "BRCA1", "payload": {"sequences": ["ATGC"]}},
        {"_id": 2, "query": "BRCA1", "payload": {"sequences": ["ATGC"]}},
    ]

    class FakeRawColl:
        def find(self, q):
            return iter(raw_logs)

        def update_many(self, q, update):
            # ensure processed flag is set
            assert update["$set"]["processed"] is True

    class FakeDB:
        def get_collection(self, name):
            return FakeRawColl()

    class FakeMongoClient:
        def get_default_database(self):
            return FakeDB()

    # monkeypatch pymongo.MongoClient to return fake client
    monkeypatch.setattr(etl, "pymongo", types.SimpleNamespace(MongoClient=lambda uri: FakeMongoClient()))

    fake_conn = FakeConn()

    def fake_connect(uri):
        return fake_conn

    monkeypatch.setattr(etl, "psycopg2", types.SimpleNamespace(connect=fake_connect))

    # Run ETL
    count = etl.run_etl(limit=100)

    # Check that an INSERT ... ON CONFLICT was used
    found_on_conflict = False
    for sql, _ in fake_conn.cursor_obj.executed:
        if "ON CONFLICT" in sql.upper():
            found_on_conflict = True
            break
    assert found_on_conflict
    # processed flag updates should have been attempted and function returns inserted count (approx)
    assert isinstance(count, int)
