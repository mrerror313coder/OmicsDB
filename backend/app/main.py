import os
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from mangum import Mangum

app = FastAPI(title="ADBMS API")

MONGODB_URI = os.getenv("MONGODB_URI")
mongo_client: AsyncIOMotorClient | None = None

def get_db_client() -> AsyncIOMotorClient:
    return mongo_client


@app.on_event("startup")
async def on_startup():
    global mongo_client
    mongo_uri = MONGODB_URI or "mongodb://localhost:27017"
    mongo_client = AsyncIOMotorClient(mongo_uri)


@app.on_event("shutdown")
async def on_shutdown():
    global mongo_client
    if mongo_client:
        mongo_client.close()


@app.get("/health")
async def health():
    return {"status": "ok"}


# Mount routers
from .routers import auth, datasets  # noqa: E402
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(datasets.router, prefix="/datasets", tags=["datasets"])

# AWS Lambda handler
handler = Mangum(app)
