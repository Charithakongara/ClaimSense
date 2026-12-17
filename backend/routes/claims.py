import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Claim
from schemas import (
    ClaimReviewRequest,
    ClaimReviewResponse,
    HistoricalCase,
)
from services.agent import evaluate_claim
from services.hindsight import get_historical_insights

router = APIRouter(prefix="/api/v1/claims", tags=["Claims"])


@router.post("/review", response_model=ClaimReviewResponse)
def review_claim(payload: ClaimReviewRequest, db: Session = Depends(get_db)):
    result = evaluate_claim(
        db=db,
        payer=payload.payer,
        plan=payload.plan,
        procedure=payload.procedure,
        documents_submitted=payload.documents_submitted,
    )
    insights = get_historical_insights(
        db=db,
        payer=payload.payer,
        procedure=payload.procedure,
    )

    review_id = f"REV-{uuid.uuid4().hex[:6].upper()}"
    missing = result["missing_documents"]
    risk_level = "low" if not missing else ("medium" if len(missing) == 1 else "high")
    potential_gaps = [f"Missing required document: {doc}." for doc in missing]
    evidence_types = [doc for doc in payload.documents_submitted] + ["policy_requirement"]

    default_correction = (
        insights["past_corrections"][0] if insights["past_corrections"] else None
    )
    historical_cases = [
        HistoricalCase(
            claim_id=payload.claim_id,
            payer=payload.payer,
            procedure=payload.procedure,
            outcome_type="denied",
            denial_reason=reason,
            correction_action=default_correction,
        )
        for reason in insights["past_denial_reasons"][:3]
    ]

    exceptions = (
        ["Emergency waiver does not apply to standard outpatient reviews."]
        if missing
        else []
    )
    uncertainties = (
        ["Policy version applicability should be verified by the reviewer."]
        if missing
        else []
    )
    recommended_actions = [result["recommended_action"]]

    existing = db.query(Claim).filter(Claim.claim_id == payload.claim_id).first()
    if existing:
        existing.documents_submitted = ",".join(payload.documents_submitted)
        existing.status = result["status"]
        existing.missing_documents = ",".join(missing)
        existing.recommended_action = result["recommended_action"]
        existing.confidence = result["confidence"]
        db.commit()
        db.refresh(existing)
    else:
        db_claim = Claim(
            claim_id=payload.claim_id,
            payer=payload.payer,
            plan=payload.plan,
            procedure=payload.procedure,
            documents_submitted=",".join(payload.documents_submitted),
            status=result["status"],
            missing_documents=",".join(missing),
            recommended_action=result["recommended_action"],
            confidence=result["confidence"],
        )
        db.add(db_claim)
        db.commit()
        db.refresh(db_claim)

    return ClaimReviewResponse(
        claim_id=payload.claim_id,
        review_id=review_id,
        review_status=result["status"],
        risk_level=risk_level,
        missing_documents=missing,
        potential_gaps=potential_gaps,
        evidence_types=evidence_types,
        historical_cases=historical_cases,
        exceptions=exceptions,
        confidence=result["confidence"],
        uncertainties=uncertainties,
        recommended_actions=recommended_actions,
    )


@router.get("/{claim_id}")
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    required_docs = ["prior_auth", "clinical_notes", "itemized_bill"]
    submitted = (
        set(claim.documents_submitted.split(","))
        if claim.documents_submitted
        else set()
    )
    missing = claim.missing_documents.split(",") if claim.missing_documents else []

    return {
        "claim_id": claim.claim_id,
        "payer": claim.payer,
        "plan": claim.plan,
        "procedure": claim.procedure,
        "document_checklist": [
            {
                "document_type": doc,
                "present": doc in submitted,
                "reviewer_verified": False,
            }
            for doc in required_docs
        ],
        "policy_checklist": [
            {
                "item_code": "POL-GEN-01",
                "requirement_text": f"Standard documentation required for {claim.procedure}.",
                "applicability_conditions": f"{claim.payer} - {claim.plan}",
                "source_reference": "Default Policy Rules",
            }
        ],
        "review_status": claim.status,
        "risk_level": "low" if not missing else ("medium" if len(missing) == 1 else "high"),
        "confidence": claim.confidence,
        "recommended_actions": [claim.recommended_action] if claim.recommended_action else [],
    }