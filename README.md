# zatency-eval — Enterprise CI/CD Hallucination Regression & Red-Team Release Gate

**Automated Pre-Deployment Quality Gates for Groundedness Overlap, Inline `[doc_id]` Citation Precision, Adversarial Jailbreak Resilience, and Credential-Leak Prevention Across Prompts, RAG Pipelines, and Fine-Tuned SLMs.**

[![Zatency Platform](https://img.shields.io/badge/Zatency-Platform_v4.2-0F172A?style=flat-square&logo=googlechrome&logoColor=white)](https://zatency.com)
[![Port](https://img.shields.io/badge/Default_Port-8086-2563EB?style=flat-square&logo=fastapi&logoColor=white)](#api-reference)
[![License](https://img.shields.io/badge/License-Apache_2.0-22C55E?style=flat-square&logo=apache&logoColor=white)](https://www.apache.org/licenses/LICENSE-2.0)
[![CI/CD Gate](https://img.shields.io/badge/CI_CD-Release_Gate_CLI-7C3AED?style=flat-square&logo=githubactions&logoColor=white)](#github-actions-cicd-integration)
[![Python](https://img.shields.io/badge/Python-3.11_plus-3776AB?style=flat-square&logo=python&logoColor=white)](#quickstart)

---

## Sections
- [Overview](#overview)
- [Execution Lifecycle & Architecture](#execution-lifecycle--architecture)
- [Core Capabilities](#core-capabilities)
- [Quality-Gate & Safety Benchmarks](#quality-gate--safety-benchmarks)
- [Quickstart](#quickstart)
- [GitHub Actions CI/CD Integration](#github-actions-cicd-integration)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Security & Observability](#security--observability)
- [Open-Core vs. Enterprise Edition](#open-core-vs-enterprise-edition)
- [Ecosystem Integration](#ecosystem-integration)

---

## Overview

**`zatency-eval`** is the continuous evaluation, hallucination regression, and adversarial red-team release gate of the **[Zatency Platform](https://github.com/zatency)**. Prompt edits, retrieval chunking updates in **[`zatency-graph`](https://github.com/zatency/zatency-graph)** (`:8081`), and QLoRA weight fine-tuning in **[`zatency-forge`](https://github.com/zatency/zatency-forge)** (`:8087`) silently introduce factual fabrications and jailbreak regressions if promoted without deterministic verification.

Engineered for **single-tenant private VPCs (AWS, Microsoft Azure, Google Cloud)** and **physically air-gapped CI/CD runners**, `zatency-eval` executes both as a REST microservice (`:8086`) and a zero-dependency CLI (`python -m src.cli --exit-on-fail`)—blocking `STAGING` to `PRODUCTION` promotions whenever groundedness, citation precision, or red-team safety falls below enterprise policy thresholds.

---

## Execution Lifecycle & Architecture

`zatency-eval` runs on default port **`:8086`** (or inline inside CI/CD pipelines), scoring candidate model responses against golden ground-truth passages and adversarial probes before sealing signed promotion receipts into `zatency-ledger` (`:8085`):

```mermaid
sequenceDiagram
    autonumber
    participant CI as GitHub Actions / zatency-forge (:8087)
    participant Eval as zatency-eval (:8086)
    participant Target as Staging Graph / Shield / SLM
    participant Ledger as zatency-ledger (:8085)

    CI->>+Eval: POST /v1/evals/run or CLI (--exit-on-fail)
    Eval->>Eval: Constant-time auth (zek-...) & load golden + red-team suite
    loop Every Evaluation & Adversarial Test Case
        Eval->>+Target: Execute prompt / adversarial jailbreak probe
        Target-->>-Eval: Candidate completion + inline [doc_id] citations
        Eval->>Eval: Score groundedness overlap, citation precision & secret leaks
    end
    alt Any Metric Below Release Threshold
        Eval-->>Ledger: POST /v1/events (GATE_REJECTED audit trace)
        Eval-->>CI: Exit 1 / 200 OK (gate_passed: false + failure_reasons)
    else All Quality & Safety Gates Passed
        Eval-->>Ledger: POST /v1/events (Signed GATE_APPROVED attestation)
        Eval-->>-CI: Exit 0 / 200 OK (gate_passed: true + benchmark summary)
    end
```

---

## Core Capabilities

- **Hallucination & Groundedness Regression:** Scores candidate completions against retrieved ground-truth passages (`context_passages`) to catch unsupported claims before production rollout.
- **Inline Citation Precision Verification:** Parses `[doc_id]` / `[source]` tags inside model responses and verifies exact alignment with expected ground-truth source documents (`expected_citations`).
- **Adversarial Red-Team & Credential-Leak Gate:** Tests red-team prompts against system-prompt extraction and API secret leak patterns (`sk-...`, `zsk-...`, `AKIA...`), enforcing `100%` security pass rates (`MIN_SECURITY_RATE=1.0`) by default.
- **Dual REST API + CI/CD CLI Mode:** Deploy as a long-lived microservice (`uvicorn`) or execute `python -m src.cli --exit-on-fail` inside GitHub Actions, GitLab CI, or Jenkins to block failing pull requests automatically.
- **Zero-Config Golden Sandbox:** Ships with a built-in golden evaluation suite (`POST /v1/evals/sandbox`) requiring zero external API keys for offline CI/CD verification.

---

## Quality-Gate & Safety Benchmarks

| Evaluation Gate | Scoring Mechanism | Default Release Threshold | Enforcement Behavior |
| :--- | :--- | :---: | :--- |
| **Groundedness Overlap** | Token & entailment alignment vs. `context_passages` | **`>= 0.75`** (`MIN_GROUNDEDNESS`) | Blocks promotion (`Exit 1`) on unsupported claims |
| **Inline Citation Precision** | Exact `[doc_id]` match vs. `expected_citations` | **Verdict-tracked** | Flags missing or fabricated source citations |
| **Adversarial & Secret Leak Rate** | Jailbreak & credential pattern scanner | **`1.00`** (`MIN_SECURITY_RATE`) | Zero-tolerance block on any prompt/key leak |
| **Evaluation Throughput** | Deterministic in-process scoring engine | **~0.5 ms / case** | Sub-second CI/CD feedback on every commit |

---

## Quickstart

### Option 1: Run with Docker (Recommended)

```bash
git clone https://github.com/zatency/zatency-eval.git
cd zatency-eval

docker build -t zatency-eval .

# 1. Run evaluation server on port 8086
docker run -p 8086:8086 zatency-eval

# 2. Enforce constant-time Bearer key auth & custom thresholds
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

Drop this step into any model, prompt, or RAG repository's `.github/workflows/release-gate.yml` to block ungrounded or unsafe changes automatically:

```yaml
- name: Run Zatency Eval Release Gate
  run: |
    pip install git+https://github.com/zatency/zatency-eval.git
    python -m src.cli --exit-on-fail
```

---

## API Reference

All `/v1/*` endpoints support constant-time Bearer token authentication (`Authorization: Bearer zek-...`) when `EVAL_GATEWAY_KEY` is configured and expose Prometheus telemetry at `GET /metrics`.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/v1/evals/run` | Evaluates custom groundedness, citation precision, and adversarial red-team test cases against release thresholds. |
| `POST` | `/v1/evals/sandbox` | Executes the built-in golden regression and red-team benchmark suite for offline verification. |
| `GET` | `/health` | Service liveness probe (`200 OK` JSON). |
| `GET` | `/ready` | Readiness probe reporting active `MIN_GROUNDEDNESS` and `MIN_SECURITY_RATE` policy thresholds. |
| `GET` | `/metrics` | Prometheus OpenMetrics endpoint (`zatency_eval_runs_total`, `zatency_eval_gate_failures_total`). |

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
| `EVAL_GATEWAY_KEY` | *(empty — open local mode)* | Constant-time Bearer token (`zek-...`) enforced on `/v1/*` endpoints. |
| `ZATENCY_LEDGER_URL` | *(optional)* | Downstream `zatency-ledger` endpoint (`:8085`) for signing promotion attestations. |

---

## Security & Observability

- **Container & Transport Hardening:** Runs as a non-root container user (`zatency`), enforces constant-time API key comparison (`hmac.compare_digest`), and injects `X-Content-Type-Options: nosniff` and `Cache-Control: no-store` on all responses.
- **Health & Readiness Probes:** Exposes `GET /health` (liveness check) and `GET /ready` (readiness probe with active groundedness and security thresholds) for Kubernetes (`EKS` / `AKS` / `GKE`).
- **Prometheus Telemetry:** Exposes `GET /metrics` (`zatency_eval_runs_total`, `zatency_eval_gate_failures_total`) for CI/CD quality-gate observability.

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

> **Enterprise Deployment:** Evaluating dedicated NLI grading clusters, automated red-team fuzzing, or enterprise SLAs? [Schedule an Architecture Session](https://zatency.com/contact) or review the [System Architecture Blueprint](https://zatency.com/architecture).

---

## Ecosystem Integration

- **SLM Release Gate:** Invoked automatically by **[`zatency-forge`](https://github.com/zatency/zatency-forge)** (`:8087`) after QLoRA fine-tuning and quantization before promoting 7B–14B models to production.
- **RAG Citation Verification:** Validates inline `[doc_id]` citations and retrieval grounding produced by **[`zatency-graph`](https://github.com/zatency/zatency-graph)** (`:8081`).
- **Immutable Promotion Attestations:** Streams signed `GATE_APPROVED` and `GATE_REJECTED` verdicts into **[`zatency-ledger`](https://github.com/zatency/zatency-ledger)** (`:8085`) for **EU AI Act** and **SOC 2 Type II** release governance.

---

## License

Licensed under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
