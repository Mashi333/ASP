from __future__ import annotations
import json, re, traceback
from orchestrator.types import Observation


def _extract_json(text: str):
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if m:
        text = m.group(1)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m2 = re.search(r"(\{.*\})", text, flags=re.DOTALL)
        if m2:
            return json.loads(m2.group(1))
        raise


def _restricted_exec(code: str):
    allowed = {"print": print, "len": len, "range": range, "min": min, "max": max, "sum": sum}
    g = {"__builtins__": allowed}
    l = {}
    exec(code, g, l)
    res = l.get("result")
    if isinstance(res, dict):
        return res
    return {"success": True, "message": "Executed (no result).", "new_facts": [], "remove_facts": []}


class CoderAgent:
    def __init__(self, llm):
        self.llm = llm

    def execute(self, step: str, state) -> Observation:
        effects_json = json.dumps(state.metadata.get("mock_effects", {}), indent=2, sort_keys=True)
        prompt = f"""You are CoderAgent. Do not plan. Return STRICT JSON with keys: success, message, code, new_facts, remove_facts.
Step: {step}
State: {str(state.facts)[:3000]}
MOCK_EFFECTS_JSON:
{effects_json}
"""
        try:
            raw = self.llm.complete(prompt)
            payload = _extract_json(raw)
            code = str(payload.get("code", "")).strip()
            msg = str(payload.get("message", "")).strip()
            res = {
                "success": bool(payload.get("success", True)),
                "message": msg,
                "new_facts": payload.get("new_facts", []),
                "remove_facts": payload.get("remove_facts", []),
            }
            if code:
                res = _restricted_exec(code)
            return Observation(
                bool(res.get("success", True)),
                str(res.get("message", msg or "Executed.")),
                list(res.get("new_facts", [])) if isinstance(res.get("new_facts", []), list) else [],
                list(res.get("remove_facts", [])) if isinstance(res.get("remove_facts", []), list) else [],
                {"llm_raw": raw, "parsed": payload},
            )
        except Exception as e:
            return Observation(False, f"CoderAgent error: {e}", [], [], {"traceback": traceback.format_exc()})
