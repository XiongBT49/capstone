from __future__ import annotations

import json
import os
import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI


def load_env_file(path: Path) -> bool:
    if not path.exists():
        return False
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
    return True


def load_project_env() -> list[str]:
    root = Path(__file__).resolve().parents[1]
    paths = [Path.cwd() / ".env", root / ".env"]
    loaded: list[str] = []
    seen: set[Path] = set()
    for path in paths:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        if load_env_file(resolved):
            loaded.append(str(resolved))
    return loaded


def env_int(name: str, default: int) -> int:
    value = os.getenv(name, "").strip()
    return int(value) if value else default


@dataclass
class LLMConfig:
    provider: str
    model: str
    base_url: str
    api_key: str
    timeout: int = 60


@dataclass
class LLMResponse:
    content: str
    metadata: dict[str, Any]


class InvalidJSONResponseError(RuntimeError):
    """The provider returned content that could not be parsed as a JSON object."""


class OpenAICompatibleClient:
    def __init__(self, config: LLMConfig, env_files: list[str] | None = None):
        self.config = config
        self.env_files = env_files or []
        self._chat_model = ChatOpenAI(
            model=self.config.model,
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            max_retries=0,
        )

    @classmethod
    def from_env(cls) -> "OpenAICompatibleClient":
        env_files = load_project_env()
        provider = os.getenv("LLM_PROVIDER", "deepseek").strip().lower()
        if provider == "deepseek":
            api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
            if not api_key:
                raise RuntimeError("DEEPSEEK_API_KEY is required for LLM runs. Set it in .env or the shell environment.")
            return cls(
                LLMConfig(
                    provider="deepseek",
                    model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip() or "deepseek-chat",
                    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1").strip()
                    or "https://api.deepseek.com/v1",
                    api_key=api_key,
                    timeout=env_int("LLM_TIMEOUT", 60),
                ),
                env_files,
            )
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for LLM runs. Set it in .env or the shell environment.")
        return cls(
            LLMConfig(
                provider=provider or "openai-compatible",
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini",
                base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
                or "https://api.openai.com/v1",
                api_key=api_key,
                timeout=env_int("LLM_TIMEOUT", 60),
            ),
            env_files,
        )

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        return self.chat_with_metadata(messages, temperature).content

    async def achat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        return (await self.achat_with_metadata(messages, temperature)).content

    def chat_with_metadata(self, messages: list[dict[str, str]], temperature: float = 0.2) -> LLMResponse:
        return self._chat_sync(messages, temperature)

    async def achat_with_metadata(
        self, messages: list[dict[str, str]], temperature: float = 0.2
    ) -> LLMResponse:
        return await self._chat_async(messages, temperature)

    def _invoke_kwargs(self, temperature: float) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }
        if self.config.provider == "deepseek":
            kwargs["extra_body"] = {"thinking": {"type": "disabled"}}
        return kwargs

    @staticmethod
    def _lc_messages(messages: list[dict[str, str]]) -> list[SystemMessage | HumanMessage]:
        converted: list[SystemMessage | HumanMessage] = []
        for message in messages:
            if message["role"] == "system":
                converted.append(SystemMessage(content=message["content"]))
            else:
                converted.append(HumanMessage(content=message["content"]))
        return converted

    def _chat_sync(self, messages: list[dict[str, str]], temperature: float) -> LLMResponse:
        response = self._chat_model.invoke(self._lc_messages(messages), **self._invoke_kwargs(temperature))
        return self._response(response)

    async def _chat_async(self, messages: list[dict[str, str]], temperature: float) -> LLMResponse:
        response = await self._chat_model.ainvoke(self._lc_messages(messages), **self._invoke_kwargs(temperature))
        return self._response(response)

    @classmethod
    def _response(cls, response: Any) -> LLMResponse:
        metadata = {
            "id": getattr(response, "id", None),
            "response_metadata": getattr(response, "response_metadata", {}) or {},
            "usage_metadata": getattr(response, "usage_metadata", {}) or {},
        }
        return LLMResponse(cls._message_content(response), metadata)

    @staticmethod
    def _message_content(response: Any) -> str:
        content = response.content
        if isinstance(content, list):
            content = "".join(str(item) for item in content)
        if not content:
            raise RuntimeError(f"LLM response has empty content: {response}")
        return str(content)


def extract_json_object(text: str) -> dict[str, Any]:
    clean = text.strip()
    if clean.startswith("```"):
        clean = clean.strip("`")
        if clean.startswith("json"):
            clean = clean[4:].strip()
    try:
        return json.loads(clean)
    except json.JSONDecodeError as first_error:
        start = clean.find("{")
        end = clean.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise InvalidJSONResponseError(_json_error_message(first_error, clean)) from first_error
        try:
            return json.loads(clean[start : end + 1])
        except json.JSONDecodeError as second_error:
            raise InvalidJSONResponseError(_json_error_message(second_error, clean)) from second_error


def _json_error_message(error: json.JSONDecodeError, text: str) -> str:
    start = max(error.pos - 300, 0)
    end = min(error.pos + 300, len(text))
    snippet = text[start:end].replace("\n", "\\n")
    return f"LLM returned invalid JSON at char {error.pos}: {error.msg}. Snippet: {snippet}"
