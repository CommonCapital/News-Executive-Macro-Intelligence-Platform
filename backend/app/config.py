from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Global News Aggregator: Geopolitics, Geoeconomics, Markets"
    DATABASE_URL: str = "sqlite+aiosqlite:///./news_aggregator.db"
    SCRAPE_INTERVAL_SECONDS: int = 600

    class Config:
        env_file = ".env"

settings = Settings()
