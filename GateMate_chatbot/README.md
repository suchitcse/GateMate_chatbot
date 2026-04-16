# GateMate Chatbot

GateMate ke liye ek simple LLM + RAG chatbot starter project.

## Features

- GateMate documents ko ingest karke local JSON knowledge index banata hai
- OpenAI-compatible LLM ke saath grounded answers deta hai
- Source snippets ke saath response show karta hai
- Streamlit based simple chat UI

## Project Structure

- `app.py` - Streamlit chat interface
- `src/gatemate_bot/` - chatbot logic
- `scripts/ingest.py` - documents se RAG index banane ka script
- `data/knowledge/` - GateMate ki files yahan rakho
- `data/index/` - generated retrieval index

## Setup

1. Virtual environment banao:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Dependencies install karo:

```powershell
pip install -r requirements.txt
```

3. `.env.example` ko copy karke `.env` banao:

```powershell
Copy-Item .env.example .env
```

4. `.env` me apni OpenAI ya OpenAI-compatible settings dalo.

## Knowledge Base Banana

GateMate ke documents `data/knowledge/` me rakho:

- `.txt`
- `.md`
- `.pdf`

Phir ingest script chalao:

```powershell
python scripts/ingest.py
```

## App Run Karna

```powershell
streamlit run app.py
```

## Recommended Documents

Best results ke liye yeh content add karo:

- company overview
- product details
- pricing FAQs
- customer support SOPs
- policies
- onboarding steps
- sales pitch and differentiators

## Notes

- Agar `OPENAI_API_KEY` missing hoga to app answer generate nahi karega.
- RAG retrieval index local file me save hota hai, isliye har run par dobara ingest karna zaroori nahi.
