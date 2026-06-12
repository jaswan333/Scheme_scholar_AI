import pandas as pd

# =====================================================
# CATEGORY NORMALIZATION
# Splits composite values like "SC/ST/Women" into
# a list ["SC", "ST", "Women"] for accurate matching
# =====================================================

# Maps alias tokens to canonical category names
CATEGORY_ALIASES = {
    "women": "Women",
    "sc": "SC",
    "st": "ST",
    "obc": "OBC",
    "general": "General",
    "minority": "Minority",
    "pwd": "PWD",
    "farmers": "Farmers",
    "ner": "NER",
    "capf": "CAPF",
    "youth": "Youth",
    "entrepreneurs": "Entrepreneurs",
    "merit": "Merit",
}

def normalize_category(raw_category):
    """
    Converts a raw category string into a clean list.
    "SC/ST/Women" -> ["SC", "ST", "Women"]
    "General"     -> ["General"]
    NaN           -> []
    """
    if pd.isna(raw_category):
        return []

    tokens = str(raw_category).replace(",", "/").split("/")
    result = []
    for token in tokens:
        token = token.strip()
        canonical = CATEGORY_ALIASES.get(token.lower(), token)
        if canonical and canonical not in result:
            result.append(canonical)
    return result


# =====================================================
# SCORING WEIGHTS
# Total = 100 points
# =====================================================

SCORE_WEIGHTS = {
    "age":       15,
    "gender":    0,   # binary gate only, no bonus weight
    "education": 25,
    "state":     20,
    "income":    20,
    "category":  20,
}


# =====================================================
# AGE MATCH
# =====================================================

def age_match(user_age, min_age, max_age):

    if pd.isna(min_age) and pd.isna(max_age):
        return True

    if pd.notna(min_age) and user_age < min_age:
        return False

    if pd.notna(max_age) and user_age > max_age:
        return False

    return True


# =====================================================
# GENDER MATCH
# =====================================================

def gender_match(user_gender, scheme_gender):

    if str(scheme_gender).lower() == "all":
        return True

    return (
        str(user_gender).lower()
        ==
        str(scheme_gender).lower()
    )


# =====================================================
# STATE MATCH
# =====================================================

def state_match(user_state, scheme_state):

    if str(scheme_state).upper() == "ALL":
        return True

    return (
        str(user_state).lower()
        ==
        str(scheme_state).lower()
    )


# =====================================================
# INCOME MATCH
# =====================================================

def income_match(user_income, scheme_income_limit):

    if scheme_income_limit == -1:
        return True

    return user_income <= scheme_income_limit


# =====================================================
# EDUCATION MATCH
# =====================================================

def education_match(
    user_education,
    scheme_education
):

    if pd.isna(scheme_education):
        return True

    if scheme_education == "All":
        return True

    allowed_education = [
        x.strip()
        for x in scheme_education.split(",")
    ]

    return user_education in allowed_education


# =====================================================
# CATEGORY MATCH
# Uses normalized list-based matching
# General schemes are open to everyone
# =====================================================

def category_match(user_category, scheme_category):

    scheme_cats = normalize_category(scheme_category)

    # No restriction -> open to all
    if not scheme_cats:
        return True

    if "General" in scheme_cats:
        return True

    user_cats = normalize_category(user_category)

    # Match if any user category overlaps scheme categories
    return bool(set(user_cats) & set(scheme_cats))


# =====================================================
# MAIN ELIGIBILITY FUNCTION
# =====================================================

def is_eligible(user_profile, scheme):
    return (
        age_match(user_profile["age"], scheme["min_age"], scheme["max_age"])
        and gender_match(user_profile["gender"], scheme["gender"])
        and state_match(user_profile["state"], scheme["state"])
        and income_match(user_profile["annual_income"], scheme["annual_income_limit"])
        and education_match(user_profile["education"], scheme["education_standardized"])
        and category_match(user_profile["category"], scheme["category"])
    )


# =====================================================
# RECOMMENDATION SCORING
# Computes a 0-100 match score + human-readable reasons
# Gender is a hard gate (no score bonus) because
# is_eligible() already filters non-matching genders.
# =====================================================

def score_scheme(user_profile, scheme):
    """
    Returns (score: int, reasons: list[str]).
    Score is the sum of weights for each matched criterion.
    """
    score = 0
    reasons = []

    if age_match(user_profile["age"], scheme["min_age"], scheme["max_age"]):
        score += SCORE_WEIGHTS["age"]
        reasons.append("[x] Age Match")

    if education_match(user_profile["education"], scheme["education_standardized"]):
        score += SCORE_WEIGHTS["education"]
        reasons.append("[x] Education Match")

    if state_match(user_profile["state"], scheme["state"]):
        score += SCORE_WEIGHTS["state"]
        reasons.append("[x] State Match")

    if income_match(user_profile["annual_income"], scheme["annual_income_limit"]):
        score += SCORE_WEIGHTS["income"]
        reasons.append("[x] Income Match")

    if category_match(user_profile["category"], scheme["category"]):
        score += SCORE_WEIGHTS["category"]
        reasons.append("[x] Category Match")

    return score, reasons


# =====================================================
# GET ELIGIBLE SCHEMES  (original function - preserved)
# Returns a flat DataFrame of eligible schemes
# =====================================================

def get_eligible_schemes(user_profile, df):
    eligible_schemes = []

    for _, scheme in df.iterrows():
        if is_eligible(user_profile, scheme):
            eligible_schemes.append({
                "scheme_name":      scheme["scheme_name"],
                "scheme_type":      scheme["scheme_type"],
                "state":            scheme["state"],
                "category":         scheme["category"],
                "education":        scheme["education_standardized"],
                "income_limit":     scheme["annual_income_limit"],
            })

    return pd.DataFrame(eligible_schemes)


# =====================================================
# GET RECOMMENDATIONS  (new - scored + ranked)
# Returns top-N schemes sorted by match score,
# including score, reasons, benefits, and deadline
# =====================================================

def get_recommendations(user_profile, df, top_n=10):
    """
    Returns a list of dicts sorted by match_score descending.
    Each dict contains:
        scheme_id, scheme_name, scheme_type, state,
        benefits, application_end_date,
        match_score, match_reasons
    """
    results = []

    for _, scheme in df.iterrows():
        if not is_eligible(user_profile, scheme):
            continue

        score, reasons = score_scheme(user_profile, scheme)

        results.append({
            "scheme_id":            scheme["scheme_id"],
            "scheme_name":          scheme["scheme_name"],
            "scheme_type":          scheme["scheme_type"],
            "state":                scheme["state"],
            "benefits":             scheme.get("benefits", ""),
            "application_end_date": scheme.get("application_end_date", ""),
            "application_url":      scheme.get("application_url", ""),
            "match_score":          score,
            "match_reasons":        reasons,
        })

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results[:top_n]