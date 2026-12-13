import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


class LLMService:
    """Lightweight HTTP client for OpenAI-compatible chat completion APIs (Groq, xAI, etc.)."""

    def __init__(self) -> None:
        self.api_key: str = os.getenv("LLM_API_KEY", "").strip()
        self.provider: str = os.getenv("LLM_PROVIDER", "").strip().lower()
        self.base_url: str = os.getenv("LLM_BASE_URL", "").strip()
        env_model: str = os.getenv("LLM_MODEL", "").strip()

        default_model = ""
        if not self.base_url:
            if self.api_key.startswith("gsk_") or self.provider == "groq":
                self.base_url = "https://api.groq.com/openai/v1/chat/completions"
                default_model = "llama-3.3-70b-versatile"
                if not self.provider:
                    self.provider = "groq"
            elif self.api_key.startswith("xai-") or self.provider in ("xai", "grok"):
                self.base_url = "https://api.x.ai/v1/chat/completions"
                default_model = "grok-3-mini"
                if not self.provider:
                    self.provider = "xai"
        else:
            if self.api_key.startswith("gsk_") or self.provider == "groq":
                default_model = "llama-3.3-70b-versatile"
            elif self.api_key.startswith("xai-") or self.provider in ("xai", "grok"):
                default_model = "grok-3-mini"

        self.model: str = env_model or default_model

    def is_live_llm_configured(self) -> bool:
        """Return True when an API key, endpoint URL, and model are available and not forced to rule_based."""
        return bool(
            self.api_key
            and self.base_url
            and self.model
            and self.provider != "rule_based"
        )

    def _read_prompt(self, filename: str) -> str:
        path = PROMPTS_DIR / filename
        if path.exists():
            return path.read_text(encoding="utf-8").strip()
        return ""

    def build_analysis_system_prompt(self) -> str:
        """Combine prompt templates from ai/prompts/ with strict JSON schema instructions."""
        parts = [
            self._read_prompt("requirement_extraction.txt"),
            self._read_prompt("classification.txt"),
            self._read_prompt("question_generation.txt"),
            self._read_prompt("brief_generation.txt"),
        ]
        prompt_body = "\n\n".join(p for p in parts if p)
        schema_instructions = (
            "Return ONLY a single valid JSON object (no markdown fences) with these exact top-level keys:\n"
            '- "requirements": list of objects with keys {"code", "title", "description", "category", "status", "priority", "evidence_quote"}. '
            'Every "evidence_quote" MUST be an exact verbatim substring from the user input.\n'
            '- "conflicts": list of objects with keys {"title", "statement_a", "statement_b", "explanation", "severity"}.\n'
            '- "missing_areas": list of short strings describing omitted critical areas.\n'
            '- "clarification_questions": list of objects with keys {"category", "question", "priority"}.\n'
            '- "project_brief": concise executive summary string.'
        )
        return f"{prompt_body}\n\n{schema_instructions}".strip()

    def call_llm_json(
        self, system_prompt: str, user_text: str
    ) -> Optional[Dict[str, Any]]:
        """Call the configured chat completions endpoint and parse JSON output, returning None on failure."""
        if not self.is_live_llm_configured():
            return None

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
        }

        try:
            resp = httpx.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=25.0,
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            if not isinstance(content, str):
                return None
            cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.IGNORECASE)
            parsed = json.loads(cleaned)
            return parsed if isinstance(parsed, dict) else None
        except (
            httpx.HTTPError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            json.JSONDecodeError,
        ):
            return None
