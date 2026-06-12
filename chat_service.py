"""
chat_service.py
---------------
Scheme-specific LLM chat using Groq + Llama-3.1-8B-Instant.
Given a scheme's details and a user question, returns a natural language answer.
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

SYSTEM_PROMPT = """You are a helpful government scheme assistant.
You answer questions about scholarships and government welfare schemes clearly and concisely.
Only use the scheme information provided. If something is not mentioned, say so honestly.
Keep answers short, friendly and easy to understand."""


def build_scheme_context(scheme: dict) -> str:
    """Build a text block from scheme fields to inject as LLM context."""
    fields = [
        ("Scheme Name",          scheme.get("scheme_name")),
        ("Description",          scheme.get("description")),
        ("Benefits",             scheme.get("benefits")),
        ("Eligibility Criteria", scheme.get("eligibility_criteria")),
        ("Required Documents",   scheme.get("required_documents")),
        ("Target Beneficiaries", scheme.get("target_beneficiaries")),
        ("Education Level",      scheme.get("education_level")),
        ("Category",             scheme.get("category")),
        ("State",                scheme.get("state")),
        ("Income Limit",         scheme.get("annual_income_limit")),
        ("Application URL",      scheme.get("application_url")),
        ("Application End Date", scheme.get("application_end_date")),
    ]
    lines = [f"{k}: {v}" for k, v in fields if v and str(v) not in ("nan", "None", "")]
    return "\n".join(lines)


def ask_scheme(scheme: dict, question: str, history: list = None) -> str:
    """
    Ask a question about a specific scheme.
    history: list of {"role": "user"/"assistant", "content": "..."} for multi-turn chat.
    """
    context = build_scheme_context(scheme)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": f"Here is the scheme information:\n\n{context}"},
        {"role": "assistant", "content": "Understood. I have the scheme details. What would you like to know?"},
    ]

    if history:
        messages.extend(history[-6:])  # keep last 3 turns for context

    messages.append({"role": "user", "content": question})

    response = _client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=512,
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()
