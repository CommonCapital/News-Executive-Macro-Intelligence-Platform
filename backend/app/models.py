from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from datetime import datetime, timezone
from app.database import Base

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    summary = Column(Text, nullable=False)
    full_text = Column(Text, nullable=True)
    url = Column(String, unique=True, index=True, nullable=False)
    source = Column(String, index=True, nullable=False)
    category = Column(String, index=True, nullable=False)  # geopolitics, geoeconomics, market
    published_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    sentiment = Column(String, nullable=False)  # Bullish, Bearish, Neutral
    sentiment_score = Column(Float, nullable=False, default=0.0)  # -1.0 to 1.0
    impact_level = Column(String, nullable=False, default="Medium")  # High, Medium, Low
    entities = Column(String, nullable=True)  # JSON or comma-separated string e.g. "USA, China, Fed"
    is_bookmarked = Column(Boolean, default=False, index=True)
    views = Column(Integer, default=0)
