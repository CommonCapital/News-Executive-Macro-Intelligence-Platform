from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from collections import Counter
from app.database import get_db
from app.models import Article
from app.schemas import AnalyticsStats

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/stats", response_model=AnalyticsStats)
async def get_analytics_stats(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article))
    articles = result.scalars().all()

    total = len(articles)
    if total == 0:
        return AnalyticsStats(
            total_articles=0,
            geopolitical_risk_index=50.0,
            market_mood=0.0,
            category_distribution={"geopolitics": 0, "geoeconomics": 0, "market": 0},
            sentiment_distribution={"Bullish": 0, "Bearish": 0, "Neutral": 0},
            top_entities=[]
        )

    categories = Counter(art.category for art in articles)
    sentiments = Counter(art.sentiment for art in articles)

    # Calculate Geopolitical Risk Index (0 to 100)
    high_impact_geo = sum(1 for art in articles if art.impact_level == "High" and art.category in ("geopolitics", "geoeconomics"))
    total_geo = sum(1 for art in articles if art.category in ("geopolitics", "geoeconomics"))
    base_risk = (high_impact_geo / total_geo * 100) if total_geo > 0 else 50.0
    # adjust by bearish sentiment
    bearish_ratio = sentiments["Bearish"] / total
    risk_index = min(100.0, max(0.0, round(base_risk * 0.7 + bearish_ratio * 30.0 + 25.0, 1)))

    # Calculate Market Mood (-100 to +100)
    market_arts = [art for art in articles if art.category == "market"]
    if market_arts:
        avg_score = sum(art.sentiment_score for art in market_arts) / len(market_arts)
    else:
        avg_score = sum(art.sentiment_score for art in articles) / total
    market_mood = round(avg_score * 100, 1)

    # Entity frequencies
    entity_counter = Counter()
    for art in articles:
        if art.entities and art.entities != "Global":
            for e in art.entities.split(","):
                e_clean = e.strip()
                if e_clean:
                    entity_counter[e_clean] += 1

    top_entities = [{"entity": k, "count": v} for k, v in entity_counter.most_common(8)]

    return AnalyticsStats(
        total_articles=total,
        geopolitical_risk_index=risk_index,
        market_mood=market_mood,
        category_distribution=dict(categories),
        sentiment_distribution=dict(sentiments),
        top_entities=top_entities
    )
