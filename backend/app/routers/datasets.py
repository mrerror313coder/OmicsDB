from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from .. import db
from .auth import get_current_user

router = APIRouter()


class DatasetIn(BaseModel):
    name: str
    description: Optional[str] = None


class DatasetOut(BaseModel):
    id: str
    name: str
    description: Optional[str] = None


@router.post("/", response_model=DatasetOut)
async def create_dataset(payload: DatasetIn, current_user=Depends(get_current_user)):
    owner = current_user.get("email")
    created = await db.create_dataset(owner, payload.dict())
    return {"id": str(created.get("_id")), "name": created.get("name"), "description": created.get("description")}


@router.get("/", response_model=List[DatasetOut])
async def list_datasets(current_user=Depends(get_current_user)):
    owner = current_user.get("email")
    items = await db.list_datasets(owner)
    return [{"id": str(i.get("_id")), "name": i.get("name"), "description": i.get("description")} for i in items]


@router.get("/{ds_id}", response_model=DatasetOut)
async def get_dataset(ds_id: str, current_user=Depends(get_current_user)):
    owner = current_user.get("email")
    ds = await db.get_dataset_by_id(ds_id, owner)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {"id": str(ds.get("_id")), "name": ds.get("name"), "description": ds.get("description")}


@router.put("/{ds_id}", response_model=DatasetOut)
async def update_dataset(ds_id: str, payload: DatasetIn, current_user=Depends(get_current_user)):
    owner = current_user.get("email")
    ds = await db.update_dataset(ds_id, owner, payload.dict())
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found or not updated")
    return {"id": str(ds.get("_id")), "name": ds.get("name"), "description": ds.get("description")}


@router.delete("/{ds_id}")
async def delete_dataset(ds_id: str, current_user=Depends(get_current_user)):
    owner = current_user.get("email")
    ok = await db.delete_dataset(ds_id, owner)
    if not ok:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {"ok": True}
