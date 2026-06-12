"""
agents/base.py
--------------
Abstract base class for all agents.
Every agent receives a context dict, processes it,
and returns an updated context dict.
This design allows agents to be chained in a pipeline.
"""

from abc import ABC, abstractmethod


class BaseAgent(ABC):

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def run(self, context: dict) -> dict:
        """
        Process the context and return an updated version.
        Always call super().run(context) first if overriding
        to keep the audit trail intact.
        """
        pass

    def _log(self, context: dict, message: str):
        """Append a step to the audit trail inside context."""
        context.setdefault("audit_trail", []).append(
            {"agent": self.name, "message": message}
        )
