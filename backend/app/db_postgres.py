import os
from typing import Optional, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor

POSTGRES_URI = os.getenv("POSTGRES_URI")


def _get_conn():
    if not POSTGRES_URI:
        raise RuntimeError("POSTGRES_URI not set")
    return psycopg2.connect(POSTGRES_URI)


def list_genes(page: int = 1, page_size: int = 20, query: Optional[str] = None, seq_id: Optional[str] = None) -> Dict[str, Any]:
    """Return paginated genes and total count."""
    offset = (page - 1) * page_size
    where_clauses = []
    params = []
    if query:
        where_clauses.append("query ILIKE %s")
        params.append(f"%{query}%")
    if seq_id:
        where_clauses.append("seq_id = %s")
        params.append(seq_id)

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    with _get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(f"SELECT COUNT(*) FROM genes {where_sql}", tuple(params))
            total = cur.fetchone()["count"]
            select_cols = "id, query, seq_id, sequence, gc_content, length"
            cur.execute(
                f"SELECT {select_cols} FROM genes {where_sql} ORDER BY id DESC LIMIT %s OFFSET %s",
                tuple(params) + (page_size, offset),
            )
            rows = cur.fetchall()
    return {"items": rows, "total": int(total), "page": page, "page_size": page_size}


def get_gene_by_id(gene_id: int) -> Optional[Dict[str, Any]]:
    with _get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT id, query, seq_id, sequence, gc_content, length FROM genes WHERE id = %s",
                (gene_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None