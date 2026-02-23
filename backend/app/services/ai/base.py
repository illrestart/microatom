from abc import ABC, abstractmethod
from typing import List, Optional, AsyncIterator
from app.schemas.ai import Message, ChatResponse


class BaseAIProvider(ABC):
    """所有 AI Provider 的抽象基类"""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider 名称标识"""
        ...

    @property
    @abstractmethod
    def default_model(self) -> str:
        """默认使用的模型"""
        ...

    @property
    @abstractmethod
    def available_models(self) -> List[str]:
        """该 Provider 支持的模型列表"""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """检查 API Key 是否已配置"""
        ...

    @abstractmethod
    async def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        """发送对话请求并返回响应"""
        ...

    @abstractmethod
    async def stream_chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncIterator[str]:
        """流式对话，逐 token 返回内容"""
        ...
