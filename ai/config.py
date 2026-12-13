import os
from dataclasses import dataclass

@dataclass(frozen=True)
class AIConfig:
    provider: str = os.getenv("LLM_PROVIDER", "rule_based")
    model_name: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    api_key: str = os.getenv("LLM_API_KEY", "")
    temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))

ai_config = AIConfig()
