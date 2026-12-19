from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Feedback
from schemas import FeedbackRequest, FeedbackResponse
from services.hindsight import retain_feedback_in_hindsight

router = APIRouter(prefix="/api/v1/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackResponse)
def submit_feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    try:
        entry = Feedback(
            claim_id=payload.claim_id,
            review_id=payload.review_id,
            reviewer_decision=payload.reviewer_decision,
            outcome_type=payload.outcome_type,
            denial_reason=payload.denial_reason,
            correction_action=payload.correction_action,
            appeal_result=payload.appeal_result,
            reviewer_notes=payload.reviewer_notes,
            memory_status="pending",
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        print("STEP 1: Feedback saved to SQLite", flush=True)

        print("STEP 2: Starting Hindsight retain", flush=True)
        memory_status = retain_feedback_in_hindsight(entry)
        print(f"STEP 3: Hindsight returned {memory_status}", flush=True)

        entry.memory_status = memory_status
        db.commit()
        db.refresh(entry)
        print("STEP 4: Memory status updated in SQLite", flush=True)

        return FeedbackResponse(
            message="Feedback recorded",
            id=entry.id,
            claim_id=entry.claim_id,
            review_id=entry.review_id,
            reviewer_decision=entry.reviewer_decision,
            outcome_type=entry.outcome_type,
            memory_status=memory_status,
        )
    except Exception as e:
        db.rollback()
        print(f"Error storing feedback: {e}", flush=True)
        return FeedbackResponse(
            message=f"Failed to store feedback: {e}",
            claim_id=payload.claim_id,
            review_id=payload.review_id,
            reviewer_decision=payload.reviewer_decision,
            outcome_type=payload.outcome_type,
            memory_status="failed",
        )


@router.post("/{feedback_id}/retry-sync", response_model=FeedbackResponse)
def retry_feedback_sync(feedback_id: int, db: Session = Depends(get_db)):
    entry = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Feedback entry not found")

    if entry.memory_status == "stored":
        return FeedbackResponse(
            message="Feedback already synced to Hindsight; skipped duplicate.",
            id=entry.id,
            claim_id=entry.claim_id,
            review_id=entry.review_id,
            reviewer_decision=entry.reviewer_decision,
            outcome_type=entry.outcome_type,
            memory_status=entry.memory_status,
        )

    memory_status = retain_feedback_in_hindsight(entry)
    entry.memory_status = memory_status
    db.commit()
    db.refresh(entry)

    return FeedbackResponse(
        message="Retry completed" if memory_status == "stored" else f"Sync status: {memory_status}",
        id=entry.id,
        claim_id=entry.claim_id,
        review_id=entry.review_id,
        reviewer_decision=entry.reviewer_decision,
        outcome_type=entry.outcome_type,
        memory_status=memory_status,
    )