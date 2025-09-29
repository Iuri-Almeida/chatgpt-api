from fastapi import HTTPException

from app.infra.client.linkedin_client import LinkedInClient


class LinkedInService:
    def __init__(self, client: LinkedInClient):
        self.__client = client

    async def create_post(self, text: str) -> dict[str, str | int]:
        try:
            return await self.__client.create_post(text)
        except Exception as e:
            raise HTTPException(status_code=500, detail={"error": str(e)})
