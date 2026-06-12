"""
agents/eligibility_agent.py
---------------------------
Runs the eligibility engine against the full dataset
and stores the list of eligible scheme IDs in context.
Only runs if ProfileAgent confirmed the profile is valid.
"""

import pandas as pd
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Eligibility_engine import is_eligible
from agents.base import BaseAgent

_CSV = os.path.join(os.path.dirname(__file__), "..", "scholarships_cleaned.csv")
_df  = pd.read_csv(_CSV).where(pd.notna(pd.read_csv(_CSV)), other=None)


class EligibilityAgent(BaseAgent):

    def __init__(self):
        super().__init__("EligibilityAgent")

    def run(self, context: dict) -> dict:
        if not context.get("profile_valid", False):
            self._log(context, "Skipped — profile is invalid.")
            context["eligible_schemes"] = []
            return context

        profile  = context["user_profile"]
        eligible = [
            row.to_dict()
            for _, row in _df.iterrows()
            if is_eligible(profile, row)
        ]

        context["eligible_schemes"] = eligible
        self._log(context, f"Found {len(eligible)} eligible schemes.")
        return context
