from __future__ import annotations

from dataclasses import dataclass
import json
from math import sqrt
from pathlib import Path

from PyPDF2 import PdfReader

from src.gatemate_bot.config import Settings
from src.gatemate_bot.llm import LLMClient


@dataclass(slots=True)
class SearchResult:
    source: str
    text: str
    score: float


class KnowledgeBase:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)

    def build_index(self) -> dict:
        knowledge_dir = Path(self.settings.knowledge_dir)
        knowledge_dir.mkdir(parents=True, exist_ok=True)

        files = [
            *knowledge_dir.rglob("*.txt"),
            *knowledge_dir.rglob("*.md"),
            *knowledge_dir.rglob("*.pdf"),
        ]
        records: list[dict] = []

        for file_path in files:
            raw_text = self._read_file(file_path)
            chunks = self._chunk_text(raw_text)
            if not chunks:
                continue

            embeddings = self.llm.embed_texts(chunks)
            for chunk, embedding in zip(chunks, embeddings):
                records.append(
                    {
                        "source": str(file_path.relative_to(knowledge_dir)),
                        "text": chunk,
                        "embedding": embedding,
                    }
                )

        index_path = Path(self.settings.index_path)
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(json.dumps(records, ensure_ascii=True, indent=2), encoding="utf-8")

        return {
            "documents": len(files),
            "chunks": len(records),
            "index_path": str(index_path),
        }

    def search(self, query: str, top_k: int | None = None) -> list[SearchResult]:
        index_path = Path(self.settings.index_path)
        if not index_path.exists():
            return []

        records = json.loads(index_path.read_text(encoding="utf-8"))
        if not records:
            return []

        query_embedding = self.llm.embed_texts([query])[0]
        scored = []
        for item in records:
            score = self._cosine_similarity(query_embedding, item["embedding"])
            scored.append(
                SearchResult(
                    source=item["source"],
                    text=item["text"],
                    score=score,
                )
            )

        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[: top_k or self.settings.top_k]

    def _read_file(self, file_path: Path) -> str:
        if file_path.suffix.lower() == ".pdf":
            reader = PdfReader(str(file_path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        return file_path.read_text(encoding="utf-8", errors="ignore")

    def _chunk_text(self, text: str) -> list[str]:
        cleaned = " ".join(text.split())
        if not cleaned:
            return []

        chunk_size = self.settings.max_chunk_size
        overlap = self.settings.chunk_overlap
        start = 0
        chunks = []

        while start < len(cleaned):
            end = start + chunk_size
            chunks.append(cleaned[start:end])
            if end >= len(cleaned):
                break
            start = max(end - overlap, start + 1)

        return chunks

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = sqrt(sum(x * x for x in a))
        norm_b = sqrt(sum(y * y for y in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)
