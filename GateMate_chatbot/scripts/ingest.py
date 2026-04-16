from src.gatemate_bot.config import load_settings
from src.gatemate_bot.rag import KnowledgeBase


def main() -> None:
    settings = load_settings()
    kb = KnowledgeBase(settings=settings)
    result = kb.build_index()
    print(f"Indexed {result['documents']} documents and {result['chunks']} chunks at {result['index_path']}")


if __name__ == "__main__":
    main()
