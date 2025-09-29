from fastapi import (
    APIRouter,
    Depends
)

from app.application.services.chatgpt_service import ChatGPTService
from app.application.services.linkedin_service import LinkedInService
from app.utils.provider import (
    get_chatgpt_service,
    get_linkedin_service
)

router = APIRouter(prefix="/chatgpt", tags=["chatgpt"])


@router.post("/generate")
async def chatgpt(
    user_prompt: str,
    chatgpt_service: ChatGPTService = Depends(get_chatgpt_service),
    linkedin_service: LinkedInService = Depends(get_linkedin_service)
):
    en_content, pt_content = await chatgpt_service.generate(user_prompt)

    await linkedin_service.create_post(en_content)
    await linkedin_service.create_post(pt_content)

    return {"status": 201, "message": "Posts created!"}
