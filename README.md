# PatchRelay — submission draft

A multi-agent prototype for risk-based software update scheduling, simulated runbook generation and independent review. This repository package is preparatory, not proof of an official Dark Factory Hackathon stage.

## Files
- FACTORY.md — architecture, local evidence, cost limits and official workflow plan
- mandates/ — reusable generic BAND Desktop coding agent mandates
- usage.json — measured offline prototype usage; live metrics explicitly absent
- prototype/ — original prototype code, sample data, tests and instructions

## Run the prototype

```bash
cd prototype
python patchrelay.py demo --repair
python -m unittest -v
```

For the independent BAND SDK integration test install the dependencies first: `python -m pip install -r requirements.txt`.

See prototype/README.md for the planned live custom-agent setup. Never publish API keys, real production inventory, .env, or agent_config.yaml.

## Required official evidence still to collect

The challenge expects an autonomous coding-agent run. Before submission, follow the published official task, run the three generic coding agents in BAND Desktop, and preserve the genuine room.json export, measured usage, and actual stage-1/ output produced by that run. Add further stage folders only when completed. Publish the final repo and the real BAND-room video; do not upload this draft as a completed official result.

The draft excludes room.json and official stage folders rather than fabricating them.
