"""
agents/llm_profile_agent.py
----------------------------
Extracts a structured user profile from a natural language description
using Groq LLM.

Example:
  Input:  "I am a 20 year old OBC engineering student from Tamil Nadu"
  Output: {"age": 20, "education": "UG", "category": "OBC", "state": "Tamil Nadu",
           "gender": "Male", "annual_income": 0}
"""

import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

EXTRACT_PROMPT = """Extract user profile details from the text below.
Return ONLY a valid JSON object with these exact keys:
  age (integer or null),
  gender ("Male"/"Female"/"Other"/"All"),
  education ("School"/"Diploma"/"UG"/"PG"/"PhD"/"PostDoctoral" or null),
  annual_income (integer or 0 if not mentioned),
  state (Indian state name or "ALL" if not mentioned),
  category ("General"/"SC"/"ST"/"OBC"/"Minority"/"PWD"/"Women"/"Farmers" or "General" if not mentioned)

Rules:
- "engineering student" or "undergraduate" → education: "UG"
- "postgraduate" or "masters" → education: "PG"
- "10th/12th student" or "school" → education: "School"
- If age not mentioned, use null
- Return ONLY the JSON, no explanation

Text: {text}"""


def extract_profile_from_text(text: str) -> dict:
    """
    Parse natural language into a structured profile dict.
    Falls back to safe defaults if LLM fails.
    """
    prompt = EXTRACT_PROMPT.format(text=text)

    try:
        response = _client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.1,
        )
        raw = response.choices[0].message.content.strip()

        # Extract JSON even if wrapped in markdown code blocks
        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if json_match:
            profile = json.loads(json_match.group())
            # Apply safe defaults for missing keys
            profile.setdefault("age", 20)
            profile.setdefault("gender", "Male")
            profile.setdefault("education", "UG")
            profile.setdefault("annual_income", 0)
            profile.setdefault("state", "ALL")
            profile.setdefault("category", "General")
            return profile

    except Exception as e:
        pass

    # Safe fallback
    return {
        "age": 20, "gender": "Male", "education": "UG",
        "annual_income": 0, "state": "ALL", "category": "General",
    }
