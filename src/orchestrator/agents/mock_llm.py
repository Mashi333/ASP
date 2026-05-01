from __future__ import annotations
import json
import re
from typing import Dict, Any, List


def _extract_between(text: str, start: str, end: str | None = None) -> str:
    if start not in text:
        return ""
    s = text.split(start, 1)[1]
    if end and end in s:
        s = s.split(end, 1)[0]
    return s.strip()


class MockLLM:
    """A deterministic mock executor/explainer for arbitrary ASP domains.

    Behavior order:
    1. Apply exact action rules from MOCK_EFFECTS_JSON if provided.
    2. Apply built-in heuristics for common action names.
    3. Fall back to adding done(action,1).
    """

    def complete(self, prompt: str) -> str:
        step = _extract_between(prompt, "Step:", "State:")
        state_text = _extract_between(prompt, "State:", "MOCK_EFFECTS_JSON:")
        effects_text = _extract_between(prompt, "MOCK_EFFECTS_JSON:")
        effects = self._parse_effects(effects_text)

        if prompt.lower().startswith("explain step"):
            return self._explain(step)

        payload = self._build_payload(step, state_text, effects)
        return json.dumps(payload)

    def _parse_effects(self, text: str) -> Dict[str, Any]:
        text = text.strip()
        if not text:
            return {}
        try:
            return json.loads(text)
        except Exception:
            return {}

    def _build_payload(self, step: str, state_text: str, effects: Dict[str, Any]) -> Dict[str, Any]:
        action_name, args = self._split_action(step)
        exact = effects.get("exact", {}) if isinstance(effects, dict) else {}
        if step in exact:
            return self._normalize_payload(step, exact[step])
        if action_name in exact:
            return self._normalize_payload(step, exact[action_name])

        if self._has_failure_marker(step, action_name, state_text):
            return {
                "success": False,
                "message": f"Simulated failure for action '{step}' based on state markers.",
                "new_facts": [],
                "remove_facts": [],
                "code": "",
            }

        heur = self._heuristic_effects(action_name, args, state_text)
        return heur

    def _normalize_payload(self, step: str, payload: Any) -> Dict[str, Any]:
        if not isinstance(payload, dict):
            return {
                "success": True,
                "message": f"Executed {step} via configured mock rule.",
                "new_facts": [],
                "remove_facts": [],
                "code": "",
            }
        return {
            "success": bool(payload.get("success", True)),
            "message": str(payload.get("message", f"Executed {step}.")),
            "new_facts": list(payload.get("new_facts", [])),
            "remove_facts": list(payload.get("remove_facts", [])),
            "code": str(payload.get("code", "")),
        }

    def _split_action(self, step: str):
        m = re.match(r"\s*([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)\s*$", step)
        if not m:
            return step.strip(), []
        name = m.group(1).strip()
        args = [a.strip() for a in m.group(2).split(",") if a.strip()]
        return name, args

    def _has_failure_marker(self, step: str, action_name: str, state_text: str) -> bool:
        markers = [
            f"fail({action_name},1).",
            f"fail({step},1).",
            f"blocked({action_name},1).",
            f"blocked({step},1).",
        ]
        return any(m in state_text for m in markers)

    def _heuristic_effects(self, action_name: str, args: List[str], state_text: str) -> Dict[str, Any]:
        lname = action_name.lower()

        if lname == "move" and len(args) >= 2:
            b, to = args[0], args[1]
            remove = []
            for old in re.findall(rf"on\({re.escape(b)},([^,\)]+),1\)\.", state_text):
                remove.append(f"on({b},{old},1).")
            return {
                "success": True,
                "message": f"Moved {b} to {to}.",
                "new_facts": [f"on({b},{to},1)."],
                "remove_facts": remove,
                "code": "",
            }

        if lname.startswith("generate_"):
            obj = lname[len("generate_"):]
            return self._simple_holds(step_name=action_name, fact=f"holds({obj}_ready,1).")
        if lname.startswith("search_"):
            obj = lname[len("search_"):]
            return self._simple_holds(step_name=action_name, fact=f"holds({obj}_found,1).")
        if lname.startswith("filter_"):
            obj = lname[len("filter_"):]
            return {
                "success": True,
                "message": f"Filtered {obj}.",
                "new_facts": [f"holds({obj}_filtered,1).", f"holds(enough_{obj},1)."],
                "remove_facts": [],
                "code": "",
            }
        if lname.startswith("summarize_"):
            obj = lname[len("summarize_"):]
            fact = "holds(summaries_ready,1)." if obj == "papers" else f"holds({obj}_summarized,1)."
            return self._simple_holds(step_name=action_name, fact=fact)
        if lname.startswith("group_"):
            obj = lname[len("group_"):]
            fact = "holds(themes_ready,1)." if obj == "themes" else f"holds({obj}_grouped,1)."
            return self._simple_holds(step_name=action_name, fact=fact)
        if lname.startswith("draft_"):
            return self._simple_holds(step_name=action_name, fact="holds(draft_ready,1).")
        if lname.startswith("revise_"):
            return self._simple_holds(step_name=action_name, fact="holds(review_revised,1).")
        if lname.startswith("validate_"):
            obj = lname[len("validate_"):]
            return self._simple_holds(step_name=action_name, fact=f"holds({obj}_validated,1).")
        if lname.startswith("extract_"):
            obj = lname[len("extract_"):]
            return self._simple_holds(step_name=action_name, fact=f"holds({obj}_extracted,1).")

        fallback_fact = f"done({action_name},1)."
        return self._simple_holds(step_name=action_name, fact=fallback_fact, msg=f"Executed {action_name} with generic fallback.")

    def _simple_holds(self, step_name: str, fact: str, msg: str | None = None) -> Dict[str, Any]:
        return {
            "success": True,
            "message": msg or f"Executed {step_name}.",
            "new_facts": [fact],
            "remove_facts": [],
            "code": "",
        }

    def _explain(self, step: str) -> str:
        if not step:
            return "Mock explainer: no step provided."
        return f"Mock explainer: executing '{step}' based on the current symbolic state and configured mock effects."
