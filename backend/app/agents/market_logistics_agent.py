import os
import json
import re
from typing import Any, Dict
from openai import OpenAI
from app.core.base_agent import BaseAgent

class MarketLogisticsAgent(BaseAgent):
    """
    Agent responsible for calculating B2B/B2C margins, evaluating logistics, 
    and outputting final STORE vs SELL market decisions.
    Uses a 6-tier waterfall router: Google -> GitHub -> Groq -> OpenRouter -> NVIDIA -> ZEN.
    """
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        crop = task.get("crop", "Paddy")
        district = task.get("district", "Mandya")
        quantity_kg = float(task.get("quantity_kg", 100.0))
        days = int(task.get("days", 30))
        custom_storage_cost = task.get("custom_storage_cost")
        lang = task.get("lang", "English")

        # 1. Compute Internal Market Context Baseline
        base_prices = {
            "Paddy": 26.0,
            "Tomato": 35.0,
            "Onion": 28.0,
            "Ragi": 42.0,
            "Coffee": 220.0,
            "Mango": 70.0,
            "Sugarcane": 4.0,
            "Maize": 22.0,
            "Arecanut": 450.0,
            "Cotton": 65.0,
            "Turmeric": 120.0,
            "Banana": 30.0,
            "Chilli": 180.0
        }
        b2b_price = base_prices.get(crop, 20.0)
        b2c_price = round(b2b_price * 1.35, 2)
        
        # Base storage rates fallback
        if custom_storage_cost is not None:
            storage_rate = float(custom_storage_cost)
        else:
            if crop in ["Tomato", "Mango", "Banana"]: storage_rate = 2.50
            elif crop in ["Paddy", "Onion", "Turmeric", "Chilli", "Arecanut", "Cotton"]: storage_rate = 1.00
            elif crop in ["Maize"]: storage_rate = 0.80
            else: storage_rate = 0.40
            
        total_storage_cost = storage_rate * quantity_kg * (days / 30.0)

        # 2. System Prompt
        system_prompt = (
            "You are a Karnataka agricultural market and logistics expert. You MUST use the Indian Rupee symbol (₹) for all currency, NEVER $. "
            "If the input language parameter is 'English', you MUST write your entire text and response strings exclusively in English. "
            "Do NOT mix or bleed Kannada characters into the output unless the language parameter is exactly 'ಕನ್ನಡ'. "
            f"(Current language parameter: {lang}).\n"
            "Analyze the provided metrics and output exactly a JSON object with the following keys:\n"
            "- 'current_mandi_b2b': float\n"
            "- 'current_retail_b2c': float\n"
            "- 'estimated_future_price': float\n"
            "- 'target_peak_month': string (e.g., 'August 2026')\n"
            "- 'final_decision': string (strictly 'STORE' or 'SELL')\n"
            "- 'optimal_route': string (strictly 'B2B' or 'B2C')\n"
            "- 'financial_justification': string explaining the exact revenue differences minus storage costs\n"
            "- 'logistics_advice': string detailing transportation safety or cold-chain routing flags for that district\n"
            "You must return ONLY valid, raw JSON. Do NOT wrap the output in markdown backticks. Do NOT include the word 'json'."
        )
        
        user_prompt = (
            f"Crop: {crop}\n"
            f"District: {district}\n"
            f"Quantity: {quantity_kg} kg\n"
            f"Planned Storage Duration: {days} days\n"
            f"Baseline B2B Price: ₹{b2b_price}/kg\n"
            f"Baseline B2C Price: ₹{b2c_price}/kg\n"
            f"Calculated Total Storage Cost: ₹{total_storage_cost:.2f} for the duration\n"
            "Please generate the required JSON market logistics response."
        )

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

        payload = {}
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
                
                # Verify structural keys
                required_keys = ["current_mandi_b2b", "current_retail_b2c", "estimated_future_price", 
                                 "final_decision", "optimal_route", "financial_justification", "logistics_advice"]
                
                if all(k in res_dict for k in required_keys):
                    payload = res_dict
                    break
                else:
                    raise Exception(f"Missing required keys in response from {config['name']}")
                    
            except Exception as e:
                print(f"[{config['name']}] Pipeline Failed in MarketLogisticsAgent: {e}")
                last_exception = e

        if not payload:
            print(f"Fallback to rule-based market assessment. Last Exception: {last_exception}")
            payload = {
                "current_mandi_b2b": b2b_price,
                "current_retail_b2c": b2c_price,
                "estimated_future_price": round(b2b_price * 1.15, 2),
                "target_peak_month": "Next Quarter",
                "final_decision": "STORE" if crop in ["Paddy", "Ragi", "Coffee", "Onion"] else "SELL",
                "optimal_route": "B2B",
                "financial_justification": f"Storing {quantity_kg}kg incurs ₹{total_storage_cost:.2f} cost vs anticipated seasonal price increase.",
                "logistics_advice": f"Ensure moisture-free transit and standard transport protocols in {district}."
            }

        return {
            "agent": "MarketLogisticsAgent",
            "status": "success",
            "data": payload
        }
