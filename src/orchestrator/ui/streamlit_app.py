import json
from pathlib import Path

import streamlit as st

from orchestrator.core.state import WorldState
from orchestrator.core.dispatcher import Dispatcher
from orchestrator.core.runner import Runner
from orchestrator.agents.mock_llm import MockLLM
from orchestrator.agents.llama_llm import LlamaLLM
from orchestrator.agents.coder_agent import CoderAgent
from orchestrator.agents.explainer_agent import ExplainerAgent
from orchestrator.agents.critic_agent import CriticAgent

BASE_DIR = Path(__file__).resolve().parents[3]
DOMAINS_ROOT = BASE_DIR / "domains"
OUTPUTS_ROOT = BASE_DIR / "outputs"


def discover_scenarios() -> list[str]:
    scenarios = []
    if DOMAINS_ROOT.exists():
        for child in sorted(DOMAINS_ROOT.iterdir()):
            if child.is_dir() and (child / "domain.lp").exists() and (child / "constraints.lp").exists():
                scenarios.append(child.name)
    return scenarios


def read_text(path: Path, default: str = "") -> str:
    return path.read_text(encoding="utf-8") if path.exists() else default


def load_scenario_files(name: str):
    scenario_dir = DOMAINS_ROOT / name
    return {
        "domain": read_text(scenario_dir / "domain.lp", "% domain here\n"),
        "constraints": read_text(scenario_dir / "constraints.lp", "% constraints here\n"),
        "facts": read_text(scenario_dir / "facts.lp", ""),
        "mock_effects": read_text(scenario_dir / "mock_effects.json", '{\n  "exact": {}\n}\n'),
    }


def save_scenario(name: str, domain_text: str, constraints_text: str, facts_text: str, effects_text: str):
    scenario_dir = DOMAINS_ROOT / name
    scenario_dir.mkdir(parents=True, exist_ok=True)
    (scenario_dir / "domain.lp").write_text(domain_text, encoding="utf-8")
    (scenario_dir / "constraints.lp").write_text(constraints_text, encoding="utf-8")
    (scenario_dir / "facts.lp").write_text(facts_text, encoding="utf-8")
    (scenario_dir / "mock_effects.json").write_text(effects_text, encoding="utf-8")


st.set_page_config(page_title="ASP+LLM Orchestrator (Generic)", layout="wide")
st.title("ASP Planner + Mock Agent Orchestrator — Generic Domain Runner")
st.caption(
    "You can select an existing domain or paste a new one into the boxes below. "
    "The same Python orchestrator loop is reused for any scenario."
)

st.subheader("LLM backend")
llm_backend = st.selectbox("Backend", ["mock", "llama-3.2-3b"], index=0)
llama_model_id = st.text_input(
    "Llama model id or local path",
    value="meta-llama/Llama-3.2-3B-Instruct",
    help="Requires access to the model on Hugging Face or a local model path.",
)
llama_device = st.text_input("Device", value="auto", help="Examples: auto, cpu, cuda, cuda:0")
llama_max_tokens = st.number_input("Max new tokens", min_value=1, max_value=2048, value=256, step=1)
llama_temperature = st.number_input("Temperature", min_value=0.0, max_value=2.0, value=0.2, step=0.05)

scenarios = discover_scenarios()
default_index = scenarios.index("demo_blocks_world") if "demo_blocks_world" in scenarios else 0
selected = st.selectbox("Load scenario", scenarios if scenarios else ["demo_blocks_world"], index=default_index if scenarios else 0)
loaded = load_scenario_files(selected) if scenarios else {
    "domain": "",
    "constraints": "",
    "facts": "",
    "mock_effects": '{\n  "exact": {}\n}\n',
}

scenario_name = st.text_input("Scenario name to run/save", value=selected)
col1, col2 = st.columns(2)
with col1:
    domain_text = st.text_area("domain.lp", loaded["domain"], height=360)
    facts_text = st.text_area("Initial facts (facts.lp or pasted facts)", loaded["facts"], height=140)
with col2:
    constraints_text = st.text_area("constraints.lp", loaded["constraints"], height=360)
    effects_text = st.text_area(
        "mock_effects.json (optional exact action->effects mapping)",
        loaded["mock_effects"],
        height=140,
        help='Example: {"exact": {"generate_keywords": {"new_facts": ["holds(keywords_ready,1)."]}}}',
    )

save_only = st.button("Save scenario files")
run_now = st.button("Run scenario")

if save_only or run_now:
    try:
        json.loads(effects_text or '{"exact": {}}')
        save_scenario(scenario_name, domain_text, constraints_text, facts_text, effects_text)
        st.success(f"Saved scenario '{scenario_name}' under domains/{scenario_name}.")
    except Exception as e:
        st.error(f"Could not save scenario: {e}")
        st.stop()

if run_now:
    try:
        mock_effects = json.loads(effects_text or '{"exact": {}}')
    except Exception as e:
        st.error(f"mock_effects.json is not valid JSON: {e}")
        st.stop()

    ws = WorldState(
        facts=[ln.strip() for ln in facts_text.splitlines() if ln.strip() and not ln.strip().startswith('%')],
        metadata={"mock_effects": mock_effects},
    )
    if llm_backend == "llama-3.2-3b":
        llm = LlamaLLM(
            model_id=llama_model_id,
            device=llama_device,
            max_new_tokens=int(llama_max_tokens),
            temperature=float(llama_temperature),
        )
    else:
        llm = MockLLM()
    dispatcher = Dispatcher(CoderAgent(llm), ExplainerAgent(llm), CriticAgent())
    runner = Runner(DOMAINS_ROOT, OUTPUTS_ROOT, dispatcher, max_replans=3)
    trace = runner.run(scenario_name, ws)
    st.success(f"Finished. Success={trace['final_success']}. JSON trace: {trace['output_file']}")
    st.json(trace)
