import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Global News Aggregator: Geopolitics, Geoeconomics, Markets"
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATABASE_URL: str = f"sqlite+aiosqlite:///{os.path.abspath(os.path.join(BASE_DIR, '..', 'news_aggregator.db'))}"
    REDIS_URL: str = "redis://127.0.0.1:6379/0"
    SCRAPE_INTERVAL_SECONDS: int = 600

    class Config:
        env_file = ".env"

settings = Settings()
