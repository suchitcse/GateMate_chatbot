from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.gatemate_bot.config import load_settings
from src.gatemate_bot.rag import KnowledgeBase
from src.gatemate_bot.service import ChatbotService


st.set_page_config(page_title="GateMate Chatbot", page_icon="G", layout="wide")

LOGO_PATH = Path("data/logo.png")
CREATOR_NAME = "Er. Suchit Kumar"

settings = load_settings()
kb = KnowledgeBase(settings=settings)
service = ChatbotService(settings=settings, knowledge_base=kb)


def ensure_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    f"Welcome to {settings.company_name}. I can help you with online courses, "
                    "online study support, humanoid technology, and cloud computing."
                ),
            }
        ]


ensure_session_state()

header_logo_col, header_text_col = st.columns([1, 6])
with header_logo_col:
    st.image(str(LOGO_PATH), width=96)
with header_text_col:
    st.title("GateMate Chatbot")
    st.caption("Professional support for online courses, humanoid technology, and cloud computing")
    st.caption(f"Built by {CREATOR_NAME}")

index_path = Path(settings.index_path)
if not index_path.exists():
    st.warning(
        "Knowledge index is not ready yet. Please run `python scripts/ingest.py` before using the chatbot."
    )

with st.sidebar:
    st.image(str(LOGO_PATH), width=150)
    st.caption(f"Built by {CREATOR_NAME}")
    st.subheader("System")
    st.write(f"Company: `{settings.company_name}`")
    st.write(f"Chat model: `{settings.chat_model}`")
    st.write(f"Embedding model: `{settings.embedding_model}`")
    st.write(f"Index path: `{settings.index_path}`")
    st.write(f"Knowledge folder: `{settings.knowledge_dir}`")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask your question in English...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("GateMate is preparing your answer..."):
            answer = service.answer(prompt)

        st.markdown(answer.text)

    st.session_state.messages.append({"role": "assistant", "content": answer.text})
