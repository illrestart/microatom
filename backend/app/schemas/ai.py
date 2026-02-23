from typing import Optional, List, Literal
from pydantic import BaseModel, Field


# ── Request Models ────────────────────────────────────────────────────────────

class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    provider: Literal["openai", "claude", "gemini", "deepseek"]
    messages: List[Message]
    model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, gt=0)
    stream: bool = False


class GenerateRequest(BaseModel):
    provider: Literal["openai", "claude", "gemini", "deepseek"]
    prompt: str
    model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, gt=0)


# ── Response Models ───────────────────────────────────────────────────────────

class TokenUsage(BaseModel):
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


class ChatResponse(BaseModel):
    provider: str
    model: str
    content: str
    usage: Optional[TokenUsage] = None
    finish_reason: Optional[str] = None


class ProviderInfo(BaseModel):
    name: str
    available: bool
    default_model: str
    models: List[str]


class ProvidersResponse(BaseModel):
    providers: List[ProviderInfo]
