from __future__ import annotations
from orchestrator.types import PlanStep, Observation
from orchestrator.core.state import WorldState

class Dispatcher:
    def __init__(self, coder_agent, explainer_agent=None, critic_agent=None):
        self.coder = coder_agent
        self.explainer = explainer_agent
        self.critic = critic_agent

    def execute_step(self, step: PlanStep, state: WorldState) -> Observation:
        obs = self.coder.execute(step.action, state)
        if self.critic is not None:
            critique = self.critic.execute(step.action, state, obs)
            if not critique.success:
                return critique
        if self.explainer is not None:
            exp = self.explainer.execute(step.action, state)
            obs.data["explanation"] = exp.message
        return obs
