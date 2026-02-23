from typing import List
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.schemas.ai import ChatRequest, GenerateRequest, ChatResponse, ProvidersResponse
from app.schemas.common import ResponseModel
from app.services.ai import AIService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/providers", response_model=ResponseModel[ProvidersResponse])
async def list_providers():
    """获取所有已配置的 AI Provider 及其支持的模型列表"""
    providers = AIService.list_providers()
    return ResponseModel(data=ProvidersResponse(providers=providers))


@router.post("/chat", response_model=ResponseModel[ChatResponse])
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """
    发送对话请求（非流式）。

    - **provider**: openai | claude | gemini | deepseek
    - **messages**: 对话消息列表，支持 system / user / assistant 角色
    - **model**: 可选，不传则使用 Provider 默认模型
    - **temperature**: 0.0 ~ 2.0，控制随机性
    - **max_tokens**: 最大输出 token 数
    """
    response = await AIService.chat(
        provider=request.provider,
        messages=request.messages,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )
    return ResponseModel(data=response)


@router.post("/chat/stream")
async def stream_chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """
    流式对话，以 Server-Sent Events (text/event-stream) 逐 token 返回内容。
    """
    async def event_generator():
        async for chunk in AIService.stream_chat(
            provider=request.provider,
            messages=request.messages,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        ):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/generate", response_model=ResponseModel[ChatResponse])
async def generate(
    request: GenerateRequest,
    current_user: User = Depends(get_current_user),
):
    """
    单次文本生成（快捷接口，内部将 prompt 包装为单条 user 消息）。
    """
    from app.schemas.ai import Message
    messages = [Message(role="user", content=request.prompt)]
    response = await AIService.chat(
        provider=request.provider,
        messages=messages,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )
    return ResponseModel(data=response)
