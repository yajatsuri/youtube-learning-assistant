"""The answering model. The rest of the app depends only on the LLM protocol."""

from dataclasses import dataclass
from typing import Any, Protocol

from pydantic import BaseModel, ValidationError


class LLMError(Exception):
    """The model could not be reached or returned something unusable."""


class ModelAnswer(BaseModel):
    covered: bool
    answer: str
    sources: list[int]


@dataclass(frozen=True)
class LLMResult:
    answer: ModelAnswer
    input_tokens: int | None
    output_tokens: int | None


class LLM(Protocol):
    name: str

    def generate(self, system: str, prompt: str) -> LLMResult: ...


class GeminiLLM:
    def __init__(self, api_key: str, model: str, timeout_sec: float) -> None:
        from google import genai
        from google.genai import types

        self.name = model
        self._client: Any = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=int(timeout_sec * 1000)),
        )

    def generate(self, system: str, prompt: str) -> LLMResult:
        try:
            response = self._client.models.generate_content(
                model=self.name,
                contents=prompt,
                config={
                    "system_instruction": system,
                    "response_mime_type": "application/json",
                    "response_json_schema": ModelAnswer.model_json_schema(),
                },
            )
        except Exception as error:  # the SDK raises several unrelated types
            raise LLMError(f"Gemini request failed: {error}") from error

        try:
            answer = ModelAnswer.model_validate_json(response.text or "")
        except ValidationError as error:
            raise LLMError("Gemini returned an unreadable answer") from error

        usage = response.usage_metadata
        if usage is None:
            return LLMResult(answer, None, None)
        # Thinking tokens are billed as output.
        output = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
        return LLMResult(answer, usage.prompt_token_count, output)
