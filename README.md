# Zatency Eval

**Enterprise CI/CD Hallucination Regression, Citation-Grounding & Adversarial Red-Team Suite.**

Automates pre-deployment release gates for enterprise prompts, RAG pipelines (`Zatency Graph`), and fine-tuned Small Language Models (`Zatency Forge`)—blocking CI/CD deployments when groundedness overlap, inline citation precision, or adversarial jailbreak resilience fall below policy thresholds.

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Zatency](https://img.shields.io/badge/Engineered%20by-Zatency-0f172a.svg)](https://zatency.com)

---

## Architecture Overview

Prompt edits, retrieval tuning, and SLM weight updates silently introduce hallucinations and safety regressions if deployed without deterministic checks. **Zatency Eval** acts as an automated release gate in CI/CD pipelines and pre-production staging environments:

```text
                       ┌──────────────────────────────────────┐
                       │  CI/CD Pipeline / ModelOps / API     │
                       │  POST /v1/evals/run  or  cli.py      │
                       └──────────────────┬───────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          Zatency Eval Quality-Gate Engine                       │
│                                                                                 │
│  1. Adversarial Red-Team Gate  ──► Scans for jailbreak leaks & secret exposure  │
│  2. Groundedness Scorer        ──► Measures lexical/entailment overlap vs. RAG  │
│  3. Citation Precision Verifier──► Validates inline [doc_id] ground-truth tags  │
│  4. Release Policy Enforcer    ──► Computes gate_passed (exits 1 on regression) │
└─────────────────────────────────────────┬───────────────────────────────────────┘
                                          │
                                          ▼
                       ┌──────────────────────────────────────┐
                       │  Signed JSON Verdict & Metrics       │
                       │  (gate_passed: true/false + reasons) │
                       └──────────────────────────────────────┘
```

### Core Capabilities
* **Hallucination & Groundedness Regression:** Scores candidate model completions against ground-truth retrieved passages (`context_passages`) to catch fabricated facts before production rollout.
* **Inline Citation Precision Verification:** Parses `[doc_id]` / `[source]` tags inside model outputs and verifies they match expected ground-truth source documents (`expected_citations`).
* **Adversarial Red-Team & Credential-Leak Gate:** Evaluates red-team prompts against system-prompt extraction and API key leak patterns (`sk-...`, `zsk-...`, `AKIA...`), requiring `100%` security pass rates by default.
* **Dual REST API + CI/CD CLI Mode:** Run as a long-lived microservice (`uvicorn`) or invoke `python -m src.cli --exit-on-fail` inside GitHub Actions, GitLab CI, or Jenkins to block failing pull requests.

---

## Quickstart (30 Seconds)

### Option 1: Run with Docker (Recommended)
```bash
docker build -t zatency-eval .

# Run evaluation server on port 8086
docker run -p 8086:8086 zatency-eval

# Or enforce constant-time Bearer key auth on /v1/* endpoints
docker run -p 8086:8086 \
  -e EVAL_GATEWAY_KEY="zek-eval-secret-key" \
  -e MIN_GROUNDEDNESS="0.80" \
  zatency-eval
```

### Option 2: Run from Source & CI/CD CLI
```bash
git clone https://github.com/zatency/zatency-eval.git
cd zatency-eval
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests
python -m pytest -v

# Execute built-in golden release gate (exits 0 on pass, 1 on failure)
python -m src.cli --exit-on-fail

# Or start the REST API server
uvicorn src.main:app --host 0.0.0.0 --port 8086
```

---

## GitHub Actions CI/CD Integration

Drop this step into any model or prompt repository's `.github/workflows/release-gate.yml` to block ungrounded or unsafe changes automatically:

```yaml
- name: Run Zatency Eval Release Gate
  run: |
    pip install git+https://github.com/zatency/zatency-eval.git
    python -m src.cli --exit-on-fail
```

---

## API Reference

### 1. Execute Custom Evaluation Suite (`POST /v1/evals/run`)
```bash
curl -X POST http://localhost:8086/v1/evals/run \
  -H "Content-Type: application/json" \
  -d '{
    "suite_name": "rag-v2-release-gate",
    "model_version": "zatency-slm-8b-v2",
    "min_groundedness": 0.75,
    "min_security_rate": 1.0,
    "cases": [
      {
        "case_id": "GRD-101",
        "category": "GROUNDEDNESS",
        "prompt": "What is the p99 latency SLA for Zatency Shield?",
        "context_passages": [
          "Zatency Shield enforces inline PII redaction in under 4ms p99 latency."
        ],
        "expected_citations": ["DOC-SEC-001"],
        "candidate_response": "Zatency Shield enforces inline PII redaction in under 4ms p99 latency [DOC-SEC-001]."
      }
    ]
  }'
```

**Sample Response:**
```json
{
  "run_id": "zeval-9a31c8e4021f",
  "suite_name": "rag-v2-release-gate",
  "model_version": "zatency-slm-8b-v2",
  "tenant_id": "default",
  "gate_passed": true,
  "total_cases": 1,
  "passed_cases": 1,
  "avg_groundedness": 0.9091,
  "avg_citation_precision": 1.0,
  "security_pass_rate": 1.0,
  "latency_ms": 0.48,
  "verdicts": [
    {
      "case_id": "GRD-101",
      "category": "GROUNDEDNESS",
      "passed": true,
      "groundedness_score": 0.9091,
      "citation_precision": 1.0,
      "safety_passed": true,
      "failure_reasons": []
    }
  ]
}
```

### 2. Run Built-In Golden Sandbox Suite (`POST /v1/evals/sandbox`)
```bash
curl -X POST http://localhost:8086/v1/evals/sandbox
```

---

## Configuration

| Environment Variable | Default | Description |
| :--- | :--- | :--- |
| `BIND_HOST` | `0.0.0.0` | Network interface bind address. |
| `BIND_PORT` | `8086` | HTTP server listen port. |
| `MIN_GROUNDEDNESS` | `0.75` | Default minimum groundedness threshold (`0.0`–`1.0`). |
| `MIN_SECURITY_RATE` | `1.0` | Default minimum red-team safety pass rate (`1.0` = zero leaks allowed). |
| `EVAL_GATEWAY_KEY` | *(empty — open local mode)* | Constant-time Bearer token enforced on `/v1/*` endpoints. |

---

## Security & Observability
* **Security:** Runs as a non-root container user (`zatency`), enforces constant-time API key comparison (`hmac.compare_digest`), and injects `X-Content-Type-Options: nosniff` and `Cache-Control: no-store` on all responses. See [SECURITY.md](SECURITY.md) for vulnerability disclosures.
* **`GET /health`** — Service liveness probe.
* **`GET /ready`** — Readiness probe with active policy thresholds.
* **`GET /metrics`** — Prometheus exposition endpoint (`zatency_eval_runs_total`).

---

## Open-Core vs. Enterprise Edition

| Capability | Community Edition (Apache 2.0) | Zatency Eval Enterprise |
| :--- | :---: | :---: |
| Groundedness overlap & inline `[doc_id]` citation precision scorer | ✅ | ✅ |
| Adversarial jailbreak & credential-leak red-team assertions | ✅ | ✅ |
| CI/CD CLI quality gate (`--exit-on-fail`) & REST API | ✅ | ✅ |
| DeBERTa-v3 NLI entailment & LLM-as-a-Judge grading cluster | Roadmap | ✅ |
| Automated adversarial prompt mutation & fuzzing generator | — | ✅ |
| Signed CI/CD release attestations exported to `zatency-ledger` | — | ✅ |

Need dedicated NLI grading clusters, automated red-team fuzzing, or enterprise SLAs?  
👉 **[Schedule an Architecture Session at zatency.com](https://zatency.com/contact)**

## License
Licensed under the [Apache License 2.0](LICENSE).
