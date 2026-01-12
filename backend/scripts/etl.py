"""Simple ETL script for OmicsDB.

Extracts raw logs from MongoDB, transforms sequences (validation, GC%),
and loads into PostgreSQL.
"""
import os
import re
from typing import Any, List, Dict

import pymongo
import psycopg2

MONGODB_URI = os.getenv("MONGODB_URI")
POSTGRES_URI = os.getenv("POSTGRES_URI")

DNA_RE = re.compile(r'^[ACGTNacgtn]+$')


def is_valid_dna(seq: str) -> bool:
    return bool(seq and DNA_RE.match(seq))


def compute_gc(seq: str) -> float:
    if not seq:
        return 0.0
    s = seq.upper()
    gc = s.count("G") + s.count("C")
    return (gc / len(s)) * 100.0


def _extract_sequences_from_payload(payload: Any) -> List[Any]:
    if not payload:
        return []
    if isinstance(payload, dict):
        if "sequences" in payload and isinstance(payload["sequences"], list):
            return payload["sequences"]
        # fallback: first list value
        for v in payload.values():
            if isinstance(v, list):
                return v
        return []
    if isinstance(payload, list):
        return payload
    return []


def run_etl(limit: int = 100) -> int:
    client = pymongo.MongoClient(MONGODB_URI) if MONGODB_URI else pymongo.MongoClient()
    db = client.get_default_database()
    coll = db.get_collection("raw_logs")
    cursor = coll.find({"processed": {"$ne": True}})
    inserted = 0
    seen = set()
    to_insert = []
    raw_ids = []

    for idx, doc in enumerate(cursor):
        if idx >= limit:
            break
        raw_ids.append(doc.get("_id"))
        query = doc.get("query")
        payload = doc.get("payload", {})
        sequences = _extract_sequences_from_payload(payload)
        for entry in sequences:
            seq = entry.get("sequence") if isinstance(entry, dict) else entry
            if not seq or not is_valid_dna(seq):
                continue
            key = (query, seq)
            if key in seen:
                continue
            seen.add(key)
            to_insert.append((query, None, seq, compute_gc(seq), len(seq)))

    if to_insert:
        conn = psycopg2.connect(POSTGRES_URI)
        cur = conn.cursor()
        for row in to_insert:
            cur.execute(
                "INSERT INTO genes (query, seq_id, sequence, gc_content, length) VALUES (%s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                row,
            )
        conn.commit()
        inserted = len(to_insert)

    if raw_ids:
        try:
            coll.update_many({"_id": {"$in": raw_ids}}, {"$set": {"processed": True}})
        except Exception:
            # best-effort mark processed
            pass

    return int(inserted)
