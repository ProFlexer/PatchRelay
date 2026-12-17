# PatchRelay — Factory design and evidence

## Purpose

PatchRelay investigates how an independently reviewed multi-agent workflow can turn software deployment inventory and advisory metadata into a safe, executable-looking patch schedule. The current implementation is a **simulation-only prototype**. It does not execute upgrades, modify servers, or claim completion of any official hackathon stage.

## Architecture of the prototype

| Role | Responsibilities | Handoff |
|---|---|---|
| PatchPlanner | Match inventory versions to advisories, rank candidates, fit work to available slots, recheck final approval | PLAN → PatchBuilder |
| PatchBuilder | Validate the plan and prepare an upgrade runbook with backup, health check, and rollback steps | IMPLEMENTED → PatchReviewer |
| PatchReviewer | Independently compare the implementation against original input and audit expected versions, time slots, coverage and rollback | REWORK → PatchBuilder if rejected; REVIEWED → PatchPlanner otherwise |

The planned live integration uses three distinct BAND identities, the Python BAND SDK 9.3.1, and its LangGraph adapter. The SDK message tool sends JSON packets with explicit recipient mentions. Platform sender IDs, expected message types, job IDs and bounded revision counts keep the workflow scoped to an approved route. The configured model is Qwen2.5 through an OpenAI-compatible Ollama endpoint, which may be replaced with another compatible model.

The offline workflow calls the same transition functions using deterministic local delivery. It is not a real BAND room, and no model inference takes place in this mode.

## Local verification and rejection example

Run from the prototype directory:

```bash
python patchrelay.py demo --repair
python -m unittest -v
```

The example intentionally returns the old version 1.0.0 for deployment D1 instead of the required 1.0.1. The reviewer rejects revision 0 with two audit errors, requests rework, and verifies revision 1. The final gate returns APPROVED_SIMULATION. The final schedule includes two 25-minute critical jobs and one 20-minute high-severity job; a 15-minute medium-severity job is deferred.

Evidence: prototype/demo_output.txt and prototype/test_results.txt. Ten tests passed, including an integration-shaped test with the real BAND SDK formatter and mocked network delivery.

## Time and model spend

| Measure | Observed value |
|---|---|
| Local repair workflow, median across 50 in-process runs | 0.45 ms |
| Automated test suite, previously recorded | 0.031 s |
| External model API cost of measured offline runs | USD 0.00 (no model calls) |
| Prototype authoring time and development model spend | Not tracked |
| Authenticated BAND run wall time, token usage, and model spend | Not available; live run pending |

The benchmark excludes setup, development, BAND messaging and model inference. See usage.json.

## Proposed autonomous coding factory for the official challenge

The generic mandates/ files describe three coding-agent seats: planner, implementer and verifier. They are deliberately independent of the PatchRelay domain or of any official test case. They are a proposed configuration for BAND Desktop, not evidence that these coding agents have already built an official challenge app.

1. Read the official published stage specification and acceptance procedure.
2. Connect three real coding seats in a BAND Desktop room; give each seat its corresponding generic mandate and project workspace access.
3. Dispatch the published specification once to the planner. Let agents delegate, implement, independently verify and repair without human steering within the evaluated run.
4. Save the actual stage output produced by the agents. Preserve the genuine room export and record actual time, tokens and model cost.
5. Record the room and actual application working. Do not substitute prototype simulation logs or mock footage for live evidence.

## Official stage status

Official Stage 1 completion is **not claimed**. The official stage task and tests have not been independently obtained or run. This repository draft leaves official stage directories and room.json absent until an authentic run produces them.

Submission references:
- https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon
- https://luma.com/4fw5le2e
