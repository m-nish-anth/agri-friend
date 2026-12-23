from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the framework-free multi-agent system.
    """
    
    @abstractmethod
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's assigned task given a dictionary of parameters.
        Returns a dictionary containing the results.
        """
        pass
