from __future__ import annotations
from orchestrator.types import Observation

class ExplainerAgent:
    def __init__(self, llm):
        self.llm = llm

    def execute(self, step: str, state) -> Observation:
        try:
            txt = self.llm.complete(f"Explain step {step} given state {str(state.facts)[:1200]}")
            return Observation(True, txt, [], [], {})
        except Exception as e:
            return Observation(False, f"ExplainerAgent error: {e}", [], [], {})
