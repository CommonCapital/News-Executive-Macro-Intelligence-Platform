from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, desc
from typing import List, Optional
from app.database import get_db
from app.models import Article
from app.schemas import ArticleResponse
from app.services.scraper import scrape_and_store_articles

router = APIRouter(prefix="/api/news", tags=["News"])

active_connections = set()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.add(websocket)
    try:
        while True:
            # Maintain connection, discard client input for now
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.discard(websocket)
    except Exception:
        active_connections.discard(websocket)

@router.get("", response_model=List[ArticleResponse])
async def get_articles(
    category: Optional[str] = None,
    search: Optional[str] = None,
    sentiment: Optional[str] = None,
    impact_level: Optional[str] = None,
    is_bookmarked: Optional[bool] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Article)

    if category and category.lower() != "all":
        stmt = stmt.where(Article.category == category.lower())
    
    if search:
        search_term = f"%{search}%"
        stmt = stmt.where(
            or_(
                Article.title.ilike(search_term),
                Article.summary.ilike(search_term),
                Article.entities.ilike(search_term)
            )
        )

    if sentiment and sentiment != "All":
        stmt = stmt.where(Article.sentiment.ilike(sentiment))
    
    if impact_level and impact_level != "All":
        stmt = stmt.where(Article.impact_level.ilike(impact_level))

    if is_bookmarked is not None:
        stmt = stmt.where(Article.is_bookmarked == is_bookmarked)

    stmt = stmt.order_by(desc(Article.published_at)).offset((page - 1) * limit).limit(limit)
    result = await db.execute(stmt)
    articles = result.scalars().all()

    response_list = []
    for art in articles:
        entity_list = [e.strip() for e in art.entities.split(",")] if art.entities and art.entities != "Global" else []
        art_dict = art.__dict__.copy()
        art_dict["entity_list"] = entity_list
        response_list.append(art_dict)

    return response_list

@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article_detail(article_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalars().first()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    article.views += 1
    await db.commit()
    await db.refresh(article)

    entity_list = [e.strip() for e in article.entities.split(",")] if article.entities and article.entities != "Global" else []
    art_dict = article.__dict__.copy()
    art_dict["entity_list"] = entity_list
    return art_dict

@router.post("/{article_id}/bookmark", response_model=dict)
async def toggle_bookmark(article_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalars().first()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    article.is_bookmarked = not article.is_bookmarked
    await db.commit()
    return {"status": "success", "is_bookmarked": article.is_bookmarked}

@router.post("/refresh", response_model=dict)
async def refresh_news_feeds(db: AsyncSession = Depends(get_db)):
    inserted_count = await scrape_and_store_articles(db)
    return {"status": "success", "inserted_count": inserted_count}
