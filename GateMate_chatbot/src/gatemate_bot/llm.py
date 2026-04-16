from __future__ import annotations

from openai import APIError, OpenAI, RateLimitError

from src.gatemate_bot.config import Settings


class LLMServiceError(Exception):
    pass


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OpenAI(
            api_key=settings.openai_api_key or "missing-key",
            base_url=settings.openai_base_url,
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        try:
            response = self.client.embeddings.create(
                model=self.settings.embedding_model,
                input=texts,
            )
        except RateLimitError as exc:
            raise LLMServiceError(self._friendly_error_message(exc)) from exc
        except APIError as exc:
            raise LLMServiceError(self._friendly_error_message(exc)) from exc

        return [item.embedding for item in response.data]

    def chat(self, system_prompt: str, user_prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.settings.chat_model,
                temperature=0.2,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except RateLimitError as exc:
            raise LLMServiceError(self._friendly_error_message(exc)) from exc
        except APIError as exc:
            raise LLMServiceError(self._friendly_error_message(exc)) from exc

        return response.choices[0].message.content or ""

    @staticmethod
    def _friendly_error_message(exc: Exception) -> str:
        message = str(exc)
        if "quota" in message.lower() or "429" in message:
            return (
                "Model provider ka quota/rate limit exceed ho gaya hai. "
                "Thodi der baad retry kijiye, ya billing/plan upgrade karke phir test kijiye."
            )
        return (
            "LLM provider se response lene mein problem aa rahi hai. "
            "API key, base URL, model name, aur provider status check kijiye."
        )
