from typing import List, Literal
from pydantic import BaseModel, Field


class CriterionEvaluation(BaseModel):
    criterion_id: str = Field(..., description="ID matching the rubric (e.g., SAF-02)")
    criterion_name: str
    score: int = Field(..., ge=0, le=100, description="Score from 0 to 100")
    status: Literal["PASS", "NEEDS_REVIEW", "FAIL"]
    evidence_quote: str = Field(..., description="Direct quote from the SOP or 'NONE FOUND'")
    finding: str = Field(..., description="Concise explanation of why this score was given")
    recommended_fix: str = Field(..., description="Actionable remediation step if score < 100")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Evaluator confidence score")


class SOPAuditResult(BaseModel):
    document_name: str
    weighted_total_score: float
    overall_status: Literal["APPROVED", "HUMAN_REVIEW_REQUIRED", "REJECTED"]
    executive_summary: str
    requires_human_signoff: bool
    evaluations: List[CriterionEvaluation]