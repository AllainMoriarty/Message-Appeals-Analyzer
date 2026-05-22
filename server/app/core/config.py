import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    default_model: str = os.getenv("DEFAULT_MODEL", "deepseek/deepseek-v4-flash")
    fallback_model: str = os.getenv("FALLBACK_MODEL", "minimax/minimax-m2.5")
    openrouter_site_url: str = os.getenv("OPENROUTER_SITE_URL", "http://localhost:8000")
    openrouter_site_name: str = os.getenv("OPENROUTER_SITE_NAME", "Message Appeals Analyzer")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
