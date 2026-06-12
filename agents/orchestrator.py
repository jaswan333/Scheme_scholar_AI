"""
agents/orchestrator.py
----------------------
Chains agents in sequence:
  User → ProfileAgent → EligibilityAgent → RecommendationAgent → ReminderAgent

Each agent receives the full context dict and returns an updated version.
The orchestrator returns the final context so callers can read:
  - context["recommendations"]   : ranked + deadline-annotated schemes
  - context["deadline_alerts"]   : closing-soon alerts
  - context["profile_errors"]    : validation errors (if any)
  - context["audit_trail"]       : step-by-step log of agent actions
"""

from agents.profile_agent        import ProfileAgent
from agents.eligibility_agent    import EligibilityAgent
from agents.recommendation_agent import RecommendationAgent
from agents.reminder_agent       import ReminderAgent


class SchemeOrchestrator:

    def __init__(self, top_n: int = 10):
        self._pipeline = [
            ProfileAgent(),
            EligibilityAgent(),
            RecommendationAgent(top_n=top_n),
            ReminderAgent(),
        ]

    def run(self, user_profile: dict) -> dict:
        """
        Entry point. Pass a raw user profile dict.
        Returns the fully enriched context dict.
        """
        context = {"user_profile": user_profile, "audit_trail": []}
        for agent in self._pipeline:
            context = agent.run(context)
        return context
