from typing import Dict, List, Optional, AsyncIterator
from fastapi import HTTPException

from app.services.ai.base import BaseAIProvider
from app.services.ai.openai_service import OpenAIService
from app.services.ai.claude_service import ClaudeService
from app.services.ai.gemini_service import GeminiService
from app.services.ai.deepseek_service import DeepSeekService
from app.schemas.ai import Message, ChatResponse, ProviderInfo


class AIService:
    """
    AI 服务工厂 — 统一入口，根据 provider 名称路由到对应实现。
    """

    _providers: Dict[str, BaseAIProvider] = {
        "openai": OpenAIService(),
        "claude": ClaudeService(),
        "gemini": GeminiService(),
        "deepseek": DeepSeekService(),
    }

    @classmethod
    def get_provider(cls, name: str) -> BaseAIProvider:
        provider = cls._providers.get(name)
        if not provider:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown provider: {name}. Available: {list(cls._providers.keys())}",
            )
        if not provider.is_available():
            raise HTTPException(
                status_code=503,
                detail=f"Provider '{name}' is not configured. Please set the API key.",
            )
        return provider

    @classmethod
    async def chat(
        cls,
        provider: str,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        return await cls.get_provider(provider).chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @classmethod
    async def stream_chat(
        cls,
        provider: str,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncIterator[str]:
        async for chunk in cls.get_provider(provider).stream_chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        ):
            yield chunk

    @classmethod
    def list_providers(cls) -> List[ProviderInfo]:
        return [
            ProviderInfo(
                name=name,
                available=provider.is_available(),
                default_model=provider.default_model,
                models=provider.available_models,
            )
            for name, provider in cls._providers.items()
        ]
