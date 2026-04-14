"""
Feedback Routes - API endpoints for interview feedback and analysis.

Endpoints:
- GET /session/{session_id}/feedback - Get structured feedback for completed session
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth.jwt_handler import verify_token
from services.feedback_service import generate_feedback_report
from models.session import InterviewSession
from models.user import User

router = APIRouter(prefix="/session", tags=["feedback"])


@router.get("/{session_id}/feedback")
async def get_session_feedback(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(verify_token),
):
    """
    Get structured feedback for a completed interview session.
    
    Returns:
    {
        "session_id": int,
        "overall_score": float (0-100),
        "performance_label": string,
        "strengths": [
            {
                "area": string,
                "confidence_level": string (high/medium/low),
                "evidence": string,
                "count": int
            }
        ],
        "weaknesses": [
            {
                "area": string,
                "severity": string (high/medium/low),
                "evidence": string,
                "explanation": string,
                "count": int
            }
        ],
        "behavior_feedback": [
            {
                "observation": string,
                "severity": string,
                "frequency": string,
                "impact": string,
                "recommendation": string
            }
        ],
        "final_recommendation": string,
        "total_questions": int,
        "avg_correctness": float,
        "avg_clarity": float,
        "avg_confidence": float,
        "behavioral_issues_detected": int,
        "generated_at": string (ISO format)
    }
    """
    # Verify session exists\n    session = db.query(InterviewSession).filter(\n        InterviewSession.id == session_id\n    ).first()\n    \n    if not session:\n        raise HTTPException(\n            status_code=status.HTTP_404_NOT_FOUND,\n            detail=\"Session not found\"\n        )\n    \n    # Verify user owns the session\n    if session.user_id != current_user[\"user_id\"]:\n        raise HTTPException(\n            status_code=status.HTTP_403_FORBIDDEN,\n            detail=\"Not authorized to access this session\"\n        )\n    \n    # Verify session is completed\n    if session.status != \"completed\":\n        raise HTTPException(\n            status_code=status.HTTP_400_BAD_REQUEST,\n            detail=\"Session must be completed to generate feedback. Current status: \" + session.status\n        )\n    \n    # Generate feedback\n    feedback = generate_feedback_report(session_id, db)\n    \n    if \"error\" in feedback:\n        raise HTTPException(\n            status_code=status.HTTP_400_BAD_REQUEST,\n            detail=feedback[\"error\"]\n        )\n    \n    return feedback\n