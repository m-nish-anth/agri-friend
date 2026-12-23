import os
from openai import OpenAI
from typing import Any, Dict

from app.agents.spoilage_risk_agent import SpoilageRiskAgent
from app.agents.cost_benefit_agent import CostBenefitAgent
from app.agents.market_and_logistics_agent import MarketAndLogisticsAgent

def call_llm_with_fallback(system_prompt: str, user_prompt: str) -> str:
    """
    Waterfall LLM client wrapper.
    Attempts calls in the following order: Google -> GitHub -> Groq -> OpenRouter -> NVIDIA -> ZEN.
    Catches 401/500 and other execution errors to try the next client.
    """
    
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
            response = client.chat.completions.create(
                model=config["model"],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.0,
                max_tokens=1000
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            last_exception = e

    raise RuntimeError(f"All 6 LLM waterfall fallback options failed. Last Exception: {last_exception}")

class AgentManager:
    """
    Manages the multi-agent system, routing queries to the appropriate agent based on intent.
    """
    def __init__(self):
        self.spoilage_agent = SpoilageRiskAgent()
        self.cost_benefit_agent = CostBenefitAgent()
        self.market_agent = MarketAndLogisticsAgent()

    def _classify_intent(self, user_query: str) -> Dict[str, Any]:
        """
        Classifies user query intent using the LLM client wrapper with waterfall fallback.
        Returns a parsed JSON dictionary.
        """
        system_prompt = (
            "You are the central orchestrator (AgentManager) for the Karnataka Agricultural Market and Logistics Assistant. "
            "Your job is to analyze the user's input and route it to the correct specialized sub-agent by generating a structured JSON response.\n\n"
            "CRITICAL LOGIC:\n"
            "1. If the user input is a greeting, filler, or lacks agricultural/post-harvest context, set intent to \"GENERAL_CHAT\" and provide a helpful, conversational response. Do not guess parameters.\n"
            "2. If the user is asking about crop shelf life, rot, or storage conditions, set intent to \"SPOILAGE\".\n"
            "3. If the user is asking about prices, mandis, or selling vs. storing, set intent to \"MARKET\".\n"
            "4. If the user is uploading an image or asking about visual quality grading, set intent to \"VISION\".\n"
            "5. If the user is asking about storage costs, profits, or financial calculations, set intent to \"COST\".\n\n"
            "PARAMETER EXTRACTION:\n"
            "- Extract \"crop\" (e.g., Paddy, Tomato, Onion) and \"district\" (e.g., Mandya, Mysore, Kolar) ONLY if explicitly mentioned or highly implied. If missing, set them to null. Do not use test values.\n\n"
            "OUTPUT FORMAT:\n"
            "You must output a strict JSON object with NO markdown formatting, NO code blocks, and NO trailing text. Use this schema:\n"
            "{\n"
            "  \"intent\": \"GENERAL_CHAT\" | \"SPOILAGE\" | \"MARKET\" | \"VISION\" | \"COST\",\n"
            "  \"crop\": string or null,\n"
            "  \"district\": string or null,\n"
            "  \"chat_response\": string or null\n"
            "}"
        )
        
        try:
            raw_response = call_llm_with_fallback(system_prompt, user_query)
            
            # Clean possible markdown block
            import re
            import json
            match = re.search(r'\{.*\}', raw_response, re.DOTALL)
            if match:
                cleaned = match.group(0)
            else:
                cleaned = raw_response
                
            parsed = json.loads(cleaned)
            return parsed
        except Exception as e:
            # Fallback if LLM parsing fails
            query_lower = user_query.lower()
            if any(w in query_lower for w in ["temp", "humidity", "risk", "rot", "spoilage", "shelf"]):
                return {"intent": "SPOILAGE"}
            elif any(w in query_lower for w in ["photo", "image", "onion", "check", "grade", "visual"]):
                return {"intent": "VISION"}
            elif any(w in query_lower for w in ["price", "cost", "mandi", "paddy", "sell", "store", "market", "how much"]):
                return {"intent": "MARKET"}
            
            return {"intent": "GENERAL_CHAT", "chat_response": "I'm having trouble understanding. How can I assist with your crops or market prices?"}

    def route_query(self, user_query: str, task_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Routes the user's query to the proper agent and formats the response.
        """
        if task_data is None:
            task_data = {}
            
        parsed_intent = self._classify_intent(user_query)
        intent = parsed_intent.get("intent", "GENERAL_CHAT").upper()
        
        # Override task_data if LLM explicitly extracted them
        if parsed_intent.get("crop"):
            task_data["crop"] = parsed_intent["crop"]
        if parsed_intent.get("district"):
            task_data["district"] = parsed_intent["district"]
            
        if intent in ["GREETING", "GENERAL_CHAT"]:
            return {
                "status": "success",
                "final_response": parsed_intent.get("chat_response", "Hello! How can I help you today?"),
                "agent_data": None
            }
        
        agent_response = None
        if intent == "SPOILAGE":
            agent_response = self.spoilage_agent.execute(task_data)
        elif intent == "VISION":
            from app.agents.vision_grading_agent import grade_produce_image
            agent_response = grade_produce_image(task_data.get("image_bytes", ""), task_data.get("crop", "Produce"), task_data.get("district", "Unknown"), task_data.get("lang", "English"))
        elif intent == "COST":
            agent_response = self.cost_benefit_agent.execute(task_data)
        elif intent == "MARKET":
            agent_response = self.market_agent.execute(task_data)
        else:
            return {
                "status": "error",
                "final_response": f"Could not route query: '{user_query}' (Intent classified as {intent})",
                "agent_data": None
            }
            
        return {
            "status": "success",
            "final_response": f"Query processed by {agent_response.get('agent', 'Agent')} based on intent '{intent}'.",
            "agent_data": agent_response
        }
