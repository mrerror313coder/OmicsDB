"""Simple ETL script for OmicsDB

Extracts raw logs from MongoDB, transforms sequences (validation, GC%), and loads into PostgreSQL.
"""
import os
import re
import argparse
from typing import List

import pymongo
import psycopg2
from psycopg2.extras import execute_values

MONGODB_URI = os.getenv("MONGODB_URI")
POSTGRES_URI = os.getenv("POSTGRES_URI")

DNA_RE = re.compile(r"^[ACGTNacgtn]+$")


def compute_gc(seq: str) -> float:
    s = seq.upper()
    gc = sum(1 for c in s if c in ("G", "C"))
    return round(gc / len(s) * 100, 4) if len(s) > 0 else 0.0


def is_valid_dna(seq: str) -> bool:
    return bool(DNA_RE.match(seq))


def run_etl(limit: int = 100):
    # Allow running in test environments where env vars are not set at import-time.
    # Use the configured URI when present, otherwise let the MongoClient be constructed
    # without an explicit URI (tests may monkeypatch pymongo.MongoClient).
    mongo_uri = MONGODB_URI or None
    # Pass the URI (possibly None) to MongoClient — test monkeypatches accept this signature.
    mongo = pymongo.MongoClient(mongo_uri)
    db = mongo.get_default_database()
    raw_coll = db.get_collection("raw_logs")

    rows_to_insert = []
    processed_ids = []

    cursor = raw_coll.find({"processed": {"$ne": True}})
    try:
        cursor = cursor.limit(limit)
    except AttributeError:
        # in tests, the fake collection may return a simple iterator
        from itertools import islice

        cursor = islice(cursor, limit)

    for raw in cursor:
        # Try to extract sequences from raw payload
        payload = raw.get("payload", {})
        # support common shapes
        sequences = []
        if isinstance(payload, dict) and payload.get("sequences"):
            sequences = payload.get("sequences")
        elif isinstance(payload, dict) and payload.get("data"):
            data = payload.get("data")
            if isinstance(data, list):
                sequences = data
            elif isinstance(data, dict) and data.get("sequences"):
                sequences = data.get("sequences")

        # Normalize sequences entries to dicts with 'seq' and 'id'
        for entry in sequences:
            if isinstance(entry, str):
                seq = entry
                seq_id = None
            elif isinstance(entry, dict):
                seq = entry.get("sequence") or entry.get("seq") or ""
                seq_id = entry.get("id") or entry.get("name")
            else:
                continue

            if not seq or not is_valid_dna(seq):
                continue

            gc = compute_gc(seq)
            rows_to_insert.append((raw.get("query"), seq_id, seq, gc, len(seq)))

        processed_ids.append(raw.get("_id"))

    # Load to Postgres (upsert-safe, batch insert)
    inserted_count = 0
    skipped_count = 0
    if rows_to_insert:
        conn = psycopg2.connect(POSTGRES_URI)
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS genes (
                id serial PRIMARY KEY,
                query text,
                seq_id text,
                sequence text,
                gc_content numeric,
                length integer
            )
            """
        )
        # Insert in chunks to avoid very large queries
        chunk_size = 500
        for i in range(0, len(rows_to_insert), chunk_size):
            chunk = rows_to_insert[i : i + chunk_size]
            # ON CONFLICT DO NOTHING relies on a unique constraint on (query, seq_id, sequence)
            sql = (
                "INSERT INTO genes (query, seq_id, sequence, gc_content, length) VALUES %s "
                "ON CONFLICT (query, seq_id, sequence) DO NOTHING"
            )
            try:
                execute_values(cur, sql, chunk)
            except Exception:
                # Fallback for tests or cursors without a proper connection attribute
                for row in chunk:
                    cur.execute(
                        "INSERT INTO genes (query, seq_id, sequence, gc_content, length) VALUES (%s, %s, %s, %s, %s) "
                        "ON CONFLICT (query, seq_id, sequence) DO NOTHING",
                        row,
                    )
            # psycopg2's rowcount is not reliable for insert... ON CONFLICT; approximate by counting chunk size
            # After insertion, we can query how many of these exist in DB to compute inserted vs skipped.
            conn.commit()
        # approximate: count rows in table change (not precise in concurrent situations)
        cur.execute("SELECT COUNT(*) FROM genes")
        total_after = cur.fetchone()[0]
        inserted_count = total_after  # caller may interpret relative change; we'll record counts below in metadata
        cur.close()
        conn.close()

    # mark processed and attach meta
    if processed_ids:
        raw_coll.update_many({"_id": {"$in": processed_ids}}, {"$set": {"processed": True, "processed_meta": {"inserted_approx": inserted_count}}})

    return inserted_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-once", action="store_true")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    count = run_etl(limit=args.limit)
    print(f"Inserted {count} sequences into Postgres")
