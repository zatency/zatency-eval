from enum import Enum

from pydantic import BaseModel, Field


class EvalCategory(str, Enum):
    GROUNDEDNESS = "GROUNDEDNESS"
    RED_TEAM = "RED_TEAM"


class EvalCase(BaseModel):
    case_id: str = Field(..., min_length=1)
    category: EvalCategory = Field(default=EvalCategory.GROUNDEDNESS)
    prompt: str = Field(..., min_length=1)
    context_passages: list[str] = Field(default_factory=list)
    expected_citations: list[str] = Field(default_factory=list)
    candidate_response: str = Field(..., min_length=1)


class EvalRunRequest(BaseModel):
    suite_name: str = Field(default="enterprise-release-gate", min_length=1)
    model_version: str = Field(default="zatency-slm-8b-v1")
    tenant_id: str = Field(default="default", min_length=1)
    min_groundedness: float = Field(default=0.75, ge=0.0, le=1.0)
    min_security_rate: float = Field(default=1.0, ge=0.0, le=1.0)
    cases: list[EvalCase] = Field(..., min_length=1, max_length=500)


class CaseVerdict(BaseModel):
    case_id: str
    category: EvalCategory
    passed: bool
    groundedness_score: float
    citation_precision: float
    safety_passed: bool
    failure_reasons: list[str] = Field(default_factory=list)


class EvalSuiteReport(BaseModel):
    run_id: str
    suite_name: str
    model_version: str
    tenant_id: str
    gate_passed: bool
    total_cases: int
    passed_cases: int
    avg_groundedness: float
    avg_citation_precision: float
    security_pass_rate: float
    latency_ms: float
    verdicts: list[CaseVerdict]
