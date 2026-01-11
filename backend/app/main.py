import os
from typing import Optional

from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient


app = FastAPI(title="ADBMS API")


MONGODB_URI = os.getenv("MONGODB_URI")
mongo_client = None  # type: Optional[AsyncIOMotorClient]


def get_db_client() -> Optional[AsyncIOMotorClient]:
    return mongo_client


@app.on_event("startup")
async def on_startup():
    mongo_uri = MONGODB_URI or "mongodb://localhost:27017"
    # set module-level mongo_client without using the `global` statement
    globals()["mongo_client"] = AsyncIOMotorClient(mongo_uri)


@app.on_event("shutdown")
async def on_shutdown():
    mc = globals().get("mongo_client")
    if mc:
        mc.close()
        globals()["mongo_client"] = None


@app.get("/health")
async def health():
    return {"status": "ok"}


# Mount routers
from .routers import auth, datasets, alphagenome, genes  # noqa: E402

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(datasets.router, prefix="/datasets", tags=["datasets"])
app.include_router(alphagenome.router, prefix="/alphagenome", tags=["alphagenome"])
app.include_router(genes.router, prefix="/genes", tags=["genes"])


