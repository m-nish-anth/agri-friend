import os
import json
import re
from typing import Any, Dict
from datetime import datetime
from openai import OpenAI
from app.core.base_agent import BaseAgent

class SpoilageRiskAgent(BaseAgent):
    """
    Agent responsible for calculating crop spoilage risk and predicting shelf life.
    Uses a 6-tier waterfall router: Google -> GitHub -> Groq -> OpenRouter -> NVIDIA -> ZEN.
    """
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        crop = task.get("crop", "Paddy")
        district = task.get("district", "Mandya")
        harvest_date_str = task.get("harvest_date", "Unknown")
        current_date_str = task.get("current_date", "Unknown")
        custom_storage_cost = task.get("custom_storage_cost")
        lang = task.get("lang", "English")

        # 1. Compute Biologically Grounded Baseline Shelf Life
        max_durations = {
            "Tomato": 7,
            "Mango": 10,
            "Onion": 45,
            "Paddy": 180,
            "Ragi": 210,
            "Coffee": 240,
            "Sugarcane": 6,
            "Maize": 150,
            "Arecanut": 365,
            "Cotton": 180,
            "Turmeric": 300,
            "Banana": 8,
            "Chilli": 120
        }
        max_duration = max_durations.get(crop, 10)
        
        elapsed_days = 0
        try:
            hd = datetime.strptime(harvest_date_str, "%Y-%m-%d")
            cd = datetime.strptime(current_date_str, "%Y-%m-%d")
            elapsed_days = (cd - hd).days
            if elapsed_days < 0: elapsed_days = 0
        except Exception:
            pass
            
        computed_baseline = max_duration - elapsed_days
        if computed_baseline < 0: computed_baseline = 0

        system_prompt = (
            "You are a Karnataka post-harvest expert. If the input language parameter is 'English', "
            "you MUST write your entire text and response strings exclusively in English. "
            "Do NOT mix or bleed Kannada characters into the output unless the language parameter is exactly 'ಕನ್ನಡ'. "
            f"(Current language parameter: {lang}).\n"
            "Analyze the crop spoilage conditions and output exactly a JSON object with the following keys:\n"
            "- 'estimated_shelf_life_days': integer (remaining days it can survive based on local weather and days already passed since harvest).\n"
            "- 'recommended_storage_type': string (e.g., 'Cold Storage at 4°C', 'Dry Silo').\n"
            "- 'spoilage_avoidance_tips': string (bulleted tips tailored to the specific crop and local weather).\n"
            "- 'condition_analysis': string (explanation of how the local district weather and days since harvest impact the crop).\n"
            "You must return ONLY valid, raw JSON. Do NOT wrap the output in markdown backticks. Do NOT include the word 'json'."
        )
        
        user_prompt = (
            f"Crop: {crop}\n"
            f"District: {district}\n"
            f"Harvest Date: {harvest_date_str}\n"
            f"Current Date: {current_date_str}\n"
            f"Elapsed Days Since Harvest: {elapsed_days}\n"
            f"Biologically Grounded Baseline Remaining Shelf Life: {computed_baseline} days\n"
            f"Custom Storage Rate context: {custom_storage_cost if custom_storage_cost else 'None provided'}\n"
            "Calculate the exact estimated remaining shelf life and provide the required analysis. "
            "Strictly ensure that your 'estimated_shelf_life_days' respects the computed baseline boundaries."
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
                # Only pass response_format if not openrouter (some OR models reject it) or if natively supported, but we'll try json_object.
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
                
                # Check for required keys to confirm strict schema compliance
                required_keys = ["estimated_shelf_life_days", "recommended_storage_type", "spoilage_avoidance_tips", "condition_analysis"]
                if all(k in res_dict for k in required_keys):
                    payload = res_dict
                    break
                else:
                    raise Exception(f"Missing required keys in response from {config['name']}")
                    
            except Exception as e:
                print(f"[{config['name']}] Pipeline Failed: {e}")
                last_exception = e

        if not payload:
            print(f"Fallback to rule-based estimation. Last Exception: {last_exception}")
            payload = {
                "estimated_shelf_life_days": computed_baseline,
                "recommended_storage_type": "Cold Storage (4°C - 8°C)" if crop in ["Tomato", "Mango", "Sugarcane", "Banana"] else "Dry Ventilated Silo / Godown",
                "spoilage_avoidance_tips": f"Maintain proper ventilation and temperature control for {crop}. Avoid direct sunlight and excess moisture.",
                "condition_analysis": f"Based on {district} environmental conditions and {elapsed_days} days elapsed since harvest, estimated remaining shelf life is {computed_baseline} days."
            }

        return {
            "agent": "SpoilageRiskAgent",
            "status": "success",
            "data": payload
        }
