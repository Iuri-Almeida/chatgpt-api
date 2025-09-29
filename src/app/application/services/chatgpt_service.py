from datetime import datetime
from openai import (
    RateLimitError,
    APIError
)
from fastapi import HTTPException

from app.infra.client.chatgpt_client import ChatGPTClient


class ChatGPTService:
    def __init__(self, client: ChatGPTClient):
        self.__client = client

    async def generate(self, user_prompt: str) -> tuple:
        resp = await self.__call_chatgpt(user_prompt)

        today = datetime.now().strftime('%d-%m-%Y')

        en_file_name = f"{today}_en-us.txt"
        pt_file_name = f"{today}_pt-br.txt"

        self.__write_file(en_file_name, resp["text_en"])
        self.__write_file(pt_file_name, resp["text_pt"])

        return resp["text_en"], resp["text_pt"]

    async def __call_chatgpt(self, user_prompt: str) -> dict[str, str]:
        try:
            return await self.__client.call_chatgpt(user_prompt)
        except RateLimitError as e1:
            raise HTTPException(status_code=429, detail={"error": str(e1)})
        except APIError as e2:
            raise HTTPException(status_code=500, detail={"error": str(e2)})

    def __write_file(self, file_name: str, content: str):
        with open(file=file_name, mode="a", encoding="utf-8") as f:
            f.write(content)

    def __read_file(self, file_name: str) -> str:
        with open(file=file_name, mode="r", encoding="utf-8") as f:
            return f.read()
