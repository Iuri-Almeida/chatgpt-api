import httpx

from fastapi import HTTPException

from app.config.settings import Settings


class LinkedInClient:
    def __init__(self, settings: Settings):
        self.__settings = settings

    async def create_post(self, text: str, image: str = None) -> dict[str, str | int]:
        url = self.__settings.LINKEDIN_POSTER_BASE_URL
        files = {
            "text": ("post.txt", text, "text/plain")
        }

        if image:
            url = "SET_LINKEDIN_IMAGE_POST_URL"
            files["file"] = {
                "file": ("image.png", image, "image/png")
            }

        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(url, files=files)

        if r.status_code >= 400:
            raise HTTPException(status_code=r.status_code, detail={"body": r.text})

        return r.json()
