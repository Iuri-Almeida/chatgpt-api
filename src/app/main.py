from fastapi import FastAPI

from app.infra.routes import chatgpt

app = FastAPI(title="OpenAI API")

app.include_router(chatgpt.router)
