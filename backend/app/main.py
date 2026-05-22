import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import uvicorn

import asyncio
import json
from app.config import settings
from app.database import init_db, AsyncSessionLocal
from app.services.scraper import seed_initial_articles, scrape_and_store_articles, redis_client
from app.routers import news, analytics
from app.routers.news import active_connections

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def background_scraping_loop():
    logger.info(f"Starting background scraper loop (interval: {settings.SCRAPE_INTERVAL_SECONDS}s)...")
    try:
        while True:
            await asyncio.sleep(settings.SCRAPE_INTERVAL_SECONDS)
            logger.info("Background scraper: executing scheduled RSS feed scan...")
            async with AsyncSessionLocal() as session:
                try:
                    inserted = await scrape_and_store_articles(session)
                    logger.info(f"Background scraper: completed scan. Ingested {inserted} new items.")
                except Exception as e:
                    logger.error(f"Background scraper encountered an error during sweep: {e}", exc_info=True)
    except asyncio.CancelledError:
        logger.info("Background scraper task cancelled.")

async def redis_pubsub_listener():
    logger.info("Starting Redis Pub/Sub listener for channel 'news:updates'...")
    try:
        pubsub = redis_client.pubsub()
        await pubsub.subscribe("news:updates")
        
        async for message in pubsub.listen():
            if message and message["type"] == "message":
                try:
                    article_data = json.loads(message["data"])
                    logger.info(f"Redis Pub/Sub: received article '{article_data['title'][:40]}...'. Broadcasting to WS.")
                    
                    if active_connections:
                        for websocket in list(active_connections):
                            try:
                                await websocket.send_json(article_data)
                            except Exception as ws_err:
                                logger.warning(f"Error sending websocket data: {ws_err}")
                                active_connections.discard(websocket)
                except Exception as parse_err:
                    logger.error(f"Error parsing Redis pub/sub data: {parse_err}")
    except asyncio.CancelledError:
        logger.info("Redis Pub/Sub listener task cancelled.")
    except Exception as e:
        logger.error(f"Redis Pub/Sub listener encountered error: {e}", exc_info=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database...")
    await init_db()
    
    logger.info("Seeding initial news database...")
    async with AsyncSessionLocal() as session:
        await seed_initial_articles(session)
        # Always trigger a startup live RSS feed sweep so the user immediately gets fresh breaking news
        logger.info("Executing startup live RSS sweep...")
        try:
            inserted = await scrape_and_store_articles(session)
            logger.info(f"Startup sweep complete. Ingested {inserted} new items.")
        except Exception as e:
            logger.error(f"Startup RSS sweep failed: {e}")
            
    # Start background ingestion and Redis streaming tasks
    scraper_task = asyncio.create_task(background_scraping_loop())
    pubsub_task = asyncio.create_task(redis_pubsub_listener())
    
    logger.info("Application ready.")
    yield
    
    logger.info("Application shutting down.")
    scraper_task.cancel()
    pubsub_task.cancel()
    try:
        await asyncio.gather(scraper_task, pubsub_task, return_exceptions=True)
    except Exception as gather_err:
        logger.error(f"Error gathering background tasks: {gather_err}")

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

