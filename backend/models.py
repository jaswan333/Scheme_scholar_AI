"""
models.py
---------
Pydantic schemas for all API request and response bodies.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ── Request Schemas ───────────────────────────────────

class UserProfile(BaseModel):
    age:           int          = Field(..., ge=1, le=100, example=20)
    gender:        str          = Field(..., example="Male")
    education:     str          = Field(..., example="UG")
    annual_income: int          = Field(..., ge=0, example=250000)
    state:         str          = Field(..., example="Tamil Nadu")
    category:      str          = Field(..., example="OBC")
    top_n:         Optional[int] = Field(10, ge=1, le=50)


class ChatRequest(BaseModel):
    question:  str = Field(..., example="What documents do I need for PM Scholarship?")
    scheme_id: Optional[str] = None
    history:   Optional[List[dict]] = []
    user_profile: Optional[UserProfile] = None


class RAGChatRequest(BaseModel):
    question: str = Field(..., example="Which scholarships are available for OBC students?")
    history:  Optional[List[dict]] = []


# ── Response Schemas ──────────────────────────────────

class RecommendationItem(BaseModel):
    scheme_id:            str
    scheme_name:          str
    scheme_type:          str
    state:                str
    benefits:             Optional[str] = None
    application_end_date: Optional[str] = None
    application_url:      Optional[str] = None
    match_score:          int
    match_reasons:        List[str]

    @classmethod
    def __get_validators__(cls):
        yield cls

    model_config = {"coerce_numbers_to_str": False}


class RecommendationResponse(BaseModel):
    total_found: int
    user_profile: UserProfile
    recommendations: List[RecommendationItem]


class SchemeDetail(BaseModel):
    scheme_id:              str
    scheme_name:            str
    scheme_type:            str
    ministry_or_department: Optional[str]
    official_website:       Optional[str]
    application_url:        Optional[str]
    description:            Optional[str]
    target_beneficiaries:   Optional[str]
    eligibility_criteria:   Optional[str]
    education_level:        Optional[str]
    gender:                 Optional[str]
    category:               Optional[str]
    annual_income_limit:    Optional[float]
    state:                  Optional[str]
    benefits:               Optional[str]
    required_documents:     Optional[str]
    application_start_date: Optional[str]
    application_end_date:   Optional[str]
    status:                 Optional[str]
    last_updated_date:      Optional[str]


class SchemeSummary(BaseModel):
    scheme_id:   str
    scheme_name: str
    scheme_type: str
    state:       str
    status:      Optional[str]
    category:    Optional[str]


class SchemesListResponse(BaseModel):
    total:   int
    page:    int
    limit:   int
    schemes: List[SchemeSummary]


class ChatResponse(BaseModel):
    answer:  str
    sources: List[dict] = []
