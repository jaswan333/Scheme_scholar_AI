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
    RAGChatRequest,
    RecommendationResponse,
    RecommendationItem,
    SchemeDetail,
    SchemesListResponse,
    ChatResponse,
)
from backend import services
from reminder_service import get_reminders
from agents.orchestrator import SchemeOrchestrator
from chat_service import ask_scheme
from rag.rag_chat import rag_answer
from agents.llm_profile_agent import extract_profile_from_text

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
    Scheme-specific AI chat using Groq LLM.
    Requires scheme_id to load scheme context.
    """
    if not request.scheme_id:
        return ChatResponse(answer="Please provide a scheme_id to ask scheme-specific questions.", sources=[])

    scheme = services.get_scheme_by_id(request.scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{request.scheme_id}' not found.")

    answer = ask_scheme(scheme, request.question, request.history or [])
    return ChatResponse(answer=answer, sources=[{"scheme_id": request.scheme_id, "scheme_name": scheme["scheme_name"]}])


# ── POST /rag-chat ────────────────────────────────────

@app.post("/rag-chat", response_model=ChatResponse, tags=["Chat"])
def rag_chat(request: RAGChatRequest):
    """
    General RAG-based AI chat.
    Retrieves relevant schemes semantically, then answers with Groq LLM.
    """
    result = rag_answer(request.question, request.history or [])
    return ChatResponse(answer=result["answer"], sources=result["sources"])


# ── POST /extract-profile ─────────────────────────────

@app.post("/extract-profile", tags=["Chat"])
def extract_profile(payload: dict):
    """
    Extract structured profile from natural language text.
    Input:  {"text": "I am a 20 year old OBC engineering student from Tamil Nadu"}
    Output: {"age": 20, "education": "UG", "category": "OBC", "state": "Tamil Nadu", ...}
    """
    text = payload.get("text", "")
    if not text:
        raise HTTPException(status_code=422, detail="'text' field is required.")
    return extract_profile_from_text(text)


# ── GET /reminders ───────────────────────────────────

@app.get("/reminders", tags=["Reminders"])
def reminders():
    """Returns schemes grouped by deadline status: closing_soon, open_now, upcoming."""
    return get_reminders()


# ── Health check ──────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Scheme Assistant API is running."}
