from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from src.gatemate_bot.config import Settings
from src.gatemate_bot.llm import LLMClient, LLMServiceError
from src.gatemate_bot.prompting import build_system_prompt, build_user_prompt
from src.gatemate_bot.rag import KnowledgeBase


@dataclass(slots=True)
class ChatAnswer:
    text: str
    sources: list[dict]


class ChatbotService:
    def __init__(self, settings: Settings, knowledge_base: KnowledgeBase) -> None:
        self.settings = settings
        self.knowledge_base = knowledge_base
        self.llm = LLMClient(settings)

    @staticmethod
    def _time_based_greeting() -> str:
        hour = datetime.now(ZoneInfo("Asia/Kolkata")).hour
        if hour < 12:
            return "Good morning"
        if hour < 17:
            return "Good afternoon"
        return "Good evening"

    def _handle_simple_greeting(self, question: str) -> ChatAnswer | None:
        normalized = question.strip().lower()
        greetings = {
            "hi",
            "hello",
            "hey",
            "good morning",
            "good afternoon",
            "good evening",
            "namaste",
        }
        if normalized not in greetings:
            return None

        return ChatAnswer(
            text=(
                f"{self._time_based_greeting()}! Welcome to {self.settings.company_name}. "
                "I can help you with our online courses, humanoid technology, cloud computing, "
                "and learning support."
            ),
            sources=[],
        )

    def _handle_closing_message(self, question: str) -> ChatAnswer | None:
        normalized = question.strip().lower()
        closing_messages = {
            "ok",
            "okay",
            "ok thanks",
            "okay thanks",
            "thanks",
            "thank you",
            "thankyou",
            "thanks a lot",
            "great thanks",
            "got it thanks",
        }
        if normalized not in closing_messages:
            return None

        return ChatAnswer(
            text=(
                "You're always welcome. GateMate is here whenever you need guidance, "
                "learning support, or your next step."
            ),
            sources=[],
        )

    def answer(self, question: str) -> ChatAnswer:
        greeting_answer = self._handle_simple_greeting(question)
        if greeting_answer:
            return greeting_answer

        closing_answer = self._handle_closing_message(question)
        if closing_answer:
            return closing_answer

        if not self.settings.openai_api_key:
            return ChatAnswer(
                text="`OPENAI_API_KEY` missing hai. `.env` file configure karke app ko dobara run kariye.",
                sources=[],
            )

        try:
            results = self.knowledge_base.search(question, top_k=self.settings.top_k)
        except LLMServiceError as exc:
            return ChatAnswer(text=str(exc), sources=[])
        contexts = [{"source": item.source, "text": item.text} for item in results]

        if not contexts:
            return ChatAnswer(
                text=(
                    "I do not have enough information in the current knowledge base to answer that question. "
                    "Please contact GateMate directly for the latest details."
                ),
                sources=[],
            )

        system_prompt = build_system_prompt(self.settings)
        user_prompt = build_user_prompt(question, contexts)
        try:
            answer_text = self.llm.chat(system_prompt=system_prompt, user_prompt=user_prompt)
        except LLMServiceError as exc:
            return ChatAnswer(text=str(exc), sources=[])

        return ChatAnswer(
            text=answer_text,
            sources=[
                {
                    "source": item.source,
                    "preview": item.text[:200] + ("..." if len(item.text) > 200 else ""),
                }
                for item in results
            ],
        )
