from typing import List, Optional, AsyncIterator
from app.services.ai.base import BaseAIProvider
from app.schemas.ai import Message, ChatResponse, TokenUsage
from app.core.config import settings


class DeepSeekService(BaseAIProvider):
    """
    DeepSeek 使用 OpenAI 兼容 API，通过自定义 base_url 接入。
    """

    @property
    def provider_name(self) -> str:
        return "deepseek"

    @property
    def default_model(self) -> str:
        return settings.DEEPSEEK_MODEL

    @property
    def available_models(self) -> List[str]:
        return [
            "deepseek-chat",
            "deepseek-reasoner",
        ]

    def is_available(self) -> bool:
        return bool(settings.DEEPSEEK_API_KEY)

    def _get_client(self):
        from openai import AsyncOpenAI
        return AsyncOpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL,
        )

    def _build_messages(self, messages: List[Message]) -> List[dict]:
        return [{"role": m.role, "content": m.content} for m in messages]

    async def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        client = self._get_client()
        kwargs = {
            "model": model or self.default_model,
            "messages": self._build_messages(messages),
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        response = await client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        usage = response.usage

        return ChatResponse(
            provider=self.provider_name,
            model=response.model,
            content=choice.message.content or "",
            finish_reason=choice.finish_reason,
            usage=TokenUsage(
                prompt_tokens=usage.prompt_tokens if usage else None,
                completion_tokens=usage.completion_tokens if usage else None,
                total_tokens=usage.total_tokens if usage else None,
            ),
        )

    async def stream_chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncIterator[str]:
        client = self._get_client()
        kwargs = {
            "model": model or self.default_model,
            "messages": self._build_messages(messages),
            "stream": True,
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        async with await client.chat.completions.create(**kwargs) as stream:
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
