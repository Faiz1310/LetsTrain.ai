from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class InterviewBehaviorMetric(Base):
    __tablename__ = "interview_behavior_metrics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(
        Integer,
        ForeignKey("interview_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # All values 0.0 - 1.0 (normalized)
    eye_contact_score = Column(Float, nullable=False)
    head_stability_score = Column(Float, nullable=False)
    blink_rate = Column(Float, nullable=False)        # blinks per minute
    facial_stress_index = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("InterviewSession", back_populates="behavior_metrics")
