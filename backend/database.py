"""
Database operations using in-memory storage for MVP
In production, replace with actual PostgreSQL + Prisma
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

# In-memory storage (replace with actual database in production)
sessions_db: Dict[str, Dict[str, Any]] = {}
responses_db: Dict[str, List[Dict[str, Any]]] = {}
reports_db: Dict[str, Dict[str, Any]] = {}
users_db: Dict[str, Dict[str, Any]] = {}

async def get_db():
    """Get database connection (placeholder for future implementation)"""
    pass

async def create_session(session_data: Dict[str, Any]) -> str:
    """Create a new interview session"""
    session_id = str(uuid.uuid4())
    
    sessions_db[session_id] = {
        "id": session_id,
        "user_id": session_data["user_id"],
        "interview_type": session_data["interview_type"],
        "experience_level": session_data["experience_level"],
        "focus_areas": session_data.get("focus_areas", []),
        "duration_minutes": session_data.get("duration_minutes", 30),
        "status": session_data.get("status", "not_started"),
        "current_question_number": 0,
        "total_questions": 0,
        "started_at": None,
        "completed_at": None,
        "created_at": datetime.utcnow(),
        "questions_asked": [],
        "topics_covered": []
    }
    
    return session_id

async def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Get session by ID"""
    return sessions_db.get(session_id)

async def update_session(session_id: str, updates: Dict[str, Any]) -> bool:
    """Update session data"""
    if session_id not in sessions_db:
        return False
    
    sessions_db[session_id].update(updates)
    return True

async def save_response(
    session_id: str,
    question_number: int,
    question_text: str,
    question_category: str,
    user_response: str,
    evaluation: Any
) -> str:
    """Save interview response"""
    response_id = str(uuid.uuid4())
    
    if session_id not in responses_db:
        responses_db[session_id] = []
    
    response_data = {
        "id": response_id,
        "session_id": session_id,
        "question_number": question_number,
        "question_text": question_text,
        "question_category": question_category,
        "user_response": user_response,
        "completeness_score": evaluation.completeness_score,
        "clarity_score": evaluation.clarity_score,
        "technical_depth_score": evaluation.technical_depth_score,
        "strengths": evaluation.strengths,
        "weaknesses": evaluation.weaknesses,
        "immediate_feedback": evaluation.immediate_feedback,
        "star_analysis": evaluation.star_analysis.dict() if evaluation.star_analysis else None,
        "design_analysis": evaluation.design_analysis.dict() if evaluation.design_analysis else None,
        "follow_up_questions": evaluation.follow_up_questions,
        "created_at": datetime.utcnow()
    }
    
    responses_db[session_id].append(response_data)
    return response_id

async def get_session_responses(session_id: str) -> List[Dict[str, Any]]:
    """Get all responses for a session"""
    return responses_db.get(session_id, [])

async def save_report(session_id: str, report: Any) -> str:
    """Save interview report"""
    report_id = str(uuid.uuid4())
    
    reports_db[session_id] = {
        "id": report_id,
        "session_id": session_id,
        "overall_score": report.overall_score,
        "performance_level": report.performance_level,
        "executive_summary": report.executive_summary,
        "top_strengths": report.top_strengths,
        "key_improvements": report.key_improvements,
        "question_breakdown": [q.dict() for q in report.question_breakdown],
        "average_completeness": report.average_completeness,
        "average_clarity": report.average_clarity,
        "average_technical_depth": report.average_technical_depth,
        "star_method_score": report.star_method_score,
        "recommendations": [r.dict() for r in report.recommendations],
        "motivational_message": report.motivational_message,
        "questions_answered": report.questions_answered,
        "created_at": datetime.utcnow()
    }
    
    return report_id

async def get_report(session_id: str) -> Optional[Dict[str, Any]]:
    """Get report for a session"""
    return reports_db.get(session_id)

async def create_user(email: str, name: str) -> str:
    """Create a new user"""
    user_id = str(uuid.uuid4())
    
    users_db[user_id] = {
        "id": user_id,
        "email": email,
        "name": name,
        "subscription_tier": "free",
        "interviews_this_month": 0,
        "created_at": datetime.utcnow()
    }
    
    return user_id

async def get_user(user_id: str) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    return users_db.get(user_id)
