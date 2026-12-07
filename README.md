# PavePilot — Evidence-first inspection assistant

A lightweight, AI-assisted portfolio prototype inspired by roadway maintenance and data science. It turns fictional pavement inspection records into an explainable work queue and retrieves supporting evidence for natural-language questions.

## Run locally

Requirements: Python 3.10+; no packages, API keys or internet required.

```bash
python3 server.py
```

Open http://127.0.0.1:8000 in your browser.

Try:
- Which roads are highest priority?
- Find standing water
- Show P-103
- Dataset summary
- Mars telescope (demonstrates abstention when there is no evidence)

## Architecture

```
Browser dashboard
        |
   POST /api/ask
        |
 Python tool router
   |       |       |       |
 Lookup  TF-IDF  Queue   Summary
   |       |       |       |
      Synthetic JSON records
        |
 Answer + tool name + source records
```

The router chooses one of four deterministic tools. Retrieval tokenizes documents and queries, weights words with TF-IDF and ranks the records using cosine similarity. The answer contains verbatim evidence from the demo records, not fabricated observations. This is a retrieval-based assistant, **not an LLM-powered agent**. The priority score is a deliberately simple prototype calculation, not a validated civil engineering standard.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The test suite checks lookup, retrieval, ranking, dataset summaries, unknown queries, input validation, edge cases, and the HTTP API. A GitHub Actions workflow is included for repeatable tests when pushed to GitHub.

## API

| Method | Endpoint | Result |
|---|---|---|
| GET | /health | Service health |
| GET | /api/inspections | Records and open priority queue |
| POST | /api/ask | JSON answer, selected tool, sources |

```bash
curl -X POST http://127.0.0.1:8000/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Find standing water"}'
```

## Container deployment (optional)

```bash
docker build -t pavepilot .
docker run --rm -p 127.0.0.1:8000:8000 pavepilot
```

The container runs as a non-root user. The included Dockerfile is a starting point for deployment to a container service. No AWS deployment is included or claimed. The local development server is not production hardened; before public deployment, add a production server, TLS, rate limits, monitoring and appropriate access controls.

## Data and scoring

All eight inspection records are fictional. Condition is 1 (worst) to 5 (best); traffic is 1 (low) to 5 (high). The demonstration priority score is `3 * (6 - condition) + 2 * traffic`. Closed records are excluded from the queue. Scores are only illustrative; do not use for actual maintenance or safety decisions.

## Make this your own

This starter project was generated with AI assistance. Before presenting it as portfolio work, run the tests and review the source. Make meaningful improvements yourself and describe those contributions accurately.

Suggested improvements:
1. Add fictional inspection rows for a new defect type and verify retrieval results.
2. Add a filter for road or defect type in the frontend.
3. Add a test checking that closed records are never ranked.
4. Explain why the priority weights were chosen, or implement configurable weights and tests.
5. Optionally add an LLM-based query interpretation layer and compare its results against the deterministic baseline.

Record your own changes in a Git commit and document the changes in this README. Do not upload confidential employer data, real inspection reports, or API keys.

## Design limitations

Keyword retrieval does not reliably handle synonyms or complex questions; tool routing is rule-based. The prototype uses a small synthetic dataset, so it has no real-world validation. The app does not predict pavement failure, make engineering decisions, or connect to a live cloud service.
