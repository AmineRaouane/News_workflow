# MediaNews – AI News-to-Content Pipeline

Turn fresh news into ready-to-post content for X, LinkedIn, and YouTube using a multi-agent CrewAI Flow. The app fetches topical news, ranks and filters it with AI, asks you (via Telegram) to pick the most relevant story, analyzes creator trends across platforms, and generates platform-specific posts with links and context.

## What it does

- Fetches recent news from GNews by topic and time window.
- Uses a News crew to filter and re-rank articles with an LLM and a Cohere reranker.
- Sends a list of candidate articles to Telegram; you reply with a number to select one.
- Runs a Creator crew to analyze high-performing content patterns on X, LinkedIn, and YouTube for the chosen topic.
- Runs a Media crew to research and draft posts tailored to X, LinkedIn, and YouTube.
- Saves outputs to the `output/` folder and renders a flow diagram (`crewai_flow.html`).

## Key outputs

- `output/media_post.json` – Generated posts
	- `X_post`, `Linkedin_post`, `Youtube_post`
- `output/report.txt` – Cross-platform content analysis notes
- `crewai_flow.html` – Flow visualization (after one run)

## Project structure

- `src/main.py` – CrewAI Flow orchestration (fetch → filter → choose → analyze → create)
- `src/util.py` – GNews fetch, Telegram interaction, Pydantic schemas
- `src/crews/` – Three specialized crews
	- `news_crew/` – Filters and re-ranks articles
	- `creator_crew/` – Analyzes creator trends on X/LinkedIn/YouTube
	- `media_crew/` – Research + content writing for platform-specific posts
- `src/tools/` – Custom tools (X, LinkedIn, reranker)

## Requirements

- Python 3.10–3.13 (project tested with 3.11)
- A local OpenAI-compatible LLM endpoint at `http://127.0.0.1:1234/v1`
	- Model name used in config: `openai/gpt-oss-20b`
- Accounts/API keys for external services listed below

## Environment variables

Place these in `src/.env` (already loaded by the app):

- `GNEWS_API_KEY` – GNews API key
- `LANGTRACE_API_KEY` – Langtrace (optional tracing)
- `COHERE_API_KEY` – For embeddings and reranking
- `X_TOKEN` – X (Twitter) API bearer token for tweet fetching
- `SCRAPFLY_API_KEY` – For scraping LinkedIn search results
- `TELEGRAM_BOT_TOKEN` – Telegram bot token to send/receive messages
- `CHAT_ID` – Your Telegram chat ID to interact with the bot

Notes:
- The LLM is configured in `src/crews/__init__.py` to use `http://127.0.0.1:1234/v1` with API key `local`. Run any OpenAI-compatible server there (e.g., LM Studio/Ollama + OpenAI shim) that serves a model named `openai/gpt-oss-20b` or adjust the settings.
- `YoutubeChannelSearchTool` and `WebsiteSearchTool` use the provided Cohere embedder config.

## Setup

```bash
# From the repo root
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Ensure your local LLM endpoint is running at `http://127.0.0.1:1234/v1` before starting.

## Run

```bash
# Execute the flow
python src/main.py
```

During the run, you’ll receive a Telegram message listing candidate articles. Reply with the number of the article you want. The app will then analyze creators and produce platform-specific posts in `output/media_post.json`.

## Troubleshooting

- No Telegram message: verify `TELEGRAM_BOT_TOKEN` and `CHAT_ID`.
- Empty or poor results: check `GNEWS_API_KEY` and internet access.
- LLM errors: ensure a server is listening on `http://127.0.0.1:1234/v1` or adjust `src/crews/__init__.py`.
- Cohere errors: verify `COHERE_API_KEY`.

## License

Proprietary or personal project. Add a license if you plan to distribute.
