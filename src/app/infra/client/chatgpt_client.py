import json

from openai import AsyncOpenAI

from app.config.settings import Settings
from app.utils.prompt import SYSTEM_PROMPT


class ChatGPTClient:
    def __init__(self, settings: Settings):
        self.__settings = settings

        self.__client = AsyncOpenAI(api_key=self.__settings.OPENAI_API_KEY)

    async def call_chatgpt(self, user_prompt: str) -> dict[str, str]:
        resp = await self.__client.responses.create(
            model="gpt-5-nano",
            input=user_prompt,
            instructions=SYSTEM_PROMPT
        )

        return json.loads(resp.output_text)
