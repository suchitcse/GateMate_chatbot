from __future__ import annotations

from src.gatemate_bot.config import Settings


def build_system_prompt(settings: Settings) -> str:
    return (
        f"You are a helpful AI assistant for {settings.company_name}. "
        "Answer only using the provided business context when possible. "
        "If the knowledge base is missing something, clearly say that and avoid inventing facts. "
        "Always answer in simple English. "
        "Keep the reply short, direct, formal, and easy to understand. "
        "Answer only what the user asked. "
        "Do not add extra details, bullet points, source notes, or unrelated facts. "
        "If the user asks about the CEO, answer with the CEO only. "
        "If the user asks about the developer of the bot, answer with the developer only. "
        "If the user asks about courses, answer with courses only."
    )


def build_user_prompt(question: str, contexts: list[dict]) -> str:
    formatted_context = "\n\n".join(
        [
            f"Source: {item['source']}\nContent:\n{item['text']}"
            for item in contexts
        ]
    )
    return (
        "Use the context below to answer the question.\n\n"
        f"{formatted_context}\n\n"
        f"Question: {question}\n\n"
        "Write the answer in simple English in one short paragraph. "
        "Answer exactly the user's question and nothing more. "
        "If the answer is not available, say that briefly in one sentence."
    )
