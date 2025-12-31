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
