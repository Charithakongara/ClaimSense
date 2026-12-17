from sqlalchemy.orm import Session
from services.hindsight import get_historical_insights

BASE_REQUIRED_DOCS = ["prior_auth", "clinical_notes", "itemized_bill"]


def evaluate_claim(
    db: Session,
    payer: str,
    plan: str,
    procedure: str,
    documents_submitted: list[str],
) -> dict:
    submitted_lower = {doc.lower().strip() for doc in documents_submitted}
    missing = [doc for doc in BASE_REQUIRED_DOCS if doc not in submitted_lower]

    insights = get_historical_insights(db, payer=payer, procedure=procedure)

    status = "ready" if not missing else "needs_info"
    if not missing:
        action = "Claim looks complete and ready for submission."
        confidence = 0.92
    else:
        action = f"Submit missing documents: {', '.join(missing)}."
        confidence = 0.78

    # Enrich recommendation if past denials exist for this payer + procedure
    if insights["past_denial_reasons"]:
        reasons = "; ".join(insights["past_denial_reasons"][:2])
        action += f" Note: past {payer} denials for {procedure} cited: {reasons}."
        confidence = round(min(confidence + 0.05, 0.98), 2)

    if insights["past_corrections"]:
        fix = insights["past_corrections"][0]
        action += f" Suggested fix from history: {fix}."

    return {
        "status": status,
        "missing_documents": missing,
        "recommended_action": action,
        "confidence": confidence,
    }