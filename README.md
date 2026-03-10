# Daily App Builder — 2026-03-10 — Issue Triage Radar

## Trend / why now
This app is inspired by a current trend in **“repository intelligence”** and AI-assisted open source maintenance: multiple outlets are discussing AI features for **duplicate issue detection and automated labeling**, and recent reporting highlights growing interest in GitHub alternatives and new repo tooling.

## Problem
Maintainers (or small teams) drown in issues: duplicates, vague reports, missing details, and inconsistent labels.

## Solution
**Issue Triage Radar** is a tiny local web app that:
1) finds likely duplicate issues using TF‑IDF + cosine similarity,
2) suggests basic labels from keywords,
3) outputs a clean JSON report you can paste into maintainer workflows.

No external AI API required.

## Core features
- **Duplicate suggestions**: ranks similar issue pairs above a threshold.
- **Label suggestions**: lightweight keyword rules (bug/docs/feature/question/security/perf).
- **Upload + report**: upload a JSON file of issues, view results in-browser, download JSON.

## Scope cuts (not building)
- No GitHub write-backs (no auto-commenting/labeling).
- No embeddings/LLM calls (stays offline and fast).
- No auth/users/database.

---

## Input format
Upload a JSON file shaped like either:

### Option A: array
```json
[
  {"id": 1, "title": "Bug: crash on launch", "body": "Steps..."},
  {"id": 2, "title": "App crashes at startup", "body": "On macOS..."}
]
```

### Option B: object with `issues`
```json
{"issues": [{"id": "#123", "title": "...", "body": "..."}]}
```

Fields used: `id` (optional), `title`, `body`.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn issue_triage.app:app --reload
```
Then open: http://127.0.0.1:8000

## Test
```bash
pytest -q
```

## Lint
```bash
ruff check .
```

---

## Sources (trend signals)
- Reuters reporting on OpenAI developing a GitHub alternative (2026‑03‑03): https://www.reuters.com/business/openai-is-developing-alternative-microsofts-github-information-reports-2026-03-03/
- InfoQ on GitHub + AI in open source, incl. duplicate issue detection / auto labeling: https://www.infoq.com/news/2026/03/github-ai-2026/
- Product Hunt category activity for AI agents/dev tools (recency/launch volume): https://www.producthunt.com/categories/ai-agents
