"""
symptom_models.py
=================
Pydantic request/response models for the symptom recommendation API.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── Request models ─────────────────────────────────────────────

class FreeTextRequest(BaseModel):
    """User typed a sentence describing their symptoms."""
    text: str = Field(..., min_length=3, max_length=2000,
                      example="I feel tired all the time and my hair is falling out")


class ChecklistRequest(BaseModel):
    """User selected symptoms from a checklist (by symptom key)."""
    symptoms: list[str] = Field(..., min_items=1,
                                example=["fatigue", "hair_fall", "thyroid"])


# ── Response models ────────────────────────────────────────────

class DetectedSymptomOut(BaseModel):
    symptom_key:     str
    symptom_label:   str
    emoji:           str
    matched_keyword: str
    test_codes:      list[str]


class RecommendedTestOut(BaseModel):
    test_code:       str
    test_name:       Optional[str]   = None   # filled from DB lookup
    test_description:Optional[str]  = None
    final_price:     Optional[float] = None
    striked_price:   Optional[float] = None
    sample_type:     Optional[str]   = None
    report_time:     Optional[str]   = None
    fasting_required:Optional[bool]  = None
    relevance_score: int
    covers_symptoms: list[str]


class SymptomIn(BaseModel):
    key:   str
    label: str
    emoji: str


class RecommendationResponse(BaseModel):
    raw_input:         str
    detected_symptoms: list[DetectedSymptomOut]
    recommended_tests: list[RecommendedTestOut]
    confidence_score:  float
    no_match:          bool
    message:           str


class AllSymptomsResponse(BaseModel):
    symptoms: list[SymptomIn]