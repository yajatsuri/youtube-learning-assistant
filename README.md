# YouTube Learning Assistant

Turn a YouTube video into study notes, then ask questions about it and get answers with timestamps.

**Live demo:** https://youtube-learning-assistant-frontend-c92b.onrender.com (free hosting, so the first load may be slow)

## Features
- Executive summary, detailed notes and key takeaways, with PDF export
- Multi-question sessions with timestamp citations
- MCP server that lets clients such as Claude Desktop search a video's transcript

## How question answering works
1. Supadata returns the timestamped transcript.
2. It is split into chunks of about 900 characters.
3. A local embedding model (BAAI/bge-small-en-v1.5, via FastEmbed) picks the 5 closest chunks.
4. An LLM on OpenRouter answers from those chunks, or says it could not find the answer.

## Evaluation
On a small set of 16 answerable questions across two videos (AI-drafted), all 16 had a relevant chunk in the top 3 (MRR about 0.86). This measures retrieval only, not answer accuracy.

## Stack
FastAPI, Python 3.13, LangChain, FastEmbed, MCP, Next.js, Docker, Render

## Run locally
Backend (`backend/.env` needs `SUPADATA_API_KEY` and `OPENROUTER_API_KEY`):

    cd backend
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python3 -m uvicorn app.main:app --reload

Frontend (`frontend/.env.local` needs `NEXT_PUBLIC_API_URL=http://127.0.0.1:8000`):

    cd frontend
    npm install
    npm run dev

## Limitations
- English only
- Generated notes can contain errors, especially numbers from auto-captions
- Questions about the whole video work poorly because only 5 chunks are retrieved
