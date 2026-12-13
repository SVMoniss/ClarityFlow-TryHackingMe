from pathlib import Path
from ai.config import ai_config

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

def load_prompt(filename: str) -> str:
    path = PROMPTS_DIR / filename
    return path.read_text(encoding="utf-8") if path.exists() else ""

class LLMService:
    def __init__(self):
        self.provider = ai_config.provider
        self.model = ai_config.model_name

    def is_live_llm_configured(self) -> bool:
        return bool(ai_config.api_key and self.provider != "rule_based")
