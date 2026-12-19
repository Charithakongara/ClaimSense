import os
import re
import logging
import traceback
from hindsight_client import Hindsight
from sqlalchemy.orm import Session
from models import Feedback

logger = logging.getLogger("claimsense.hindsight")


def _get_hindsight_client() -> tuple[Hindsight | None, str]:
    base_url = (
        os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.vectorize.io")
        .strip()
        .rstrip("/")
    )
    api_key = os.getenv("HINDSIGHT_API_KEY", "").strip()
    bank_id = os.getenv("HINDSIGHT_BANK_ID", "claimsense-memory").strip()

    if not api_key or api_key == "your_actual_hindsight_cloud_api_key_here":
        logger.error("Hindsight API key is missing or is a placeholder")
        return None, bank_id

    client = Hindsight(base_url=base_url, api_key=api_key, timeout=10.0)
    return client, bank_id


def _format_feedback_memory(entry: Feedback) -> str:
    return (
        f"Claim {entry.claim_id} | Decision: {entry.reviewer_decision} | "
        f"Outcome: {entry.outcome_type or 'N/A'} | "
        f"Denial Reason: {entry.denial_reason or 'None'} | "
        f"Correction: {entry.correction_action or 'None'} | "
        f"Appeal: {entry.appeal_result or 'N/A'} | "
        f"Notes: {entry.reviewer_notes or 'None'}"
    )


def retain_feedback_in_hindsight(entry: Feedback) -> str:
    """
    Retain reviewer feedback in Hindsight Cloud using the official SDK.
    Returns: 'stored', 'pending', or 'failed'.
    """
    client, bank_id = _get_hindsight_client()
    if client is None:
        return "pending"

    content = _format_feedback_memory(entry)
    try:
        print(f"HINDSIGHT_RETAIN_START: bank_id={bank_id}, feedback_id={entry.id}", flush=True)
        client.retain(bank_id=bank_id, content=content)
        print(f"HINDSIGHT_RETAIN_COMPLETED: feedback_id={entry.id}", flush=True)
        return "stored"
    except Exception as e:
        print(f"HINDSIGHT_RETAIN_ERROR: {type(e).__name__}: {e}", flush=True)
        traceback.print_exc()
        return "failed"


def sync_feedback_to_hindsight(entry: Feedback) -> str:
    """Alias for retaining feedback in Hindsight Cloud."""
    return retain_feedback_in_hindsight(entry)


def _extract_memory_entries(raw_result) -> list[dict]:
    items = []
    if isinstance(raw_result, dict):
        items = raw_result.get("results") or raw_result.get("memories") or []
    elif hasattr(raw_result, "results"):
        items = getattr(raw_result, "results") or []
    elif isinstance(raw_result, list):
        items = raw_result

    extracted: list[dict] = []
    for item in items:
        if isinstance(item, str):
            text = item.strip()
            score = 1.0
        elif isinstance(item, dict):
            text = (
                item.get("text")
                or item.get("content")
                or item.get("memory")
                or ""
            ).strip()
            score = float(item.get("score") or item.get("relevance_score") or 1.0)
        else:
            text = (
                getattr(item, "text", None)
                or getattr(item, "content", None)
                or ""
            ).strip()
            score = float(getattr(item, "score", 1.0) or 1.0)

        if text:
            extracted.append({"text": text, "score": score})
    return extracted


def _is_relevant_memory(text: str, payer: str, procedure: str) -> bool:
    """
    Ensure recalled memories match payer/procedure context and carry denial/correction signal.
    """
    lower = text.lower()
    payer_tokens = [t for t in re.findall(r"[a-z0-9]+", payer.lower()) if len(t) > 2]
    proc_tokens = [t for t in re.findall(r"[a-z0-9]+", procedure.lower()) if len(t) > 2]

    payer_match = any(tok in lower for tok in payer_tokens) if payer_tokens else True
    proc_match = any(tok in lower for tok in proc_tokens) if proc_tokens else True
    has_denial_or_fix = (
        ("denial reason:" in lower and "denial reason: none" not in lower)
        or ("correction:" in lower and "correction: none" not in lower)
        or ("outcome:" in lower and "denied" in lower)
    )

    return (payer_match or proc_match) and (has_denial_or_fix or (payer_match and proc_match))


def recall_from_hindsight(payer: str, procedure: str, limit: int = 5) -> dict:
    """
    Recall relevant past claim memories from Hindsight Cloud using the official SDK.
    """
    client, bank_id = _get_hindsight_client()
    if client is None:
        return {
            "source": "hindsight_disabled",
            "memories": [],
            "denial_reasons": [],
            "corrections": [],
        }

    query = (
        f"Denial reasons, reviewer feedback, and correction actions "
        f"for payer '{payer}' and procedure '{procedure}'"
    )

    try:
        raw = client.recall(bank_id=bank_id, query=query, limit=limit)
        entries = _extract_memory_entries(raw)

        relevant_texts: list[str] = []
        denial_reasons: list[str] = []
        corrections: list[str] = []

        for item in entries:
            text = item["text"]
            if not _is_relevant_memory(text, payer=payer, procedure=procedure):
                continue

            relevant_texts.append(text)

            denial_match = re.search(r"Denial Reason:\s*([^|]+)", text, re.IGNORECASE)
            if denial_match:
                reason = denial_match.group(1).strip()
                if reason and reason.lower() != "none":
                    denial_reasons.append(reason)

            corr_match = re.search(r"Correction:\s*([^|]+)", text, re.IGNORECASE)
            if corr_match:
                fix = corr_match.group(1).strip()
                if fix and fix.lower() != "none":
                    corrections.append(fix)

        return {
            "source": "hindsight_cloud",
            "memories": relevant_texts,
            "denial_reasons": list(dict.fromkeys(denial_reasons)),
            "corrections": list(dict.fromkeys(corrections)),
        }
    except Exception as e:
        print(f"HINDSIGHT_RECALL_ERROR: {type(e).__name__}: {e}", flush=True)
        traceback.print_exc()
        return {
            "source": "hindsight_error",
            "memories": [],
            "denial_reasons": [],
            "corrections": [],
        }


def get_historical_insights(db: Session, payer: str, procedure: str) -> dict:
    """
    Retrieve historical insights directly from Hindsight Cloud recall.
    """
    hindsight_data = recall_from_hindsight(payer=payer, procedure=procedure)

    return {
        "memory_source": hindsight_data["source"],
        "hindsight_memories": hindsight_data["memories"],
        "similar_claims_count": len(hindsight_data["memories"]),
        "feedback_count": len(hindsight_data["memories"]),
        "past_denial_reasons": hindsight_data["denial_reasons"],
        "past_corrections": hindsight_data["corrections"],
    }