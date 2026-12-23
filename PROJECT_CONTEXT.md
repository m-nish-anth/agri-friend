# AI-Powered Post-Harvest Loss (PHL) Assistant

This document provides a comprehensive, pin-to-pin architectural context for the **Karnataka Agricultural Market and Logistics Assistant** (Mini Project). It serves as the definitive reference guide for any LLM or developer interacting with this codebase.

## 1. System Overview
The application is a full-stack AI platform designed to help farmers in Karnataka reduce post-harvest losses and maximize profits. Operating under the central identity of **Agri AI 🧑‍🌾**, it provides crop spoilage predictions, image-based produce quality grading, dynamic market (mandi) pricing advice, and local logistics/storage cost calculators. It natively supports bilingual interfaces (English and Kannada).

## 2. Tech Stack
- **Frontend**: Streamlit (Python).
- **Backend**: FastAPI (Python), Uvicorn server.
- **AI/LLM Architecture**: Multi-Agent system powered by a custom **Waterfall Routing System** relying heavily on direct REST API calls rather than bulky SDKs to prevent thread-locking.
- **Key LLM Providers Configured**: Google (Gemini), GitHub Models, Grok, OpenRouter, NVIDIA, ZEN.

## 3. Codebase Structure

### 3.1 Environment & Config (`/.env`)
The `.env` file at the root holds crucial API keys. 
- `GOOGLE_API_KEY`: Used strictly for native Gemini requests (Vision & text waterfall).
- `GITHUB_MODEL_TOKEN`, `GROK_API_KEY`, `OPENROUTER_API_KEY`, `NVIDIA_API_KEY`, `ZEN_API_KEY`: Fallback text-inference endpoints used in the multi-agent orchestration.

### 3.2 Frontend (`/frontend`)
Entry point: `frontend/app.py`. Uses `st.session_state` extensively to manage cross-page data sharing (e.g., global language state (`lang`), synced custom storage costs).
- **`1_Spoilage_Predictor.py`**: Interacts with the backend `/chat` endpoint using the `SPOILAGE` intent to forecast shelf life and rotting probabilities based on environmental factors.
- **`2_Market_Advisor.py`**: Interacts with the backend `/market` endpoint. It parses B2B (Mandi) and B2C (Retail) margins, calculates if the farmer should `STORE` or `SELL` the crop, and computes net profits utilizing the globally synced storage rate.
- **`2_Vision_Grading.py`**: Interacts with `/api/vision-grade`. Users upload an image of their crop. The frontend converts it into pure base64 (stripping binary markers) and sends it. It includes a built-in testing bypass where hitting "Analyze" without a file sends `"test"` to force a connectivity ping.
- **`4_Storage_Calculator.py`**: UI for farmers to input custom godown/cold-storage prices, which syncs to `st.session_state` to be grabbed dynamically by the Market Advisor.

### 3.3 Backend Orchestration (`/backend/app`)
Entry point: `backend/app/main.py`. Runs on `localhost:8000`.

#### **API Endpoints (`main.py`)**:
1. `@app.post("/chat")`: The primary conversational router. Accepts `ChatRequest(query, task_data, lang)`. Forwards everything to `AgentManager`.
2. `@app.post("/api/vision-grade")`: Dedicated synchronous route (`def` instead of `async def`) for the Vision Agent. Accepts `VisionRequest(crop, district, image_bytes)`.
3. `@app.post("/api/validate-consensus")`: Standalone validation pipeline. Fires synchronous requests to Gemini (`gemini-3.5-flash`) and GitHub Models (`gpt-4o`), then passes their raw outputs to an NVIDIA arbiter (`moonshotai/kimi-k2.6` or `meta/llama-3.1-70b-instruct`) to consolidate the final JSON verdict. Built with explicit `try/except` safety nets to gracefully return rate limits or timeouts as inline JSON instead of crashing.
4. `@app.post("/market")`: Directly triggers the `MarketAndLogisticsAgent` for localized Mandi B2B/B2C calculations.
5. `@app.post("/cost")`: Directly triggers the `CostBenefitAgent`.
6. `@app.get("/api/market-data")`: Fetch hardcoded baseline market context (via `market_data_service.py`).

### 3.4 Multi-Agent Architecture (`/backend/app/agents`)
The brain of the backend is the `AgentManager` (`agent_manager.py`), which inspects a user's prompt, classifies its intent (`SPOILAGE`, `VISION`, `COST`, `MARKET`), and dynamically routes the execution to one of the localized agents.

#### **Core Agents**:
1. **`spoilage_risk_agent.py` (SpoilageRiskAgent)**: Evaluates temperature, humidity, and harvest dates to determine the risk of rot.
2. **`cost_benefit_agent.py` (CostBenefitAgent)**: Handles financial storage matrices.
3. **`market_logistics_agent.py` / `market_and_logistics_agent.py` (MarketLogisticsAgent)**: Generates localized pricing matrices (e.g., Tomato: ₹35). Generates explicit `STORE` vs `SELL` JSON verdicts and calculates cold-chain/transportation margins. 
4. **`vision_grading_agent.py` (`grade_produce_image` function)**: Evaluates crop images.
   - **Crucial Architecture**: To prevent Event-Loop deadlock, this agent strictly relies on synchronous Python `requests.post()` calls.
   - **Endpoint**: Directly routes to `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent`.
   - **Fallback/Safety Net**: The agent natively catches empty images, short strings, or the string `"test"`, immediately substituting a 1x1 black pixel base64 string to prevent the API from throwing a 400 Bad Request error. It utilizes Gemini's native `generationConfig: {"responseMimeType": "application/json"}` to enforce valid JSON structures (`status`, `confidence_score`, `disease_notes`).

### 3.5 The Waterfall Router
In text-based agents (like Market and Spoilage), the system uses a custom `call_llm_with_fallback()` function (defined in `agent_manager.py` and replicated in specific agents).
This function loops through a list of LLM provider configurations:
1. Google (`gemini-3.5-flash`)
2. GitHub Models (`gpt-4o`)
3. Groq (`allam-2-7b`)
4. Mistral (`mistral-large-latest`)
5. OpenRouter (`meta-llama/llama-3.3-70b-instruct:free`)
6. NVIDIA (`moonshotai/kimi-k2.6`)
7. ZEN (`deepseek-v4-flash-free`)

If the primary API key is missing, throws a 429 Too Many Requests, or fails structurally, the `try-except` block suppresses the crash and immediately queries the next LLM in the chain until a valid JSON response is generated.

## 4. Operational Guardrails (For Future LLM Edits)
- **Timeouts**: Never remove the explicit `timeout=...` flags (e.g., `timeout=90`) from `requests.post()` calls in the backend. These are mandatory to prevent indefinite server deadlocks. Timeouts were recently increased to 90s to handle slow models.
- **Robust Error Handling**: External API calls must be wrapped in `try/except` blocks to trap HTTP errors (like 429 Rate Limits or 404s) and return them natively as JSON fields (e.g., `{"status": "Error", "message": "..."}`) rather than letting exceptions trigger a 500 Internal Server Error.
- **Async vs Sync**: CPU-bound or blocking I/O calls (like `requests.post()`) must sit inside standard synchronous `def` endpoints in FastAPI. Do NOT wrap them in `async def` or the Uvicorn event loop will freeze.
- **Tracebacks**: FastApi exception handlers (`except Exception as e:`) are hardcoded to import `traceback` and return the literal stack trace directly to the frontend. The frontend dynamically renders this via `st.code()` if a 500 status code is received. Do not mask backend errors with generic UI text.
- **Language**: Text agents MUST output pure English unless `lang="ಕನ್ನಡ"`.
- **Base64 Cleanliness**: Always ensure `image_base64.split(",", 1)[1]` is applied to strip UI formatting before sending blobs to Google Gemini.
## 5. Running the Application (From Root Directory)

Start the Backend Server:
```powershell
uvicorn app.main:app --reload --port 8000 --app-dir backend
```
*(Or navigate to the backend directory first: `cd backend` then `uvicorn app.main:app --reload --port 8000`)*

Start the Frontend Application:
```powershell
streamlit run frontend/app.py
```
venv\Scripts\activate

