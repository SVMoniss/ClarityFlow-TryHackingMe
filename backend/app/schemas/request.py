from pydantic import BaseModel, Field
from typing import List

class AnalyzeRequest(BaseModel):
    project_name: str = Field(..., min_length=1)
    client_name: str = Field(..., min_length=1)
    raw_text: str = Field(..., min_length=5)
    currency: str = "USD"

class ScopeCheckRequest(BaseModel):
    project_name: str
    confirmed_requirements: List[str] = []
    new_request: str = Field(..., min_length=3)
    hourly_rate: float = 100.0
