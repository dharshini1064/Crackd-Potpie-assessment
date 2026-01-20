"""
Simplified TechInterviewAI Backend (Without Pydantic-AI)
This version uses direct OpenAI API calls instead of pydantic-ai agents
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import httpx
import json
import asyncio
from datetime import datetime
import uuid

load_dotenv()

app = FastAPI(title="TechInterviewAI API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
sessions_db = {}
responses_db = {}

# Pydantic models
class CreateInterviewRequest(BaseModel):
    user_id: str
    interview_type: str
    experience_level: str
    focus_areas: List[str] = []
    duration_minutes: int

class RespondRequest(BaseModel):
    user_response: str

# Sample questions database
BEHAVIORAL_QUESTIONS = {
    "junior": [
        "Tell me about a time when you had to learn a new technology quickly.",
        "Describe a situation where you had to debug a difficult problem.",
        "Tell me about a time you received constructive criticism.",
    ],
    "mid": [
        "Tell me about a time you had to make a technical decision with incomplete information.",
        "Describe a situation where you had to balance technical debt with feature development.",
        "Tell me about a time you mentored a junior developer.",
    ],
    "senior": [
        "Tell me about a time you led a major architectural decision.",
        "Describe how you've influenced engineering culture at your company.",
        "Tell me about a time you had to make a difficult trade-off between speed and quality.",
    ]
}

SYSTEM_DESIGN_PROBLEMS = {
    "junior": [
        "Design a URL shortener like bit.ly",
        "Design a simple chat application",
    ],
    "mid": [
        "Design Twitter's news feed",
        "Design a rate limiter",
    ],
    "senior": [
        "Design Uber's backend system",
        "Design Netflix's video streaming service",
    ]
}

async def call_openrouter(messages: List[dict], stream: bool = False):
    """Call OpenRouter API"""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OpenRouter API key not configured")
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "google/gemini-flash-1.5",
        "messages": messages,
        "stream": stream
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        if stream:
            async with client.stream("POST", url, json=payload, headers=headers) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data.strip() == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            if chunk.get("choices") and chunk["choices"][0].get("delta", {}).get("content"):
                                yield chunk["choices"][0]["delta"]["content"]
                        except:
                            continue
        else:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()["choices"][0]["message"]["content"]
            yield result

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/interviews/create")
async def create_interview(request: CreateInterviewRequest):
    """Create a new interview session"""
    session_id = str(uuid.uuid4())
    
    # Select first question
    if request.interview_type == "behavioral":
        questions = BEHAVIORAL_QUESTIONS.get(request.experience_level, BEHAVIORAL_QUESTIONS["mid"])
    else:
        questions = SYSTEM_DESIGN_PROBLEMS.get(request.experience_level, SYSTEM_DESIGN_PROBLEMS["mid"])
    
    first_question = questions[0]
    
    # Store session
    sessions_db[session_id] = {
        "session_id": session_id,
        "user_id": request.user_id,
        "interview_type": request.interview_type,
        "experience_level": request.experience_level,
        "focus_areas": request.focus_areas,
        "duration_minutes": request.duration_minutes,
        "status": "in_progress",
        "current_question_number": 1,
        "total_questions": min(request.duration_minutes // 5, len(questions)),
        "questions_asked": [first_question],
        "created_at": datetime.now().isoformat()
    }
    
    responses_db[session_id] = []
    
    return {
        "session_id": session_id,
        "first_question": first_question,
        "total_questions": sessions_db[session_id]["total_questions"]
    }

@app.post("/api/interviews/{session_id}/respond")
async def respond(session_id: str, request: RespondRequest):
    """Handle user response with streaming"""
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions_db[session_id]
    
    async def generate_response():
        # Store user response
        responses_db[session_id].append({
            "question_number": session["current_question_number"],
            "question": session["questions_asked"][-1],
            "user_response": request.user_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Prepare messages for AI - make it contextual
        conversation_history = []
        for i, q in enumerate(session["questions_asked"]):
            conversation_history.append(f"Q{i+1}: {q}")
            if i < len(responses_db.get(session_id, [])):
                conversation_history.append(f"A{i+1}: {responses_db[session_id][i]['user_response']}")
        
        if session["interview_type"] == "behavioral":
            system_prompt = """You are an expert FAANG interview coach conducting a behavioral interview.

Your role:
1. Analyze the candidate's answer using the STAR method (Situation, Task, Action, Result)
2. Provide brief, constructive feedback (2-3 sentences) on what they did well and what's missing
3. Ask ONE intelligent follow-up question that either:
   - Probes deeper into their answer (if it was good but needs more detail)
   - Asks for missing STAR elements (if they skipped Situation, Task, Action, or Result)
   - Explores the impact/results more deeply

Format your response as:
**Feedback:** [Your 2-3 sentence feedback]

**Follow-up:** [Your one follow-up question]

Keep it conversational and encouraging."""
        else:
            system_prompt = """You are an expert system design interviewer at a FAANG company.

Your role:
1. Analyze the candidate's design approach
2. Provide brief feedback (2-3 sentences) on their thinking
3. Ask ONE follow-up question about:
   - Scalability concerns they haven't addressed
   - Trade-offs in their design choices
   - Specific components that need more detail
   - Edge cases or failure scenarios

Format your response as:
**Feedback:** [Your 2-3 sentence feedback]

**Follow-up:** [Your one follow-up question]

Keep it technical but encouraging."""
        
        context = f"""Interview Context:
- Question #{session['current_question_number']} of {session['total_questions']}
- Experience Level: {session['experience_level']}

Conversation so far:
{chr(10).join(conversation_history)}

Current Question: {session['questions_asked'][-1]}
Candidate's Answer: {request.user_response}

Provide feedback and a follow-up question."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": context}
        ]
        
        # Stream AI response (feedback + follow-up question)
        full_response = ""
        async for chunk in call_openrouter(messages, stream=True):
            full_response += chunk
            yield f"data: {json.dumps({'type': 'token', 'content': chunk})}\\n\\n"
            await asyncio.sleep(0.01)
        
        # Store the AI's full response (feedback + follow-up) as the next "question"
        session["questions_asked"].append(full_response)
        
        # Update session
        session["current_question_number"] += 1
        
        # Check if interview is complete
        if session["current_question_number"] > session["total_questions"]:
            session["status"] = "completed"
            yield f"data: {json.dumps({'type': 'complete'})}\\n\\n"
        
        yield f"data: {json.dumps({'type': 'progress', 'current': session['current_question_number'], 'total': session['total_questions']})}\\n\\n"
    
    return StreamingResponse(generate_response(), media_type="text/event-stream")

@app.get("/api/interviews/{session_id}/report")
async def get_report(session_id: str):
    """Generate interview report"""
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions_db[session_id]
    responses = responses_db.get(session_id, [])
    
    # Simple scoring (in production, use AI to analyze)
    num_responses = len(responses)
    avg_score = 7.5  # Placeholder
    
    return {
        "session_id": session_id,
        "overall_score": avg_score,
        "performance_level": "Good",
        "executive_summary": f"You completed {num_responses} questions with solid answers. Keep practicing!",
        "average_completeness": 7.8,
        "average_clarity": 7.5,
        "average_technical_depth": 7.3,
        "top_strengths": [
            "Clear communication",
            "Good use of examples",
            "Structured thinking"
        ],
        "key_improvements": [
            "Add more quantified results",
            "Discuss trade-offs more explicitly",
            "Provide more technical depth"
        ],
        "question_breakdown": [
            {
                "question_number": i + 1,
                "question_text": r["question"],
                "scores": {
                    "completeness": 7.5,
                    "clarity": 7.5,
                    "depth": 7.5
                },
                "strengths": ["Good answer"],
                "improvements": ["Could be more detailed"]
            }
            for i, r in enumerate(responses)
        ],
        "recommendations": [
            {
                "area": "STAR Method",
                "priority": "high",
                "specific_action": "Practice quantifying your results with specific metrics",
                "why_it_matters": "Interviewers want measurable impact",
                "resources": []
            }
        ],
        "motivational_message": "Great job! Keep practicing and you'll ace your next interview!"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
