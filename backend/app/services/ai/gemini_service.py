from typing import List, Optional, AsyncIterator
from app.services.ai.base import BaseAIProvider
from app.schemas.ai import Message, ChatResponse, TokenUsage
from app.core.config import settings


class GeminiService(BaseAIProvider):

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def default_model(self) -> str:
        return settings.GEMINI_MODEL

    @property
    def available_models(self) -> List[str]:
        return [
            "gemini-2.0-flash",
            "gemini-2.0-flash-lite",
            "gemini-1.5-pro",
            "gemini-1.5-flash",
            "gemini-1.5-flash-8b",
        ]

    def is_available(self) -> bool:
        return bool(settings.GEMINI_API_KEY)

    def _get_client(self):
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        return genai

    def _convert_messages(self, messages: List[Message]):
        """将标准 messages 格式转换为 Gemini 的 contents 格式"""
        system_parts = []
        history = []
        last_user_content = None

        for m in messages:
            if m.role == "system":
                system_parts.append(m.content)
            elif m.role == "user":
                last_user_content = m.content
                history.append({"role": "user", "parts": [m.content]})
            elif m.role == "assistant":
                history.append({"role": "model", "parts": [m.content]})

        system_instruction = "\n".join(system_parts) if system_parts else None
        # 最后一条 user 消息作为当前输入，其余作为历史
        chat_history = history[:-1] if history and history[-1]["role"] == "user" else history
        return system_instruction, chat_history, last_user_content

    async def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        import asyncio
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        system_instruction, chat_history, user_input = self._convert_messages(messages)

        model_name = model or self.default_model
        generation_config = {}
        if temperature is not None:
            generation_config["temperature"] = temperature
        if max_tokens is not None:
            generation_config["max_output_tokens"] = max_tokens

        gen_model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction,
            generation_config=generation_config if generation_config else None,
        )

        chat_session = gen_model.start_chat(history=chat_history)
        response = await asyncio.to_thread(chat_session.send_message, user_input or "")

        usage = response.usage_metadata
        return ChatResponse(
            provider=self.provider_name,
            model=model_name,
            content=response.text,
            finish_reason=str(response.candidates[0].finish_reason) if response.candidates else None,
            usage=TokenUsage(
                prompt_tokens=usage.prompt_token_count if usage else None,
                completion_tokens=usage.candidates_token_count if usage else None,
                total_tokens=usage.total_token_count if usage else None,
            ),
        )

    async def stream_chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncIterator[str]:
        import asyncio
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        system_instruction, chat_history, user_input = self._convert_messages(messages)

        model_name = model or self.default_model
        generation_config = {}
        if temperature is not None:
            generation_config["temperature"] = temperature
        if max_tokens is not None:
            generation_config["max_output_tokens"] = max_tokens

        gen_model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction,
            generation_config=generation_config if generation_config else None,
        )

        chat_session = gen_model.start_chat(history=chat_history)

        def _stream():
            return chat_session.send_message(user_input or "", stream=True)

        stream = await asyncio.to_thread(_stream)
        for chunk in stream:
            if chunk.text:
                yield chunk.text
