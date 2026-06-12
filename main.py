"""
main.py
-------
FastAPI application entry point.
Run with:  uvicorn backend.main:app --reload
           (from project root)
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.models import (
    UserProfile,
    ChatRequest,
    RecommendationResponse,
    RecommendationItem,
    SchemeDetail,
    SchemesListResponse,
    ChatResponse,
)
from backend import services
from reminder_service import get_reminders
from agents.orchestrator import SchemeOrchestrator

_orchestrator = SchemeOrchestrator()

app = FastAPI(
    title="AI Scholarship & Government Scheme Assistant",
    description="Profile-based eligibility matching and ranked recommendations.",
    version="1.0.0",
)

# Allow all origins during development (tighten for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── POST /recommend ───────────────────────────────────

@app.post("/recommend", response_model=RecommendationResponse, tags=["Recommendations"])
def recommend(profile: UserProfile):
    """
    Runs the full multi-agent pipeline:
    ProfileAgent -> EligibilityAgent -> RecommendationAgent -> ReminderAgent
    Returns top-N schemes ranked by match score.
    """
    user_dict = profile.model_dump(exclude={"top_n"})

    # Swap top_n on the shared orchestrator without creating a new one each request
    _orchestrator._pipeline[2].top_n = profile.top_n
    context = _orchestrator.run(user_dict)

    if not context.get("profile_valid", True):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=context["profile_errors"])

    items = [RecommendationItem(**r) for r in context["recommendations"]]
    return RecommendationResponse(
        total_found=len(items),
        user_profile=profile,
        recommendations=items,
    )


# ── GET /schemes ──────────────────────────────────────

@app.get("/schemes", response_model=SchemesListResponse, tags=["Schemes"])
def list_schemes(
    page:  int = Query(1,  ge=1,  description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
):
    """Returns a paginated list of all schemes in the dataset."""
    return services.get_all_schemes(page=page, limit=limit)


# ── GET /scheme/{id} ──────────────────────────────────

@app.get("/scheme/{scheme_id}", response_model=SchemeDetail, tags=["Schemes"])
def get_scheme(scheme_id: str):
    """Returns full details for a single scheme by its scheme_id (e.g. CS001)."""
    scheme = services.get_scheme_by_id(scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found.")
    return scheme


# ── POST /chat ────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(request: ChatRequest):
    """
    AI chat endpoint (stub — Phase 4 will wire in an LLM agent).
    Accepts a question and an optional user profile for context.
    """
    profile_dict = request.user_profile.model_dump() if request.user_profile else None
    return services.chat_response(request.question, profile_dict)


# ── GET /reminders ───────────────────────────────────

@app.get("/reminders", tags=["Reminders"])
def reminders():
    """Returns schemes grouped by deadline status: closing_soon, open_now, upcoming."""
    return get_reminders()


# ── Health check ──────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Scheme Assistant API is running."}
