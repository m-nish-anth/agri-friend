from typing import Any, Dict
from app.core.base_agent import BaseAgent
from app.services.market_data_service import get_market_context

class MarketAndLogisticsAgent(BaseAgent):
    """
    Agent responsible for handling market prices and logistics queries.
    """
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        crop = task.get("crop", "Paddy")
        district = task.get("district", "Mandya")
        lang = task.get("lang", "English")
        
        result = get_market_context(crop, district, lang=lang)
        
        return {
            "agent": "MarketAndLogisticsAgent",
            "status": "success",
            "data": result
        }
