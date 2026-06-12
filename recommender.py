"""
recommender.py
--------------
Entry point to run Phase 1 recommendations.
Uses get_recommendations() from Eligibility_engine.py
to return scored + ranked schemes for a user profile.
"""

import pandas as pd
from Eligibility_engine import get_recommendations, get_eligible_schemes

# ── Dataset ───────────────────────────────────────────
df = pd.read_csv("scholarships_cleaned.csv")

# ── Sample User Profile ───────────────────────────────
user = {
    "age":           20,
    "gender":        "Male",
    "education":     "UG",
    "annual_income": 250000,
    "state":         "Tamil Nadu",
    "category":      "OBC",
}

# ── Run Scorer ────────────────────────────────────────
recommendations = get_recommendations(user, df, top_n=10)

print(f"\nTop {len(recommendations)} Recommended Schemes\n")
print("=" * 60)

for rank, scheme in enumerate(recommendations, start=1):
    print(f"\n#{rank}  {scheme['scheme_name']}")
    print(f"    Match Score : {scheme['match_score']}/100")
    print(f"    Type        : {scheme['scheme_type']}")
    print(f"    State       : {scheme['state']}")
    print(f"    Benefits    : {scheme['benefits']}")
    print(f"    Last Date   : {scheme['application_end_date']}")
    print(f"    Reasons     : {', '.join(scheme['match_reasons'])}")
    print(f"    Apply URL   : {scheme['application_url']}")

# ── Backward compatibility check ─────────────────────
eligible_df = get_eligible_schemes(user, df)
print(f"\n[Legacy] Eligible Schemes Found: {len(eligible_df)}")
