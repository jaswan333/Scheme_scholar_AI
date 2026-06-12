"""
agents/profile_agent.py
-----------------------
Validates and normalises the raw user profile before
it is passed to the eligibility and recommendation agents.
"""

from agents.base import BaseAgent

VALID_EDUCATION = {"School", "Diploma", "UG", "PG", "PhD", "PostDoctoral"}
VALID_GENDER    = {"Male", "Female", "Other", "All"}

class ProfileAgent(BaseAgent):

    def __init__(self):
        super().__init__("ProfileAgent")

    def run(self, context: dict) -> dict:
        profile = context.get("user_profile", {})
        errors  = []

        # Normalise gender casing
        gender = str(profile.get("gender", "")).strip().title()
        if gender not in VALID_GENDER:
            errors.append(f"Invalid gender '{gender}'. Expected: {VALID_GENDER}")
        else:
            profile["gender"] = gender

        # Normalise education casing
        education = str(profile.get("education", "")).strip()
        if education not in VALID_EDUCATION:
            errors.append(f"Invalid education '{education}'. Expected: {VALID_EDUCATION}")
        else:
            profile["education"] = education

        # Validate age
        age = profile.get("age")
        if not isinstance(age, (int, float)) or not (1 <= age <= 100):
            errors.append(f"Invalid age '{age}'. Must be 1–100.")

        # Validate income
        income = profile.get("annual_income")
        if not isinstance(income, (int, float)) or income < 0:
            errors.append(f"Invalid annual_income '{income}'. Must be >= 0.")

        context["user_profile"]      = profile
        context["profile_valid"]     = len(errors) == 0
        context["profile_errors"]    = errors
        self._log(context, f"Profile validated. Errors: {errors or 'None'}")
        return context
