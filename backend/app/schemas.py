from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

class ArticleBase(BaseModel):
    title: str
    summary: str
    full_text: Optional[str] = None
    url: str
    source: str
    category: str
    published_at: datetime
    sentiment: str
    sentiment_score: float
    impact_level: str
    entities: Optional[str] = None
    is_bookmarked: bool = False
    views: int = 0

class ArticleCreate(ArticleBase):
    pass

class ArticleResponse(ArticleBase):
    id: int
    entity_list: List[str] = []

    model_config = ConfigDict(from_attributes=True)

class AnalyticsStats(BaseModel):
    total_articles: int
    geopolitical_risk_index: float  # 0 to 100
    market_mood: float  # -100 to +100
    category_distribution: dict
    sentiment_distribution: dict
    top_entities: List[dict]
