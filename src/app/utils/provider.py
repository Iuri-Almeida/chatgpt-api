from functools import lru_cache

from app.config.settings import Settings
from app.application.services.linkedin_service import LinkedInService
from app.application.services.chatgpt_service import ChatGPTService
from app.infra.client.chatgpt_client import ChatGPTClient
from app.infra.client.linkedin_client import LinkedInClient


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

@lru_cache(maxsize=1)
def get_linkedin_client() -> LinkedInClient:
    return LinkedInClient(get_settings())

@lru_cache(maxsize=1)
def get_chatgpt_client() -> ChatGPTClient:
    return ChatGPTClient(get_settings())

def get_linkedin_service() -> LinkedInService:
    return LinkedInService(get_linkedin_client())

def get_chatgpt_service() -> ChatGPTService:
    return ChatGPTService(get_chatgpt_client())
