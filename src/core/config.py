from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Data Scraper Enterprise"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    API_KEY_HEADER: str = "X-API-Key"
    
    SUPABASE_URL: str
    SUPABASE_KEY: str
    
    OPENAI_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    
    MAX_CONCURRENT_SCRAPES: int = 5
    DEFAULT_TIMEOUT_MS: int = 30000

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
