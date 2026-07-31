import logging
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import redis.asyncio as aioredis
from src.config import settings

logger = logging.getLogger("agent.db")

class Database:
    client: AsyncIOMotorClient = None
    redis: aioredis.Redis = None

db = Database()

async def init_db(document_models: list = None):
    """Initialize Async MongoDB (Beanie) and Redis connections."""
    if document_models is None:
        document_models = []

    logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}...")
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    
    await init_beanie(
        database=db.client[settings.MONGODB_DB_NAME],
        document_models=document_models
    )
    logger.info("MongoDB (Beanie) initialized successfully.")

    logger.info(f"Connecting to Redis at {settings.REDIS_URL}...")
    db.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    logger.info("Redis initialized successfully.")

async def close_db():
    """Close MongoDB and Redis connections cleanly."""
    if db.client:
        db.client.close()
        logger.info("MongoDB client closed.")
    if db.redis:
        await db.redis.aclose()
        logger.info("Redis connection closed.")
