# YieldGuard: Agricultural Post-Harvest Assistant

YieldGuard is a Streamlit and FastAPI application that provides AI-assisted post-harvest decision support for crops in Karnataka. It includes crop spoilage guidance, image-based produce grading, mandi and storage-cost advice, and a storage calculator. The interface includes English and Kannada text.

## Features

- Spoilage-risk and shelf-life guidance based on crop and harvest details.
- Produce image grading through the Google Gemini API.
- Market and storage recommendations, including `STORE` versus `SELL` guidance.
- A storage-cost calculator whose rates are shared between pages during a Streamlit session.
- Optional LLM fallback providers for text requests.
- Local SQLite database initialization by the API.

Market prices and weather in the current market-data service are deterministic demo values, not live market or weather feeds. AI outputs are estimates and should not replace professional agricultural, financial, or market advice.

## Requirements

- Python 3.10 or later.
- Provider API credentials for the AI features you plan to use.

## Setup (Windows PowerShell)

Run these commands from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your own credentials to `.env`. Never commit this file. `GOOGLE_API_KEY` is used for image grading and is the first text-model fallback. The other provider keys are optional fallbacks. Consensus validation also calls Google, GitHub Models, and NVIDIA, so configure those credentials if you use that page.

Start the backend from the project root in one PowerShell window:

```powershell
uvicorn app.main:app --reload --port 8000 --app-dir backend
```

Start the Streamlit frontend from the project root in another window:

```powershell
streamlit run frontend/app.py
```

The API is available at `http://localhost:8000`; its interactive API documentation is at `http://localhost:8000/docs`. The frontend currently sends requests to this local API address.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | API welcome response |
| `POST` | `/chat` | Intent routing to an assistant agent |
| `POST` | `/vision` | Image grading upload endpoint |
| `POST` | `/market` | Market and logistics agent |
| `POST` | `/cost` | Storage cost and benefit agent |
| `GET` | `/api/market-data` | Deterministic demo market context |
| `POST` | `/api/spoilage` | Spoilage assessment |
| `POST` | `/api/market` | Market assessment |
| `POST` | `/api/vision-grade` | Image quality grading |
| `POST` | `/api/validate-consensus` | Multi-provider response validation |

## Project layout

```text
backend/app/       FastAPI app, agents, data services, and database models
backend/tests/     Diagnostic scripts
frontend/          Streamlit app and feature pages
requirements.txt   Python dependencies
.env.example       Empty template for local provider credentials
```

## Diagnostics and data handling

The scripts `backend/tests/test_api_keys.py` and `test_or.py` make live requests to model providers. They are manual diagnostics, not offline unit tests; running them may consume provider quota or incur charges. Do not run them unless you intend to make those requests.

Prompts and uploaded images may be sent to the configured AI provider. Do not submit confidential or personal information unless you have reviewed that provider's data-handling terms. The local `.env`, SQLite database, virtual environments, generated files, and `JUNK/` team/presentation material are excluded from Git.
