from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from ..alphagenome import client

router = APIRouter()


@router.get("/fetch")
async def fetch_gene(query: str = Query(..., min_length=1)):
    try:
        data = client.fetch_gene(query)
        return {"status": "ok", "data": data}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
