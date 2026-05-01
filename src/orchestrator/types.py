from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

@dataclass
class PlanStep:
    raw: str
    action: str
    t: int

@dataclass
class Observation:
    success: bool
    message: str
    new_facts: List[str] = None
    remove_facts: List[str] = None
    data: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        if self.new_facts is None:
            self.new_facts = []
        if self.remove_facts is None:
            self.remove_facts = []
        if self.data is None:
            self.data = {}
