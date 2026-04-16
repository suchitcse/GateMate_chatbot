from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    def load_dotenv() -> None:
        # Deploy platforms often inject env vars directly, so dotenv is optional.
        return None


@dataclass(slots=True)
class Settings:
    openai_api_key: str
    openai_base_url: str
    chat_model: str
    embedding_model: str
    company_name: str
    top_k: int
    max_chunk_size: int
    chunk_overlap: int
    knowledge_dir: str
    index_path: str


def load_settings() -> Settings:
    load_dotenv()

    root = Path(__file__).resolve().parents[2]
    knowledge_dir = root / "data" / "knowledge"
    index_path = root / "data" / "index" / "knowledge_index.json"

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        chat_model=os.getenv("CHAT_MODEL", "gpt-4o-mini"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        company_name=os.getenv("SYSTEM_COMPANY_NAME", "GateMate"),
        top_k=int(os.getenv("TOP_K", "4")),
        max_chunk_size=int(os.getenv("MAX_CHUNK_SIZE", "900")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
        knowledge_dir=str(knowledge_dir),
        index_path=str(index_path),
    )
