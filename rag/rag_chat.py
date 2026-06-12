"""
rag/rag_chat.py
---------------
Full RAG pipeline:
  User Query → Embedding Search → Top Schemes → Groq LLM → Final Answer

Handles general questions like:
  "Which scholarships are available for OBC engineering students in Tamil Nadu?"
"""

import os
from groq import Groq
from dotenv import load_dotenv
from rag.retrieval import retrieve

load_dotenv()
_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

RAG_SYSTEM_PROMPT = """You are an expert AI assistant helping Indian students and citizens
find government scholarships and welfare schemes.

You will be given relevant scheme information retrieved from a database.
Use ONLY this information to answer the question.
Be specific, helpful and concise. Format lists clearly.
If the retrieved schemes don't fully answer the question, say so honestly."""


def _format_schemes_for_prompt(schemes: list[dict]) -> str:
    """Format retrieved schemes into a readable context block for the LLM."""
    blocks = []
    for i, s in enumerate(schemes, 1):
        fields = [
            f"Scheme {i}: {s.get('scheme_name', 'N/A')}",
            f"  Type: {s.get('scheme_type', 'N/A')}",
            f"  State: {s.get('state', 'N/A')}",
            f"  Category: {s.get('category', 'N/A')}",
            f"  Education: {s.get('education_level', 'N/A')}",
            f"  Benefits: {s.get('benefits', 'N/A')}",
            f"  Eligibility: {s.get('eligibility_criteria', 'N/A')}",
            f"  Documents: {s.get('required_documents', 'N/A')}",
            f"  Status: {s.get('status', 'N/A')}",
            f"  Deadline: {s.get('application_end_date', 'N/A')}",
        ]
        blocks.append("\n".join(
            f for f in fields
            if not f.strip().endswith("N/A") and not f.strip().endswith("nan")
        ))
    return "\n\n".join(blocks)


def rag_answer(question: str, history: list = None) -> dict:
    """
    Main RAG entry point.
    Returns {"answer": str, "sources": [{"scheme_id", "scheme_name", "state"}]}
    """
    # Step 1: Retrieve relevant schemes
    schemes = retrieve(question, top_k=5)

    if not schemes:
        return {
            "answer": "I couldn't find relevant schemes in the database. "
                      "Please try building the embeddings first by running: "
                      "scholar\\Scripts\\python.exe rag/create_embeddings.py",
            "sources": [],
        }

    # Step 2: Build context
    context = _format_schemes_for_prompt(schemes)

    # Step 3: Build messages
    messages = [
        {"role": "system", "content": RAG_SYSTEM_PROMPT},
        {"role": "user", "content": f"Retrieved scheme information:\n\n{context}"},
        {"role": "assistant", "content": "I have reviewed the relevant schemes. What is your question?"},
    ]

    if history:
        messages.extend(history[-6:])

    messages.append({"role": "user", "content": question})

    # Step 4: Call Groq LLM
    response = _client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=768,
        temperature=0.3,
    )

    answer = response.choices[0].message.content.strip()

    # Step 5: Build sources list
    sources = [
        {
            "scheme_id":   str(s.get("scheme_id", "")),
            "scheme_name": str(s.get("scheme_name", "")),
            "state":       str(s.get("state", "")),
        }
        for s in schemes
    ]

    return {"answer": answer, "sources": sources}
