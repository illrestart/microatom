from typing import List, Optional, AsyncIterator
from app.services.ai.base import BaseAIProvider
from app.schemas.ai import Message, ChatResponse, TokenUsage
from app.core.config import settings


class ClaudeService(BaseAIProvider):

    @property
    def provider_name(self) -> str:
        return "claude"

    @property
    def default_model(self) -> str:
        return settings.ANTHROPIC_MODEL

    @property
    def available_models(self) -> List[str]:
        return [
            "claude-opus-4-6",
            "claude-sonnet-4-6",
            "claude-haiku-4-5-20251001",
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
            "claude-3-opus-20240229",
        ]

    def is_available(self) -> bool:
        return bool(settings.ANTHROPIC_API_KEY)

    def _get_client(self):
        from anthropic import AsyncAnthropic
        return AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    def _split_messages(self, messages: List[Message]):
        """将 system 消息与对话消息分离（Anthropic API 要求分开传入）"""
        system = None
        conversation = []
        for m in messages:
            if m.role == "system":
                system = m.content
            else:
                conversation.append({"role": m.role, "content": m.content})
        return system, conversation

    async def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        client = self._get_client()
        system, conversation = self._split_messages(messages)

        kwargs = {
            "model": model or self.default_model,
            "messages": conversation,
            "max_tokens": max_tokens or 4096,
        }
        if system:
            kwargs["system"] = system
        if temperature is not None:
            kwargs["temperature"] = temperature

        response = await client.messages.create(**kwargs)
        content = response.content[0].text if response.content else ""

        return ChatResponse(
            provider=self.provider_name,
            model=response.model,
            content=content,
            finish_reason=response.stop_reason,
            usage=TokenUsage(
                prompt_tokens=response.usage.input_tokens,
                completion_tokens=response.usage.output_tokens,
                total_tokens=response.usage.input_tokens + response.usage.output_tokens,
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
        system, conversation = self._split_messages(messages)

        kwargs = {
            "model": model or self.default_model,
            "messages": conversation,
            "max_tokens": max_tokens or 4096,
        }
        if system:
            kwargs["system"] = system
        if temperature is not None:
            kwargs["temperature"] = temperature

        async with client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield text
