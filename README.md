# Generic ASP + Mock-Agent Orchestrator with Mid-course Correction

This version keeps the same project structure as the original one, but expands the orchestrator so you can:

- select any domain folder under `domains/`
- paste a new `domain.lp` and `constraints.lp` into the Streamlit boxes
- save that scenario into the same `domains/<scenario>/` structure
- run it with the same Python orchestrator loop
- optionally define `mock_effects.json` so the mock agent returns meaningful state updates

## What changed

- Scenario discovery is automatic.
- The UI can edit and save domain files.
- The mock agent now supports:
  - exact action-to-effect mappings via JSON
  - heuristic handling for common action names
  - `remove_facts` as well as `new_facts`
- Runner traces now include `facts_after_step` and `final_facts`.

## Run

1. Install clingo (5.8+)
2. `pip install -r requirements.txt`
3. `PYTHONPATH=src streamlit run src/orchestrator/ui/streamlit_app.py`

### Llama 3.2 3B backend

The UI now supports a Llama backend. You can keep the MockLLM or switch to Llama.

Notes:

- Default model id: `meta-llama/Llama-3.2-3B-Instruct`
- You may need a Hugging Face token with access to the model.
- You can also use a local model path.

## Recommended scenario folder contents

- `domain.lp`
- `constraints.lp`
- `facts.lp`
- `mock_effects.json` (optional but recommended)

## Failure simulation

To force a mock failure, add one of these facts to the initial state:

- `fail(action_name,1).`
- `blocked(action_name,1).`

For example:

- `fail(search_papers,1).`
- `blocked(move(a,b),1).`
