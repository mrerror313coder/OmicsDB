from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from .. import db_postgres

router = APIRouter()


@router.get("/")
def list_genes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    query: Optional[str] = Query(None),
    seq_id: Optional[str] = Query(None),
):
    try:
        result = db_postgres.list_genes(page=page, page_size=page_size, query=query, seq_id=seq_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{gene_id}")
def get_gene(gene_id: int):
    try:
        gene = db_postgres.get_gene_by_id(gene_id)
        if not gene:
            raise HTTPException(status_code=404, detail="Gene not found")
        return gene
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
