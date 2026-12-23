<div align="center">

# 🌾 Agri Friend

### Practical AI-powered post-harvest support for Karnataka farmers

An agentic agriculture assistant for crop care, produce quality, market decisions, and storage planning — in English and Kannada.

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Languages](https://img.shields.io/badge/Languages-English%20%7C%20Kannada-2E7D32)

</div>

---

## 🌱 About

Agri Friend (also known in the project as **YieldGuard**) brings agricultural guidance and decision-support tools together in one web app. A Streamlit interface connects to a FastAPI backend, which routes requests to specialized agents for spoilage, market, cost, and image-grading workflows.

> **Please note:** Market prices and weather are currently generated as deterministic demo data, not fetched from live feeds. AI responses are estimates and are not a substitute for professional agricultural, financial, or market advice.

## ✨ What you can do

| Module | What it helps with |
| --- | --- |
| 💬 **Farm Assistant** | Ask questions and route them to a specialized agricultural agent. |
| 🍂 **Spoilage Predictor** | Explore shelf-life and storage guidance using crop and harvest details. |
| 📷 **Produce Grading** | Submit a crop image for AI-assisted visual quality analysis. |
| 📈 **Market Advisor** | Review demo mandi context and get a `STORE` or `SELL` recommendation. |
| 🧮 **Storage Calculator** | Estimate storage costs and share a custom rate across pages in your session. |
| 🤖 **Consensus Validator** | Compare model responses and request a consolidated verdict. |

## 🧰 Built with

- **Frontend:** Streamlit
- **Backend:** FastAPI and Uvicorn
- **Persistence:** SQLite and SQLAlchemy
- **AI integrations:** Google Gemini and optional OpenAI-compatible provider fallbacks
- **Interface languages:** English and Kannada

## 🚀 Get started

### Requirements

- Python 3.10 or later
- API credentials for the AI features you want to use

### 1. Set up your environment

From the project root, run these commands in **Windows PowerShell**:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### 2. Add provider credentials

Open `.env` and add your own API keys. Never commit `.env` or paste credentials into source code.

| Variable | Provider | Used for |
| --- | --- | --- |
| `GOOGLE_API_KEY` | Google Gemini | Image grading and first text-model fallback |
| `GITHUB_MODEL_TOKEN` | GitHub Models | Optional text fallback and consensus validation |
| `GROQ_API_KEY` | Groq | Optional text fallback |
| `MISTRAL_API_KEY` | Mistral | Optional text fallback |
| `OPENROUTER_API_KEY` | OpenRouter | Optional text fallback |
| `NVIDIA_API_KEY` | NVIDIA | Optional text fallback and consensus validation |
| `ZEN_API_KEY` | ZEN / DeepSeek-compatible endpoint | Optional text fallback |

Only configure the providers you intend to use. The consensus-validation page makes requests to Google, GitHub Models, and NVIDIA.

### 3. Run the backend

In a PowerShell window at the project root:

```powershell
uvicorn app.main:app --reload --port 8000 --app-dir backend
```

The API starts at [http://localhost:8000](http://localhost:8000). Interactive endpoint documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 4. Run the frontend

In a second PowerShell window, from the project root:

```powershell
streamlit run frontend/app.py
```

The frontend is configured to connect to the backend at `http://localhost:8000`.

## 🔌 API overview

| Method | Endpoint | Purpose |
| :---: | --- | --- |
| `GET` | `/` | API welcome response |
| `POST` | `/chat` | Route a question to an assistant agent |
| `POST` | `/vision` | Upload an image for grading |
| `POST` | `/market` | Run the market and logistics agent |
| `POST` | `/cost` | Run the cost-benefit agent |
| `GET` | `/api/market-data` | Read deterministic demo market context |
| `POST` | `/api/spoilage` | Get a spoilage assessment |
| `POST` | `/api/market` | Get a market assessment |
| `POST` | `/api/vision-grade` | Grade produce from image data |
| `POST` | `/api/validate-consensus` | Compare and consolidate model responses |

## 🗂️ Project structure

```text
.
├── backend/
│   ├── app/
│   │   ├── agents/       # Specialized agricultural agents
│   │   ├── models/       # SQLAlchemy models
│   │   ├── services/     # Market context and supporting services
│   │   └── main.py       # FastAPI application and endpoints
│   └── tests/            # Manual diagnostic scripts
├── frontend/
│   ├── pages/            # Streamlit feature pages
│   └── app.py            # Streamlit application entry point
├── .env.example          # Safe template for local credentials
├── requirements.txt      # Python dependencies
└── README.md
```

## 🧪 Diagnostics

`backend/tests/test_api_keys.py` and `test_or.py` are **manual live-service checks**, not offline unit tests. Running them sends requests to model providers and may consume API quota or incur charges. Run them only when you intend to contact those services.

## 🔒 Privacy and safe use

- Prompts and uploaded images may be sent to the configured AI provider. Review that provider's data-handling terms before submitting sensitive information.
- Keep API keys in your local `.env`; `.gitignore` excludes it from Git.
- The local SQLite database, virtual environments, generated files, and `JUNK/` presentation materials are also excluded from the repository.
- Treat AI-generated recommendations and demo market information as decision-support estimates, not verified live data.

---

<div align="center">

**Built to help make post-harvest decisions clearer. 🌾**

</div>
