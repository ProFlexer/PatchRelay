# PatchRelay

**AI-assisted patch planning, simulation and independent verification through BAND.**

PatchRelay converts a deployment inventory, software advisories and maintenance windows into a risk-prioritized upgrade plan. Three independently registered agents exchange structured messages in a BAND room. They do not execute production commands or change real systems.

## Architecture

| Agent | Responsibilities | BAND handoff |
|---|---|---|
| PatchPlanner | Matches exact affected versions, asks the model to rank candidates, enforces severity and exposure priority, allocates maintenance windows | PLAN to PatchBuilder |
| PatchBuilder | Checks the plan, generates smoke-test suggestions and builds a simulated upgrade and rollback runbook | IMPLEMENTED to PatchReviewer |
| PatchReviewer | Recomputes schedule and checks coverage, timing, versions and rollback; asks the model for qualitative operational observations | REWORK to PatchBuilder on rejection, REVIEWED to PatchPlanner otherwise |
| PatchPlanner (final gate) | Rechecks the audit and reports the final approval or block to the requesting user | FINAL |

The three agents have separate BAND IDs, API keys, runtime instances and per-room graph state. The live path delegates through BAND's `band_send_message` room tool with a structured `mentions` array. BAND's WebSocket routing triggers only the intended agent; there is no local inter-agent task queue in live mode. Each message contains the full relevant scenario and artifacts, because unmentioned agents do not receive earlier messages.

```mermaid
flowchart LR
    H[Human] -->|START| P[PatchPlanner]
    P -->|PLAN| B[PatchBuilder]
    B -->|IMPLEMENTED| R[PatchReviewer]
    R -->|REWORK: rejected| B
    R -->|REVIEWED| P
    P -->|FINAL| H
```

## Quick demo — no account, dependencies or model needed

Requires Python 3.11+.

```bash
python patchrelay.py demo
python patchrelay.py demo --repair
python -m unittest -v
```

The offline demo is explicitly a deterministic local simulation, **not** proof of a real BAND session or model inference. It exercises the same role logic using mock message delivery. See `demo_output.txt` for the generated correction scenario.

## Live BAND setup

1. Install Python 3.11+ and open a terminal in the extracted project directory.
2. Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Register at [app.band.ai](https://app.band.ai). Under **Agents**, choose **Connect remote agent** three times. Create the following exact, unique display names (descriptions must be at least 10 characters):
   - **PatchPlanner** — Prioritizes software updates and allocates maintenance windows.
   - **PatchBuilder** — Builds and simulates safe patch runbooks with rollback steps.
   - **PatchReviewer** — Independently verifies version changes and scheduling safety.
4. Save each distinct agent ID and API key. Copy `agent_config.example.yaml` to `agent_config.yaml` and replace all six placeholders with the actual BAND credentials. Do not upload this file or share the keys.

### Model configuration (choose one)

**Local model (default, no model API key):**

Install and start [Ollama](https://ollama.com/download) on your computer. Download Qwen2.5 7B:

```bash
ollama pull qwen2.5:7b
```

If Ollama is not already running, run `ollama serve` in a separate terminal. The model endpoint is `http://localhost:11434/v1`. Copy `.env.example` to `.env` (defaults already work without that file). The 7B model is approximately 4.7 GB; for a less powerful computer change `LLM_MODEL=qwen2.5:3b` and first run `ollama pull qwen2.5:3b`.

**Remote OpenAI-compatible API:**

Copy `.env.example` to `.env` and set:

```dotenv
LLM_BASE_URL=https://YOUR_PROVIDER/v1
LLM_MODEL=YOUR_MODEL_ID
LLM_API_KEY=YOUR_MODEL_API_KEY
```

Use the provider's actual endpoint, model identifier and key. Each role can use a different model through `PLANNER_MODEL`, `BUILDER_MODEL`, and `REVIEWER_MODEL`. We expect a text chat-completions model able to produce JSON. No paid model key is required when using Ollama.

5. Start three independent BAND agent connections in a single process:

```bash
python patchrelay.py band all
```

Or run these commands in **three separate terminals**, from the same directory:

```bash
python patchrelay.py band planner
python patchrelay.py band builder
python patchrelay.py band reviewer
```

Do not launch both options simultaneously. Leave the processes running.
6. In BAND Chats, create a room and add all three agents in Participants. In the message compose field, select **PatchPlanner** from the @mention list and type `START`:

```text
@PatchPlanner START
```

To demonstrate audit rejection and repair, send:

```text
@PatchPlanner START REPAIR
```

Mention only the planner. Let the agents independently hand off the work; do not manually relay their messages. The `@mention` display syntax can differ by account; select the registered agent from BAND's autocomplete. The code uses the registered BAND IDs for agent-to-agent delivery, so display names are only for your convenience.

Expected correction trace: PLAN → IMPLEMENTED → REWORK (REJECTED) → IMPLEMENTED → REVIEWED → FINAL. The planner reports APPROVED_SIMULATION only after the reviewer has approved and its own checks pass. One correction round maximum prevents an endless loop.

The `--no-llm` flag is for diagnosing BAND connectivity only. Do not use that mode as evidence of model inference.

## Demo dataset and metrics

All packages, advisories and deployment entries are synthetic. Five deployments are scanned. Four match an advisory; one is already at an unaffected version. The two maintenance slots total 70 minutes. Three upgrades use all 70 minutes, and one 15-minute medium-severity upgrade is deferred. Both critical deployments are scheduled before the high-severity deployment. In the repair demo, an intentionally stale target is rejected, fixed, and independently reviewed.

## Limits

- This is a safe proof of concept: no actual server changes, CVE fetching, package installation, secrets or production scanning.
- Version matching is exact, not universal semantic-version range matching. First-fit scheduling is deterministic, not a globally optimal solver. Advisory IDs, constraints and durations are demonstration data.
- The model supplies prioritization inside risk ties, smoke-test suggestions and review observations; deterministic checks control final acceptance. The model cannot overrule severity, capacity, version or rollback gates.
- The live SDK wiring follows official BAND documentation and is tested locally against SDK 9.3.1 with mocked delivery. A real authenticated BAND and model run must be completed with your own credentials before claiming a live demonstration.
- Use a private room with trusted participants. BAND sender IDs identify the expected peer for each handoff, but restart/replay protection is not production-grade. Never supply real credentials or sensitive inventory as scenario data.

## Source files

- `patchrelay.py` — live connection, model client, distinct agent roles, protocol, deterministic checks and offline demo
- `scenario.json` — synthetic deployment scans, advisories and available windows
- `test_patchrelay.py` — automated unit and workflow tests
- `test_sdk_graph.py` — graph integration test with real SDK formatter and mocked network
- `test_results.txt` — actual test results (10 passed)
- `START_RU.md` — Russian quickstart
- `requirements.txt` — Python packages
- `agent_config.example.yaml`, `.env.example`, `.gitignore` — safe credential templates
- `demo_output.txt` — actual offline test trace
- `submission.txt` — ready-to-paste project fields
- `cover.png` — optional project illustration

## References

- BAND quickstart: https://docs.band.ai/quickstart
- BAND LangGraph adapter: https://docs.band.ai/connect/langgraph
- BAND routing: https://docs.band.ai/features/routing-mentions
- Hackathon: https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon
- Qwen model: https://ollama.com/library/qwen2.5
