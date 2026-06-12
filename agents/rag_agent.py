"""
agents/rag_agent.py
-------------------
RAG Agent — performs semantic retrieval and enriches context
with relevant schemes beyond the rule-based eligibility filter.
"""

from agents.base import BaseAgent
from rag.rag_chat import rag_answer


class RAGAgent(BaseAgent):

    def __init__(self):
        super().__init__("RAGAgent")

    def run(self, context: dict) -> dict:
        question = context.get("question", "")
        history  = context.get("chat_history", [])

        if not question:
            self._log(context, "No question provided, skipping RAG.")
            context["rag_answer"] = None
            return context

        result = rag_answer(question, history)
        context["rag_answer"] = result["answer"]
        context["rag_sources"] = result["sources"]
        self._log(context, f"RAG retrieved {len(result['sources'])} sources.")
        return context
