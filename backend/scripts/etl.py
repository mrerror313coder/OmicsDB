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
    if not MONGODB_URI:
        raise RuntimeError("MONGODB_URI is required")
    if not POSTGRES_URI:
        raise RuntimeError("POSTGRES_URI is required")

    mongo = pymongo.MongoClient(MONGODB_URI)
    db = mongo.get_default_database()
    raw_coll = db.get_collection("raw_logs")

    rows_to_insert = []
    processed_ids = []

    for raw in raw_coll.find({"processed": {"$ne": True}}).limit(limit):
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

    # Load to Postgres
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
        execute_values(
            cur,
            "INSERT INTO genes (query, seq_id, sequence, gc_content, length) VALUES %s",
            rows_to_insert,
        )
        conn.commit()
        cur.close()
        conn.close()

    # mark processed
    if processed_ids:
        raw_coll.update_many({"_id": {"$in": processed_ids}}, {"$set": {"processed": True}})

    return len(rows_to_insert)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-once", action="store_true")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    count = run_etl(limit=args.limit)
    print(f"Inserted {count} sequences into Postgres")
