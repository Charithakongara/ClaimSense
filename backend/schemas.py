from typing import List, Optional
from pydantic import BaseModel


class DocumentChecklistItem(BaseModel):
    document_type: str
    present: bool
    reviewer_verified: bool = False


class PolicyChecklistItem(BaseModel):
    item_code: str
    requirement_text: str
    applicability_conditions: Optional[str] = None
    source_reference: Optional[str] = None


class HistoricalCase(BaseModel):
    claim_id: str
    payer: str
    procedure: str
    outcome_type: Optional[str] = None
    denial_reason: Optional[str] = None
    correction_action: Optional[str] = None


class ClaimReviewRequest(BaseModel):
    claim_id: str
    payer: str
    plan: str
    procedure: str
    documents_submitted: List[str] = []


class ClaimReviewResponse(BaseModel):
    claim_id: str
    review_id: str
    review_status: str
    risk_level: str
    missing_documents: List[str]
    potential_gaps: List[str]
    evidence_types: List[str]
    historical_cases: List[HistoricalCase]
    exceptions: List[str]
    confidence: float
    uncertainties: List[str]
    recommended_actions: List[str]


class FeedbackRequest(BaseModel):
    claim_id: str
    review_id: Optional[str] = None
    reviewer_decision: str
    outcome_type: Optional[str] = None
    denial_reason: Optional[str] = None
    correction_action: Optional[str] = None
    appeal_result: Optional[str] = None
    reviewer_notes: Optional[str] = None

class FeedbackResponse(BaseModel):
    message: str
    id: Optional[int] = None
    claim_id: str
    review_id: Optional[str] = None
    reviewer_decision: str
    outcome_type: Optional[str] = None
    memory_status: str