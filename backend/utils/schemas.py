"""
Shared Pydantic response schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
import time


class DetectionResponse(BaseModel):
    id: Optional[str] = None
    type: str
    result: str                     # "Real" | "Fake"
    confidence: float               # 0-100
    reason: str
    details: Optional[dict] = None
    
    # Deep Analysis Metrics
    ai_percentage: Optional[float] = None               # 0-100: AI detection %
    real_percentage: Optional[float] = None             # 0-100: Authenticity %
    fake_percentage: Optional[float] = None             # 0-100: Fake detection %
    analysis: Optional[str] = None                      # Detailed LLM analysis
    
    timestamp: float = Field(default_factory=time.time)

    model_config = {"arbitrary_types_allowed": True}


class HistoryItem(BaseModel):
    id: Optional[str] = None
    filename: Optional[str] = None
    type: str
    result: str
    confidence: float
    reason: str
    ai_percentage: Optional[float] = None
    analysis: Optional[str] = None
    timestamp: float


class HistoryResponse(BaseModel):
    items: List[HistoryItem]
    total: int
    stats: dict
