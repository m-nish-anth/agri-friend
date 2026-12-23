import os
from fastapi import FastAPI
from sqlalchemy import create_engine
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Define directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)

# Load environment variables from the root .env file
load_dotenv(dotenv_path=os.path.join(ROOT_DIR, ".env"))

from app.models.db_models import Base

DATA_DIR = os.path.join(BASE_DIR, "data")



# Create backend/data directory if it does not exist
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "phl.db")

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# Create the engine. SQLite needs check_same_thread=False in FastAPI/SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create all tables
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown logic could go here

# Initialize FastAPI app with lifespan event
app = FastAPI(title="Mini Project API", lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Mini Project API"}

from pydantic import BaseModel
from typing import Dict, Any
from app.agents.agent_manager import AgentManager

# Initialize the global agent manager
agent_manager = AgentManager()

class ChatRequest(BaseModel):
    query: str
    task_data: Dict[str, Any] = None
    lang: str = "English"

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    data = request.task_data or {}
    data["lang"] = request.lang
    return agent_manager.route_query(request.query, task_data=data)

from fastapi import UploadFile, File
from app.agents.vision_grading_agent import grade_produce_image

@app.post("/vision")
def vision_endpoint(file: UploadFile = File(...)):
    try:
        import base64
        contents = file.file.read()
        b64_str = base64.b64encode(contents).decode('utf-8')
        return grade_produce_image(b64_str, "Unknown", "Unknown", "English")
    except Exception as e:
        import traceback
        traceback.print_exc()
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=str(e))

from app.agents.market_and_logistics_agent import MarketAndLogisticsAgent
from app.agents.cost_benefit_agent import CostBenefitAgent

@app.post("/market")
def market_endpoint(request: ChatRequest):
    agent = MarketAndLogisticsAgent()
    return agent.execute(request.task_data or {})

@app.post("/cost")
def cost_endpoint(request: ChatRequest):
    agent = CostBenefitAgent()
    data = request.task_data or {}
    data["lang"] = request.lang
    return agent.execute(data)

from fastapi import Query
from app.services.market_data_service import get_market_context
from app.agents.spoilage_risk_agent import SpoilageRiskAgent

@app.get("/api/market-data")
def api_market_data(crop: str = Query(None), district: str = Query(None), lang: str = Query("English")):
    return get_market_context(crop, district, lang=lang)

from typing import Optional, Any

class SpoilageRequest(BaseModel):
    crop: str
    district: str
    harvest_date: str
    current_date: str
    custom_storage_cost: Any = None
    lang: str = "English"

@app.post("/api/spoilage")
def predict_spoilage(req: SpoilageRequest):
    req_dict = req.dict()
    # Safely cast custom_storage_cost to float if present
    if req_dict.get("custom_storage_cost") is not None:
        try:
            req_dict["custom_storage_cost"] = float(req_dict["custom_storage_cost"])
        except ValueError:
            req_dict["custom_storage_cost"] = None
            
    agent = SpoilageRiskAgent()
    return agent.execute(req_dict)

from app.agents.market_logistics_agent import MarketLogisticsAgent

class MarketRequest(BaseModel):
    crop: str
    district: str
    quantity_kg: float = 100.0
    days: int = 30
    custom_storage_cost: Any = None
    lang: str = "English"

@app.post("/api/market")
def market_predict(req: MarketRequest):
    req_dict = req.dict()
    if req_dict.get("custom_storage_cost") is not None:
        try:
            req_dict["custom_storage_cost"] = float(req_dict["custom_storage_cost"])
        except ValueError:
            req_dict["custom_storage_cost"] = None
            
    agent = MarketLogisticsAgent()
    return agent.execute(req_dict)

from app.agents.vision_grading_agent import grade_produce_image
from fastapi import HTTPException

class VisionRequest(BaseModel):
    crop: str = None
    district: str = None
    image_bytes: str = None

@app.post("/api/vision-grade")
def api_vision_grade(req: VisionRequest):
    try:
        result = grade_produce_image(req.image_bytes, req.crop, req.district, "English")
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Backend Error: {str(e)}\n{traceback.format_exc()}")

class ConsensusRequest(BaseModel):
    intent: str
    query: str
    crop: str = None
    district: str = None
    lang: str = "English"

@app.post("/api/validate-consensus")
def validate_consensus(req: ConsensusRequest):
    import requests
    import traceback
    try:
        gemini_key = os.environ.get('GOOGLE_API_KEY')
        github_key = os.environ.get('GITHUB_MODEL_TOKEN')
        groq_key = os.environ.get('GROQ_API_KEY')
        
        system_prompt = f"Analyze the following query regarding {req.intent} for crop {req.crop} in {req.district}. Respond in {req.lang}."
        user_prompt = req.query

        # Request 1: Gemini
        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        gemini_headers = {
            "Authorization": f"Bearer {gemini_key}",
            "Content-Type": "application/json"
        }
        gemini_payload = {
            "model": "gemini-3.5-flash",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        }
        try:
            gemini_resp = requests.post(gemini_url, headers=gemini_headers, json=gemini_payload, timeout=90)
            if gemini_resp.status_code == 200:
                gemini_raw = gemini_resp.json()['choices'][0]['message']['content']
            else:
                gemini_raw = f"Error: Gemini returned {gemini_resp.status_code} - {gemini_resp.text}"
        except Exception as e:
            gemini_raw = f"Error: Gemini failed to respond - {str(e)}"

        # Request 2: GitHub
        github_url = "https://models.inference.ai.azure.com/chat/completions"
        github_headers = {
            "Authorization": f"Bearer {github_key}",
            "Content-Type": "application/json"
        }
        github_payload = {
            "model": "gpt-4o",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        }
        try:
            github_resp = requests.post(github_url, headers=github_headers, json=github_payload, timeout=90)
            if github_resp.status_code == 200:
                github_raw = github_resp.json()['choices'][0]['message']['content']
            else:
                github_raw = f"Error: GitHub returned {github_resp.status_code} - {github_resp.text}"
        except Exception as e:
            github_raw = f"Error: GitHub failed to respond - {str(e)}"

        # Request 3: NVIDIA (Arbiter)
        nvidia_key = os.environ.get('NVIDIA_API_KEY')
        nvidia_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        nvidia_headers = {
            "Authorization": f"Bearer {nvidia_key}",
            "Content-Type": "application/json"
        }
        arbiter_system = (
            "You are the Master Arbiter. Your task is to analyze the discrepancies between two baseline models, "
            "resolve any variations (especially numerical values like prices or remaining days), "
            "and output a single, optimized, clean JSON block matching the application's domain context. "
            "Return ONLY valid JSON. Do not include markdown backticks."
        )
        arbiter_user = (
            f"Intent: {req.intent}\nCrop: {req.crop}\nDistrict: {req.district}\n\n"
            f"=== GEMINI BASELINE ===\n{gemini_raw}\n\n"
            f"=== GITHUB BASELINE ===\n{github_raw}\n\n"
            "Consolidate and output the validated JSON."
        )
        nvidia_models = ["moonshotai/kimi-k2.6", "meta/llama-3.1-70b-instruct"]
        arbiter_json = None

        for model in nvidia_models:
            nvidia_payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": arbiter_system},
                    {"role": "user", "content": arbiter_user}
                ]
            }
            try:
                nvidia_resp = requests.post(nvidia_url, headers=nvidia_headers, json=nvidia_payload, timeout=90)
                if nvidia_resp.status_code == 200:
                    arbiter_json = nvidia_resp.json()['choices'][0]['message']['content']
                    break  # Success, exit the fallback loop
                else:
                    arbiter_json = f'{{"status": "Error", "message": "NVIDIA Error {nvidia_resp.status_code}: {nvidia_resp.text}"}}'
            except Exception as e:
                arbiter_json = f'{{"status": "Error", "message": "NVIDIA failed to respond - {str(e)}"}}'
        
        return {
            "gemini_raw": gemini_raw,
            "github_raw": github_raw,
            "arbiter_json": arbiter_json
        }
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        raise HTTPException(status_code=500, detail=error_trace)
