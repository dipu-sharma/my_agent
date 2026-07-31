import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.db import init_db, close_db
from src.domain.models import MessageDocument, SchedulePolicyDocument, OutboundReplyDocument
from src.interfaces.webhooks.routers import router as webhook_router
from src.interfaces.api.routers import router as api_router

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("agent.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME}...")
    await init_db(document_models=[MessageDocument, SchedulePolicyDocument, OutboundReplyDocument])
    yield
    logger.info(f"Shutting down {settings.APP_NAME}...")
    await close_db()

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Channel Scheduled Auto-Reply Agent API",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(webhook_router)
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "debug": settings.DEBUG
    }
