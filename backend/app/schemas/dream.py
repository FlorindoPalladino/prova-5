"""
Schemas Pydantic per DreamExperience.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class DreamRequest(BaseModel):
    """Schema richiesta generazione sogno."""

    prompt: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Desiderio onirico (es. 'voglio sognare di volare')",
    )
    duration_seconds: Optional[int] = Field(
        default=None,
        ge=120,
        le=300,
        description="Durata esperienza in secondi (120-300)",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "voglio sognare di volare tra le nuvole",
                "duration_seconds": 180,
            }
        }


class DreamResponse(BaseModel):
    """Schema risposta esperienza generata."""

    id: int
    prompt: str
    category: str
    status: str
    duration_seconds: int
    visual_params: Optional[Dict[str, Any]]
    audio_params: Optional[Dict[str, Any]]
    phases_config: Optional[Dict[str, Any]]
    play_count: int
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class DreamListResponse(BaseModel):
    """Schema lista esperienze."""

    total: int
    experiences: List[DreamResponse]


class DreamPayload(BaseModel):
    """Schema payload completo per rendering frontend."""

    id: int
    metadata: Dict[str, Any]
    phases: Dict[str, Any]
    visuals: Dict[str, Any]
    audio: Dict[str, Any]
    sync: Dict[str, Any]


class DreamJournalCreate(BaseModel):
    """Schema per creare entry nel diario sogni."""

    title: Optional[str] = None
    content: str = Field(..., min_length=10)
    dream_experience_id: Optional[int] = None
    emotions: Optional[List[str]] = None
    themes: Optional[List[str]] = None
    dream_date: datetime
    lucid: bool = False
    vividness: Optional[int] = Field(default=None, ge=1, le=5)


class DreamJournalResponse(BaseModel):
    """Schema risposta entry diario."""

    id: int
    title: Optional[str]
    content: str
    emotions: Optional[List[str]]
    themes: Optional[List[str]]
    dream_date: datetime
    lucid: bool
    vividness: Optional[int]
    ai_analysis: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True
