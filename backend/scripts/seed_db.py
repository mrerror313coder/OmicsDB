"""Seed the Postgres database with sample gene data for development/testing."""
import os
import psycopg2

POSTGRES_URI = os.getenv("POSTGRES_URI")

SAMPLE_ROWS = [
    ("BRCA1", "s1", "ATGCGCGGTT", 60.0, 10),
    ("TP53", "s2", "ATATATATAT", 0.0, 10),
]


def seed(limit: int = 10):
    if not POSTGRES_URI:
        raise RuntimeError("POSTGRES_URI is required to seed the database")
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
    cur.executemany(
        "INSERT INTO genes (query, seq_id, sequence, gc_content, length) VALUES (%s,%s,%s,%s,%s)",
        SAMPLE_ROWS[:limit],
    )
    conn.commit()
    cur.close()
    conn.close()
    print(f"Inserted {min(limit, len(SAMPLE_ROWS))} sample rows")


if __name__ == "__main__":
    seed()



