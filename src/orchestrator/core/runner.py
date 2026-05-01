from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, List, Tuple
import json

from orchestrator.core.state import WorldState
from orchestrator.core.planner import run_clingo, parse_plan


class Runner:
    def __init__(
        self,
        domains_root: Path,
        outputs_root: Path,
        dispatcher,
        max_replans: int = 2,
        clingo_timeout_s: int = 30,
    ):
        self.domains_root = domains_root
        self.outputs_root = outputs_root
        self.dispatcher = dispatcher
        self.max_replans = max_replans
        self.clingo_timeout_s = clingo_timeout_s

        self.outputs_root.mkdir(parents=True, exist_ok=True)

    def _domain_files(self, scenario: str) -> Dict[str, Path]:
        d = self.domains_root / scenario
        return {
            "domain": d / "domain.lp",
            "constraints": d / "constraints.lp",
        }

    def _write_dynamic_facts(self, scenario: str, facts_text: str) -> Path:
        tmp = self.outputs_root / f"{scenario}_dynamic_facts.lp"
        tmp.write_text(facts_text, encoding="utf-8")
        return tmp

    def _plan(self, scenario: str, state: WorldState) -> Tuple[List[Any], str, str, int]:
        files = self._domain_files(scenario)
        dynamic = self._write_dynamic_facts(scenario, state.to_facts_lp_reset_time1())

        rc, out, err = run_clingo(
            [files["domain"], dynamic, files["constraints"]],
            timeout_s=self.clingo_timeout_s,
        )
        steps = parse_plan(out)
        return steps, out, err, rc

    def run(self, scenario: str, state: WorldState) -> Dict[str, Any]:
        trace: Dict[str, Any] = {
            "scenario": scenario,
            "replans": 0,
            "steps": [],
            "final_success": False,
            "planning": [],
            "initial_facts": list(state.facts),
        }

        replans_used = 0

        while True:
            steps, stdout, stderr, rc = self._plan(scenario, state)

            trace["planning"].append(
                {
                    "returncode": rc,
                    "stdout": stdout,
                    "stderr": stderr,
                    "num_steps": len(steps),
                    "facts_used": list(state.facts),
                }
            )

            if not steps:
                if ("SATISFIABLE" in stdout) and ("UNSATISFIABLE" not in stdout):
                    trace["final_success"] = True
                    trace["zero_step_plan"] = True
                    break

                trace["final_success"] = False
                trace["failure_reason"] = "No plan found (UNSAT or parse failed)."
                break

            failed = False
            for step in steps:
                obs = self.dispatcher.execute_step(step, state)
                state.step_index += 1

                if getattr(obs, "remove_facts", None):
                    state.remove_facts(obs.remove_facts)
                if getattr(obs, "new_facts", None):
                    state.add_facts(obs.new_facts)

                trace["steps"].append(
                    {
                        "k": state.step_index,
                        "plan_t": step.t,
                        "action": step.action,
                        "success": obs.success,
                        "message": obs.message,
                        "new_facts": getattr(obs, "new_facts", []),
                        "remove_facts": getattr(obs, "remove_facts", []),
                        "facts_after_step": list(state.facts),
                        "data": getattr(obs, "data", {}),
                    }
                )

                if not obs.success:
                    failed = True
                    trace["failed_at_step"] = state.step_index
                    trace["failed_action"] = step.action
                    trace["failure_message"] = obs.message
                    break

            if not failed:
                trace["final_success"] = True
                break

            replans_used += 1
            trace["replans"] = replans_used

            if replans_used > self.max_replans:
                trace["final_success"] = False
                trace["failure_reason"] = "Max replans exceeded."
                break

        out_file = self.outputs_root / f"{scenario}_run.json"
        out_file.write_text(json.dumps(trace, indent=2), encoding="utf-8")
        trace["output_file"] = str(out_file)
        trace["final_facts"] = list(state.facts)
        return trace
