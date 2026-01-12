import os
import asyncio
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URI = os.getenv("MONGODB_URI")

# Simple in-memory store used when MongoDB URI is not provided
_in_memory_users = {}
_in_memory_lock = asyncio.Lock()

mongo_client: Optional[AsyncIOMotorClient] = None


def get_user_collection():
    global mongo_client
    if MONGODB_URI:
        if not mongo_client:
            mongo_client = AsyncIOMotorClient(MONGODB_URI)
        db = mongo_client.get_default_database() if mongo_client else None
        if db:
            return db.get_collection("users")
        return None
    return None


async def find_user_by_email(email: str):
    coll = get_user_collection()
    if coll:
        return await coll.find_one({"email": email})
    # fallback to memory
    async with _in_memory_lock:
        return _in_memory_users.get(email)


async def create_user(user_doc: dict):
    coll = get_user_collection()
    if coll:
        result = await coll.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        return user_doc
    async with _in_memory_lock:
        _in_memory_users[user_doc["email"]] = user_doc
        return user_doc


async def get_user_by_id(user_id: str):
    coll = get_user_collection()
    if coll:
        from bson import ObjectId

        doc = await coll.find_one({"_id": ObjectId(user_id)})
        return doc
    # fallback: linear search
    async with _in_memory_lock:
        for u in _in_memory_users.values():
            if str(u.get("_id")) == str(user_id) or u.get("id") == user_id:
                return u
    return None


# Dataset helpers
async def create_dataset(owner_email: str, data: dict):
    coll = get_user_collection()
    dataset = {"owner": owner_email, **data}
    if coll:
        result = await coll.database.get_collection("datasets").insert_one(dataset)
        dataset["_id"] = result.inserted_id
        return dataset
    async with _in_memory_lock:
        datasets = _in_memory_users.setdefault("__datasets__", [])
        dataset["_id"] = len(datasets) + 1
        datasets.append(dataset)
        return dataset


async def list_datasets(owner_email: str):
    coll = get_user_collection()
    if coll:
        cursor = coll.database.get_collection("datasets").find({"owner": owner_email})
        return [d async for d in cursor]
    async with _in_memory_lock:
        datasets = _in_memory_users.get("__datasets__", [])
        return [d for d in datasets if d.get("owner") == owner_email]


async def get_dataset_by_id(ds_id: str, owner_email: str):
    coll = get_user_collection()
    if coll:
        from bson import ObjectId

        collection = coll.database.get_collection("datasets")
        doc = await collection.find_one({
            "_id": ObjectId(ds_id),
            "owner": owner_email,
        })
        return doc
    async with _in_memory_lock:
        datasets = _in_memory_users.get("__datasets__", [])
        for d in datasets:
            if str(d.get("_id")) == str(ds_id) and d.get("owner") == owner_email:
                return d
    return None


async def update_dataset(ds_id: str, owner_email: str, new_data: dict):
    coll = get_user_collection()
    if coll:
        from bson import ObjectId

        collection = coll.database.get_collection("datasets")
        res = await collection.update_one(
            {"_id": ObjectId(ds_id), "owner": owner_email},
            {"$set": new_data},
        )
        if res.modified_count:
            return await get_dataset_by_id(ds_id, owner_email)
        return None
    async with _in_memory_lock:
        datasets = _in_memory_users.get("__datasets__", [])
        for i, d in enumerate(datasets):
            if str(d.get("_id")) == str(ds_id) and d.get("owner") == owner_email:
                datasets[i].update(new_data)
                return datasets[i]
    return None


async def delete_dataset(ds_id: str, owner_email: str):
    coll = get_user_collection()
    if coll:
        from bson import ObjectId

        res = await coll.database.get_collection("datasets").delete_one({"_id": ObjectId(ds_id), "owner": owner_email})
        return res.deleted_count > 0
    async with _in_memory_lock:
        datasets = _in_memory_users.get("__datasets__", [])
        for i, d in enumerate(datasets):
            if str(d.get("_id")) == str(ds_id) and d.get("owner") == owner_email:
                datasets.pop(i)
                return True
    return False


# Raw API log helpers (for OmicsDB ingestion)
async def insert_raw_log(source: str, query: str, payload: dict, meta: dict = None):
    """Insert a raw API response log into MongoDB (collection: raw_logs). Returns the inserted id."""
    coll = get_user_collection()
    log_doc = {
        "source": source,
        "query": query,
        "payload": payload,
        "meta": meta or {},
    }
    if coll:
        res = await coll.database.get_collection("raw_logs").insert_one(log_doc)
        return res.inserted_id
    # in-memory fallback
    async with _in_memory_lock:
        logs = _in_memory_users.setdefault("__raw_logs__", [])
        log_doc["_id"] = len(logs) + 1
        logs.append(log_doc)
        return log_doc["_id"]


async def get_unprocessed_raw_logs(limit: int = 100):
    coll = get_user_collection()
    if coll:
        collection = coll.database.get_collection("raw_logs")
        cursor = collection.find({"processed": {"$ne": True}}).limit(limit)
        return [d async for d in cursor]
    async with _in_memory_lock:
        logs = _in_memory_users.get("__raw_logs__", [])
        return [log for log in logs if not log.get("processed")]


async def mark_raw_log_processed(raw_id, processed_meta: dict = None):
    """Mark the raw log document as processed and attach meta info."""
    coll = get_user_collection()
    if coll:
        from bson import ObjectId

        # allow raw_id as string or ObjectId
        query_id = raw_id
        try:
            query_id = ObjectId(raw_id)
        except Exception:
            pass

        collection = coll.database.get_collection("raw_logs")
        res = await collection.update_one(
            {"_id": query_id},
            {"$set": {"processed": True, "processed_meta": processed_meta or {}}},
        )
        return res.modified_count > 0

    async with _in_memory_lock:
        logs = _in_memory_users.get("__raw_logs__", [])
        for log in logs:
            if str(log.get("_id")) == str(raw_id):
                log["processed"] = True
                log["processed_meta"] = processed_meta or {}
                return True
    return False
