from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any
import re

@dataclass
class WorldState:
    facts: List[str] = field(default_factory=list)
    step_index: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def _normalize_fact(self, fact: str) -> str:
        fact = fact.strip()
        if not fact:
            return ""
        if not fact.endswith('.'):
            fact += '.'
        return fact

    def add_facts(self, new_facts: List[str]):
        for fact in new_facts:
            fact = self._normalize_fact(fact)
            if fact and fact not in self.facts:
                self.facts.append(fact)

    def remove_facts(self, facts_to_remove: List[str]):
        normalized = {self._normalize_fact(f) for f in facts_to_remove if self._normalize_fact(f)}
        if not normalized:
            return
        self.facts = [f for f in self.facts if self._normalize_fact(f) not in normalized]

    def replace_matching(self, pattern: str, replacement_fact: str):
        rx = re.compile(pattern)
        self.facts = [f for f in self.facts if not rx.match(f.strip())]
        self.add_facts([replacement_fact])

    def to_facts_lp_reset_time1(self) -> str:
        out = []
        for fact in self.facts:
            f = fact.strip().rstrip('.')
            f = re.sub(r",\s*\d+\)$", ",1)", f)
            out.append(f + ".")
        return "\n".join(out) + ("\n" if out else "")
