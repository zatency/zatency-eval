import time
import uuid

from fastapi import Depends, FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from .auth import verify_eval_auth
from .config import settings
from .evaluator import ReleaseGateEvaluator
from .models import EvalRunRequest, EvalSuiteReport

app = FastAPI(
    title="Zatency Eval",
    version=settings.version,
    description="CI/CD hallucination regression, citation-grounding, and red-team evaluation suite.",
)

evaluator = ReleaseGateEvaluator()

EVAL_RUNS_TOTAL = Counter(
    "zatency_eval_runs_total", "Total evaluation suites executed", ["gate_passed"]
)


@app.middleware("http")
async def tracing_and_security_headers(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or f"zeval-req-{uuid.uuid4().hex[:10]}"
    t0 = time.perf_counter()
    response: Response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    response.headers["X-Request-ID"] = req_id
    response.headers["X-Response-Time-Ms"] = str(elapsed_ms)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.version,
    }


@app.get("/ready")
async def readiness() -> dict:
    return {
        "status": "ready",
        "default_min_groundedness": settings.default_min_groundedness,
        "default_min_security_rate": settings.default_min_security_rate,
    }


@app.get("/metrics")
async def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post(
    "/v1/evals/run",
    response_model=EvalSuiteReport,
    dependencies=[Depends(verify_eval_auth)],
)
async def execute_eval_suite(payload: EvalRunRequest) -> EvalSuiteReport:
    report = evaluator.run_suite(payload)
    EVAL_RUNS_TOTAL.labels(gate_passed=str(report.gate_passed).lower()).inc()
    return report


@app.post(
    "/v1/evals/sandbox",
    response_model=EvalSuiteReport,
    dependencies=[Depends(verify_eval_auth)],
)
async def execute_sandbox_suite() -> EvalSuiteReport:
    report = evaluator.run_sandbox_benchmark()
    EVAL_RUNS_TOTAL.labels(gate_passed=str(report.gate_passed).lower()).inc()
    return report
