"""
services.py
-----------
Business logic layer.
Loads the dataset once at startup and exposes
clean functions consumed by the API routes.
"""

import sys
import os
import pandas as pd

# Allow imports from project root (Eligibility_engine.py lives there)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Eligibility_engine import get_recommendations, normalize_category

# ── Dataset (loaded once at module import) ────────────
_CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "scholarships_cleaned.csv")
df = pd.read_csv(_CSV_PATH)

# Replace NaN with None so JSON serialization works cleanly
df = df.where(pd.notna(df), other=None)


# ── Helpers ───────────────────────────────────────────

def _row_to_detail(row: pd.Series) -> dict:
    """Convert a DataFrame row to a plain dict for SchemeDetail."""
    return {
        "scheme_id":              row.get("scheme_id"),
        "scheme_name":            row.get("scheme_name"),
        "scheme_type":            row.get("scheme_type"),
        "ministry_or_department": row.get("ministry_or_department"),
        "official_website":       row.get("official_website"),
        "application_url":        row.get("application_url"),
        "description":            row.get("description"),
        "target_beneficiaries":   row.get("target_beneficiaries"),
        "eligibility_criteria":   row.get("eligibility_criteria"),
        "education_level":        row.get("education_level"),
        "gender":                 row.get("gender"),
        "category":               row.get("category"),
        "annual_income_limit":    row.get("annual_income_limit"),
        "state":                  row.get("state"),
        "benefits":               row.get("benefits"),
        "required_documents":     row.get("required_documents"),
        "application_start_date": str(row.get("application_start_date") or ""),
        "application_end_date":   str(row.get("application_end_date") or ""),
        "status":                 row.get("status"),
        "last_updated_date":      str(row.get("last_updated_date") or ""),
    }


# ── Service Functions ─────────────────────────────────

def recommend(user_profile: dict, top_n: int = 10) -> list:
    """Return top-N scored recommendations for a user profile."""
    return get_recommendations(user_profile, df, top_n=top_n)


def get_all_schemes(page: int = 1, limit: int = 20) -> dict:
    """Return a paginated summary list of all schemes."""
    total = len(df)
    start = (page - 1) * limit
    end   = start + limit
    slice_df = df.iloc[start:end]

    schemes = [
        {
            "scheme_id":   row.get("scheme_id"),
            "scheme_name": row.get("scheme_name"),
            "scheme_type": row.get("scheme_type"),
            "state":       row.get("state"),
            "status":      row.get("status"),
            "category":    row.get("category"),
        }
        for _, row in slice_df.iterrows()
    ]
    return {"total": total, "page": page, "limit": limit, "schemes": schemes}


def get_scheme_by_id(scheme_id: str) -> dict | None:
    """Return full details for a single scheme by scheme_id."""
    match = df[df["scheme_id"].str.upper() == scheme_id.upper()]
    if match.empty:
        return None
    return _row_to_detail(match.iloc[0])


def chat_response(question: str, user_profile: dict | None) -> dict:
    """
    Placeholder chat handler.
    Phase 4 will replace this with an LLM-powered agent.
    For now, returns a canned response so the API contract is stable.
    """
    return {
        "answer": (
            "AI chat is coming in Phase 4. "
            f"You asked: '{question}'. "
            "Meanwhile, use POST /recommend to get matched schemes."
        ),
        "sources": [],
    }
