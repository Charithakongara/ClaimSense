from sqlalchemy import Column, Integer, String, Float, Text
from database import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True, nullable=False)
    payer = Column(String, nullable=False)
    plan = Column(String, nullable=False)
    procedure = Column(String, nullable=False)
    documents_submitted = Column(Text, default="")
    status = Column(String, default="pending")
    missing_documents = Column(Text, default="")
    recommended_action = Column(Text, default="")
    confidence = Column(Float, default=0.0)


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, index=True, nullable=False)
    review_id = Column(String, nullable=True)
    reviewer_decision = Column(String, nullable=False)
    outcome_type = Column(String, nullable=True)
    denial_reason = Column(Text, nullable=True)
    correction_action = Column(Text, nullable=True)
    appeal_result = Column(String, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    memory_status = Column(String, default="pending")