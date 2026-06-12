"""
reminder_service.py
-------------------
Tracks application deadlines and classifies schemes into:
  - open_now      : start <= today <= end
  - closing_soon  : end within next 7 days
  - upcoming      : start is in the future
  - closed        : end date has passed

Designed so email / WhatsApp notifications can be added later
by consuming get_reminders() output.
"""

from datetime import date, timedelta
import pandas as pd
import os

_CSV = os.path.join(os.path.dirname(__file__), "scholarships_cleaned.csv")
_df  = pd.read_csv(_CSV)


def _parse(val):
    """Safely parse a date string; returns None on failure or NaT."""
    try:
        result = pd.to_datetime(val)
        if pd.isna(result):
            return None
        return result.date()
    except Exception:
        return None


def get_reminders() -> dict:
    """
    Returns four categorised lists of schemes based on today's date.
    Each item contains: scheme_id, scheme_name, scheme_type,
                        application_start_date, application_end_date,
                        status, days_left
    """
    today        = date.today()
    cutoff_soon  = today + timedelta(days=7)

    open_now, closing_soon, upcoming, closed = [], [], [], []

    for _, row in _df.iterrows():
        start = _parse(row.get("application_start_date"))
        end   = _parse(row.get("application_end_date"))

        item = {
            "scheme_id":              row.get("scheme_id"),
            "scheme_name":            row.get("scheme_name"),
            "scheme_type":            row.get("scheme_type"),
            "application_start_date": str(start) if start else None,
            "application_end_date":   str(end)   if end   else None,
            "days_left":              (end - today).days if end else None,
        }

        if end and end < today:
            closed.append({**item, "status": "Closed"})
        elif end and end <= cutoff_soon and (not start or start <= today):
            closing_soon.append({**item, "status": "Closing Soon"})
        elif start and start > today:
            upcoming.append({**item, "status": "Upcoming"})
        elif (not start or start <= today) and (not end or end >= today):
            open_now.append({**item, "status": "Open"})
        else:
            closed.append({**item, "status": "Closed"})

    # Sort each group by end date (soonest first), None dates go last
    def sort_key(x):
        return x["days_left"] if x["days_left"] is not None else 9999

    closing_soon.sort(key=sort_key)
    open_now.sort(key=sort_key)
    upcoming.sort(key=lambda x: x["application_start_date"] or "9999")

    return {
        "today":         str(today),
        "closing_soon":  closing_soon,
        "open_now":      open_now,
        "upcoming":      upcoming,
        "closed_count":  len(closed),
    }
