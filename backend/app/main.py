import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import uvicorn

from app.config import settings
from app.database import init_db, AsyncSessionLocal
from app.services.scraper import seed_initial_articles
from app.routers import news, analytics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    await init_db()
    
    logger.info("Seeding initial news database...")
    async with AsyncSessionLocal() as session:
        await seed_initial_articles(session)
    
    logger.info("Application ready.")
    yield
    logger.info("Application shutting down.")

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(news.router)
app.include_router(analytics.router)

@app.get("/")
async def root():
    return {
        "app": settings.PROJECT_NAME,
        "docs_url": "/docs",
        "api_endpoints": ["/api/news", "/api/analytics/stats"]
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

