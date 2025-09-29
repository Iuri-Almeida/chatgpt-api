from pathlib import Path
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = ROOT / ".env"


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    LINKEDIN_POSTER_BASE_URL: str = "http://localhost:8000/posts"

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        env_file_encoding="utf-8",
    )
