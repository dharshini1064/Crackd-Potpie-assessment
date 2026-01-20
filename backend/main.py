from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import asyncio
import json
from datetime import datetime
import os
from dotenv import load_dotenv

from agents.orchestrator import InterviewOrchestrator
from agents.models import (
    InterviewType, 
    ExperienceLevel, 
    InterviewSession,
    InterviewStatus
)
from database import get_db, create_session, get_session, update_session

load_dotenv()

app = FastAPI(
    title="TechInterviewAI API",
    description="AI-powered mock interview platform for software engineers",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class CreateSessionRequest(BaseModel):
    user_id: str
    interview_type: InterviewType
    experience_level: ExperienceLevel
    focus_areas: List[str] = Field(default_factory=list)
    duration_minutes: int = Field(default=30, ge=15, le=60)

class SessionResponse(BaseModel):
    session_id: str
    status: str
    first_question: Optional[str] = None

class UserResponseRequest(BaseModel):
    user_response: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str

# Health check
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

# Create new interview session
@app.post("/api/interviews/create", response_model=SessionResponse)
async def create_interview_session(request: CreateSessionRequest):
    """Create a new interview session and get the first question"""
    try:
        # Create session in database
        session_data = {
            "user_id": request.user_id,
            "interview_type": request.interview_type.value,
            "experience_level": request.experience_level.value,
            "focus_areas": request.focus_areas,
            "duration_minutes": request.duration_minutes,
            "status": InterviewStatus.NOT_STARTED.value
        }
        
        session_id = await create_session(session_data)
        
        # Initialize orchestrator
        session = InterviewSession(
            session_id=session_id,
            user_id=request.user_id,
            interview_type=request.interview_type,
            experience_level=request.experience_level,
            focus_areas=request.focus_areas,
            duration_minutes=request.duration_minutes
        )
        
        orchestrator = InterviewOrchestrator(session)
        first_question = await orchestrator.start_interview()
        
        # Update session in database
        await update_session(session_id, {
            "status": InterviewStatus.IN_PROGRESS.value,
            "started_at": datetime.utcnow(),
            "current_question_number": 1,
            "total_questions": session.total_questions,
            "questions_asked": [first_question]
        })
        
        return {
            "session_id": session_id,
            "status": "started",
            "first_question": first_question
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Stream AI response
@app.post("/api/interviews/{session_id}/respond")
async def handle_interview_response(session_id: str, request: UserResponseRequest):
    """Handle user response and stream AI's next question/feedback"""
    
    async def generate_stream():
        try:
            # Get session from database
            session_data = await get_session(session_id)
            if not session_data:
                yield f"data: {json.dumps({'type': 'error', 'message': 'Session not found'})}\n\n"
                return
            
            # Reconstruct session object
            session = InterviewSession(
                session_id=session_data['id'],
                user_id=session_data['user_id'],
                interview_type=InterviewType(session_data['interview_type']),
                experience_level=ExperienceLevel(session_data['experience_level']),
                focus_areas=session_data['focus_areas'],
                duration_minutes=session_data['duration_minutes'],
                status=InterviewStatus(session_data['status']),
                current_question_number=session_data['current_question_number'],
                total_questions=session_data['total_questions'],
                questions_asked=session_data['questions_asked']
            )
            
            orchestrator = InterviewOrchestrator(session)
            
            # Get current question
            current_question = session.questions_asked[-1] if session.questions_asked else ""
            
            # Process response
            result = await orchestrator.process_response(
                user_response=request.user_response,
                current_question=current_question
            )
            
            # Save response to database
            await save_response(session_id, current_question, request.user_response, result['evaluation'])
            
            # Stream feedback
            if result['evaluation'].immediate_feedback:
                yield f"data: {json.dumps({'type': 'feedback', 'content': result['evaluation'].immediate_feedback})}\n\n"
                await asyncio.sleep(0.8)
            
            # Handle different actions
            if result['action'] == 'follow_up':
                yield f"data: {json.dumps({'type': 'question_start'})}\n\n"
                
                # Stream question token by token
                question_text = result['next_question']
                words = question_text.split()
                for word in words:
                    yield f"data: {json.dumps({'type': 'token', 'content': word + ' '})}\n\n"
                    await asyncio.sleep(0.05)
                
                yield f"data: {json.dumps({'type': 'question_end'})}\n\n"
                
                # Update session
                session.questions_asked.append(question_text)
                await update_session(session_id, {
                    "questions_asked": session.questions_asked
                })
                
            elif result['action'] == 'next_question':
                yield f"data: {json.dumps({'type': 'transition', 'content': '✨ Moving to the next question...'})}\n\n"
                await asyncio.sleep(1.2)
                
                yield f"data: {json.dumps({'type': 'question_start'})}\n\n"
                
                question_text = result['next_question']
                words = question_text.split()
                for word in words:
                    yield f"data: {json.dumps({'type': 'token', 'content': word + ' '})}\n\n"
                    await asyncio.sleep(0.05)
                
                yield f"data: {json.dumps({'type': 'question_end'})}\n\n"
                
                # Update session
                session.questions_asked.append(question_text)
                await update_session(session_id, {
                    "current_question_number": session.current_question_number,
                    "questions_asked": session.questions_asked
                })
                
            elif result['action'] == 'complete':
                yield f"data: {json.dumps({'type': 'complete', 'message': '🎉 Interview complete! Generating your personalized report...'})}\n\n"
                
                # Update session status
                await update_session(session_id, {
                    "status": InterviewStatus.COMPLETED.value,
                    "completed_at": datetime.utcnow()
                })
            
            # Send progress update
            yield f"data: {json.dumps({'type': 'progress', 'data': result['progress']})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

# Get interview report
@app.get("/api/interviews/{session_id}/report")
async def get_interview_report(session_id: str):
    """Get comprehensive interview report"""
    try:
        # Get session and responses from database
        session_data = await get_session(session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if report already exists
        existing_report = await get_report(session_id)
        if existing_report:
            return existing_report
        
        # Generate new report
        from agents.feedback_synthesizer import FeedbackSynthesizerAgent
        
        responses = await get_session_responses(session_id)
        
        session = InterviewSession(
            session_id=session_data['id'],
            user_id=session_data['user_id'],
            interview_type=InterviewType(session_data['interview_type']),
            experience_level=ExperienceLevel(session_data['experience_level']),
            focus_areas=session_data['focus_areas'],
            duration_minutes=session_data['duration_minutes']
        )
        
        synthesizer = FeedbackSynthesizerAgent()
        report = await synthesizer.generate_report(session, responses)
        
        # Save report to database
        await save_report(session_id, report)
        
        return report.dict()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions using database module
async def save_response(session_id: str, question: str, response: str, evaluation):
    """Save interview response to database"""
    from database import save_response as db_save_response
    
    session_data = await get_session(session_id)
    question_number = session_data.get('current_question_number', 1)
    
    await db_save_response(
        session_id=session_id,
        question_number=question_number,
        question_text=question,
        question_category="general",
        user_response=response,
        evaluation=evaluation
    )

async def get_session_responses(session_id: str):
    """Get all responses for a session"""
    from database import get_session_responses as db_get_responses
    from agents.models import ResponseEvaluation, STARAnalysis, SystemDesignAnalysis
    
    responses_data = await db_get_responses(session_id)
    
    # Convert to ResponseEvaluation objects
    evaluations = []
    for r in responses_data:
        star_analysis = None
        if r.get('star_analysis'):
            star_analysis = STARAnalysis(**r['star_analysis'])
        
        design_analysis = None
        if r.get('design_analysis'):
            design_analysis = SystemDesignAnalysis(**r['design_analysis'])
        
        eval_obj = ResponseEvaluation(
            completeness_score=r['completeness_score'],
            clarity_score=r['clarity_score'],
            technical_depth_score=r['technical_depth_score'],
            strengths=r['strengths'],
            weaknesses=r['weaknesses'],
            needs_follow_up=False,
            follow_up_questions=r.get('follow_up_questions', []),
            star_analysis=star_analysis,
            design_analysis=design_analysis,
            immediate_feedback=r['immediate_feedback']
        )
        evaluations.append(eval_obj)
    
    return evaluations

async def get_report(session_id: str):
    """Get existing report"""
    from database import get_report as db_get_report
    return await db_get_report(session_id)

async def save_report(session_id: str, report):
    """Save report to database"""
    from database import save_report as db_save_report
    await db_save_report(session_id, report)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
