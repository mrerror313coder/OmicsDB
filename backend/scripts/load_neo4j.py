"""Simple loader to push relationships into Neo4j (placeholder)

Connects to Postgres to read genes and creates Gene nodes in Neo4j.
"""
import os
from neo4j import GraphDatabase
import psycopg2

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
POSTGRES_URI = os.getenv("POSTGRES_URI")


def load_genes_to_neo4j(limit: int = 1000):
    if not NEO4J_URI:
        raise RuntimeError("NEO4J_URI is required")
    conn = psycopg2.connect(POSTGRES_URI)
    cur = conn.cursor()
    cur.execute("SELECT seq_id, sequence FROM genes LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as session:
        for seq_id, sequence in rows:
            session.run(
                "MERGE (g:Gene {id: $id}) SET g.sequence = $sequence",
                id=str(seq_id or ""),
                sequence=sequence,
            )
    driver.close()


if __name__ == "__main__":
    load_genes_to_neo4j()
