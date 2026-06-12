"""
agents/recommendation_agent.py
-------------------------------
Scores every eligible scheme and returns the top-N ranked list.
Reads eligible_schemes from context (set by EligibilityAgent).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import math
import pandas as pd
from Eligibility_engine import score_scheme
from agents.base import BaseAgent


def _clean(val):
    """Convert nan/None/float-nan to None, everything else to str-safe value."""
    if val is None:
        return None
    try:
        if math.isnan(float(val)):
            return None
    except (TypeError, ValueError):
        pass
    return val


class RecommendationAgent(BaseAgent):

    def __init__(self, top_n: int = 10):
        super().__init__("RecommendationAgent")
        self.top_n = top_n

    def run(self, context: dict) -> dict:
        eligible = context.get("eligible_schemes", [])

        if not eligible:
            self._log(context, "No eligible schemes to rank.")
            context["recommendations"] = []
            return context

        profile = context["user_profile"]
        scored  = []

        for scheme in eligible:
            row   = pd.Series(scheme)
            score, reasons = score_scheme(profile, row)
            scored.append({
                "scheme_id":            _clean(scheme.get("scheme_id")),
                "scheme_name":          _clean(scheme.get("scheme_name")),
                "scheme_type":          _clean(scheme.get("scheme_type")),
                "state":                _clean(scheme.get("state")),
                "benefits":             _clean(scheme.get("benefits")),
                "application_end_date": _clean(scheme.get("application_end_date")),
                "application_url":      _clean(scheme.get("application_url")),
                "match_score":          score,
                "match_reasons":        reasons,
            })

        scored.sort(key=lambda x: x["match_score"], reverse=True)
        context["recommendations"] = scored[: self.top_n]
        self._log(context, f"Ranked {len(scored)} schemes. Returning top {self.top_n}.")
        return context
