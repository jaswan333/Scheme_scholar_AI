"""
agents/reminder_agent.py
------------------------
Reads recommendations from context and annotates each one
with a deadline alert (closing_soon / open / upcoming / closed).
Also surfaces the top 3 closing-soon schemes as dashboard alerts.

Designed so future WhatsApp / email dispatch can be added by
consuming context["deadline_alerts"] downstream.
"""

from datetime import date, timedelta
from agents.base import BaseAgent


def _classify(end_str) -> tuple[str, int | None]:
    """Returns (status_label, days_left)."""
    if not end_str or str(end_str) in ("nan", "None", ""):
        return "No Deadline", None
    try:
        end  = date.fromisoformat(str(end_str)[:10])
        diff = (end - date.today()).days
        if diff < 0:   return "Closed",       diff
        if diff <= 7:  return "Closing Soon",  diff
        return             "Open",             diff
    except ValueError:
        return "Unknown", None


class ReminderAgent(BaseAgent):

    def __init__(self):
        super().__init__("ReminderAgent")

    def run(self, context: dict) -> dict:
        recommendations = context.get("recommendations", [])
        alerts = []

        for rec in recommendations:
            status, days_left = _classify(rec.get("application_end_date"))
            rec["deadline_status"] = status
            rec["days_left"]       = days_left

            if status == "Closing Soon":
                alerts.append({
                    "scheme_id":   rec["scheme_id"],
                    "scheme_name": rec["scheme_name"],
                    "days_left":   days_left,
                    "message":     f"Apply within {days_left} day(s)!",
                })

        context["recommendations"] = recommendations
        context["deadline_alerts"] = alerts
        self._log(context, f"Annotated deadlines. {len(alerts)} closing-soon alert(s).")
        return context
