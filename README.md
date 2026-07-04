# codedemo_v2

Fresh MVP for simulating construction tendering with company-level internal member agents.

The project follows `docs/v2_design_spec.md`.

## Run

This project uses an isolated `uv` virtual environment:

```bash
uv venv .venv
uv pip install -e . --group dev
```

Use the venv Python for development:

```bash
.venv/bin/python main.py --mode mock
```

Optional user-provided rough project idea:

```bash
.venv/bin/python main.py --mode mock --project-idea "Build a transit-adjacent public complex in Macau"
```

LLM mode uses this project's own `.env`:

```bash
.venv/bin/python main.py --mode llm --profile smoke
```

Supported LLM env variables:

```text
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=...
DEEPSEEK_MODEL=deepseek-v4-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

Use `--profile smoke` for real LLM prompt tuning. Use `--profile full` for the larger prototype flow after prompts are stable.
Progress logs are printed by default. Set `CODEDEMO_PROGRESS=0` to hide them.
LLM calls are async with a default concurrency limit of 3. Set `CODEDEMO_LLM_CONCURRENCY=2` or another value if the API gateway limits parallel requests.
Set `CODEDEMO_LLM_MIN_INTERVAL=2` or higher if the gateway rejects rapid consecutive requests.

To tune one prompt without running the whole workflow:

```bash
.venv/bin/python tools/debug_prompt.py owner-evaluation
.venv/bin/python tools/debug_prompt.py company-bid-document
```

## Outputs

Each run writes:

```text
result/run_<timestamp>/
  companies.json
  company_agent_rosters.json
  tender_process_log.json
  agent_discussion_history.json
  agent_discussion_history.md
  bid_documents.json
  opening_record.json
  evaluation_report.json
  simulated_award_result.json
  project_execution_log.json
  final_report.md
```

## Current MVP Scope

Implemented:

- rough project idea from user input or generator agent
- company generation for owner, designer, supplier, contractor, supervisor
- member-agent roster generation
- owner requirement refinement
- design/supplier/contractor/supervision packages
- staged multi-round agent discussion
- bid/no-bid/consortium bid decision
- consortium bid support
- bid document generation
- opening record
- owner-side evaluation
- package-level simulated award result
- no-award result when a package receives no valid bids
- project execution placeholder

Not implemented in MVP:

- project execution simulation
- database integration
- frontend UI
- real-world benchmark comparison
- complex LLM failure recovery

## Verification

Run the mock simulation:

```bash
.venv/bin/python main.py --mode mock --profile smoke
```

Run tests:

```bash
.venv/bin/python -m pytest tests/test_mvp_outputs.py
```

The test checks required output files, non-empty discussion history, package awards, and consortium output.
