from __future__ import annotations
from orchestrator.types import Observation

class CriticAgent:
    def execute(self, step: str, state, exec_obs: Observation) -> Observation:
        msg = (exec_obs.message or "").lower()
        if exec_obs.success and ("fail" in msg or "error" in msg):
            return Observation(False, f"Critic: inconsistent success for {step}: {exec_obs.message}", [], [], {"critic": True})
        return Observation(True, "Critic ok.", [], [], {"critic": True})
