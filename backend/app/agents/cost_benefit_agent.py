import os
import json
import re
from openai import OpenAI
from typing import Any, Dict
from app.core.base_agent import BaseAgent
from app.services.market_data_service import get_market_context

class CostBenefitAgent(BaseAgent):
    """
    Agent responsible for calculating ruin vs. storage cost to make market recommendations.
    Uses a 6-tier waterfall router with Groq/OpenRouter fallback to generate JSON structures.
    """
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        crop = task.get("crop", "Paddy").lower()
        district = task.get("district", "Mandya").lower()
        quantity_kg = task.get("quantity_kg", 100.0)
        days = task.get("days", 30)
        lang = task.get("lang", "English")
        
        # 1. Fetch full context directly from the dynamic data compiler
        context = get_market_context(crop, district, lang=lang)
        
        # Override storage rate if user provided a custom one from the calculator session
        custom_storage_cost = task.get("custom_storage_cost")
        if custom_storage_cost is not None:
            context["base_storage_cost_per_kg_month"] = float(custom_storage_cost)
        
        # 2. Hand the raw context off to the LLM to make the final reasoning decision
        system_prompt = (
            "You are a Karnataka agricultural expert. You MUST use the Indian Rupee symbol (₹) for all currency, NEVER $. "
            f"If the user language is 'ಕನ್ನಡ', you MUST write all string values (analysis, prognosis, forecast, route justification) entirely in Kannada script. (Current lang: {lang}).\n"
            "Analyze the provided market context and output exactly a JSON object with the following keys:\n"
            "- 'current_b2b_price': float\n"
            "- 'current_b2c_price': float\n"
            "- 'estimated_future_price': float\n"
            "- 'future_price_month': string (e.g., 'August 2026')\n"
            "- 'max_shelf_life_days': integer (How long the crop lasts post-harvest under local weather)\n"
            "- 'storage_analysis': string\n"
            "- 'spoilage_prognosis': string\n"
            "- 'price_forecast': string\n"
            "- 'final_verdict': Strictly 'STORE' or 'SELL'.\n"
            "- 'market_route': If SELL, analyze the B2B vs B2C gap and strictly return "
            "'B2B (Mandi/Distributor)' or 'B2C (Direct Retail)', with a 1-sentence justification. If STORE, return 'N/A'."
        )
        
        user_prompt = (
            f"Market Context: {json.dumps(context)}\n"
            f"Holding Intent: {quantity_kg}kg for {days} days."
        )
        
        payload = {
            "current_b2b_price": context.get("current_b2b_price", 0.0),
            "current_b2c_price": context.get("current_b2c_price", 0.0),
            "estimated_future_price": 0.0,
            "future_price_month": "Unknown",
            "max_shelf_life_days": 0,
            "storage_analysis": "Unable to calculate storage analysis.",
            "spoilage_prognosis": "Unable to determine spoilage prognosis.",
            "price_forecast": "Unable to forecast price.",
            "final_verdict": "SELL",
            "market_route": "B2B (Mandi/Distributor) - Default fallback."
        }
        
        models_config = [
            {
                "name": "Google",
                "key": os.environ.get("GOOGLE_API_KEY"),
                "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
                "model": "gemini-3.5-flash"
            },
            {
                "name": "GitHub",
                "key": os.environ.get("GITHUB_MODEL_TOKEN"),
                "base_url": "https://models.inference.ai.azure.com",
                "model": "gpt-4o"
            },
            {
                "name": "Groq",
                "key": os.environ.get("GROQ_API_KEY"),
                "base_url": "https://api.groq.com/openai/v1",
                "model": "allam-2-7b"
            },
            {
                "name": "Mistral",
                "key": os.environ.get("MISTRAL_API_KEY"),
                "base_url": "https://api.mistral.ai/v1",
                "model": "mistral-large-latest"
            },
            {
                "name": "OpenRouter",
                "key": os.environ.get("OPENROUTER_API_KEY"),
                "base_url": "https://openrouter.ai/api/v1",
                "model": "meta-llama/llama-3.3-70b-instruct:free"
            },
            {
                "name": "NVIDIA",
                "key": os.environ.get("NVIDIA_API_KEY"),
                "base_url": "https://integrate.api.nvidia.com/v1",
                "model": "moonshotai/kimi-k2.6"
            },
            {
                "name": "ZEN",
                "key": os.environ.get("ZEN_API_KEY"),
                "base_url": "https://api.deepseek.com/v1",
                "model": "deepseek-v4-flash-free"
            }
        ]

        last_exception = None

        for config in models_config:
            if not config["key"] or config["key"].startswith("dummy"):
                continue
                
            try:
                client = OpenAI(
                    api_key=config["key"],
                    base_url=config["base_url"],
                    timeout=25.0
                )
                
                response_format_arg = {}
                if config["name"] not in ["OpenRouter", "NVIDIA", "ZEN", "Mistral"]:
                    response_format_arg = {"response_format": {"type": "json_object"}}
                elif config["name"] == "OpenRouter":
                    response_format_arg = {"response_format": {"type": "json_object"}}
                
                response = client.chat.completions.create(
                    model=config["model"],
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_tokens=1500,
                    **response_format_arg
                )
                
                llm_response = response.choices[0].message.content.strip()
                match = re.search(r'\{.*\}', llm_response, re.DOTALL)
                if match:
                    cleaned_response = match.group(0)
                else:
                    cleaned_response = llm_response
                    
                res_dict = json.loads(cleaned_response)
                
                required_keys = ["current_b2b_price", "estimated_future_price", "final_verdict"]
                if all(k in res_dict for k in required_keys):
                    for key in payload.keys():
                        if key in res_dict:
                            payload[key] = res_dict[key]
                    success = True
                    break
            except Exception as e:
                print(f"[{config['name']}] Pipeline Failed in CostBenefitAgent: {e}")
                last_exception = e

        return {
            "agent": "CostBenefitAgent",
            "status": "success",
            "data": payload
        }
