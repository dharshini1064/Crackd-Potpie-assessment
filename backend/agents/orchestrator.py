from typing import Dict, Any
from datetime import datetime
from .models import InterviewSession, InterviewType, InterviewStatus
from .question_generator import QuestionGeneratorAgent
from .response_evaluator import ResponseEvaluatorAgent

class InterviewOrchestrator:
    """Manages the overall interview flow, timing, and state"""
    
    def __init__(self, session: InterviewSession):
        self.session = session
        self.question_generator = QuestionGeneratorAgent()
        self.response_evaluator = ResponseEvaluatorAgent()
        
    async def start_interview(self) -> str:
        """Initialize interview and generate first question"""
        self.session.status = InterviewStatus.IN_PROGRESS
        self.session.started_at = datetime.utcnow()
        
        # Determine total questions based on duration
        self.session.total_questions = self._calculate_question_count()
        
        # Generate opening question
        first_question = await self.question_generator.generate_opening_question(
            interview_type=self.session.interview_type,
            experience_level=self.session.experience_level,
            focus_areas=self.session.focus_areas
        )
        
        self.session.current_question_number = 1
        self.session.questions_asked.append(first_question.question_text)
        
        return first_question.question_text
    
    def _calculate_question_count(self) -> int:
        """Determine how many questions to ask based on interview length"""
        if self.session.interview_type == InterviewType.BEHAVIORAL:
            # Behavioral: 5-7 minutes per question with follow-ups
            return max(3, self.session.duration_minutes // 6)
        elif self.session.interview_type == InterviewType.SYSTEM_DESIGN:
            # System design: Usually 1-2 problems
            return 1 if self.session.duration_minutes <= 30 else 2
        else:  # Technical communication
            # Multiple concepts to explain
            return max(2, self.session.duration_minutes // 10)
    
    async def process_response(
        self, 
        user_response: str, 
        current_question: str
    ) -> Dict[str, Any]:
        """Process user's answer and decide next action"""
        
        # Evaluate the response
        evaluation = await self.response_evaluator.evaluate_response(
            question=current_question,
            response=user_response,
            interview_type=self.session.interview_type,
            experience_level=self.session.experience_level
        )
        
        # Decide: follow-up or move to next question?
        if evaluation.needs_follow_up and len(evaluation.follow_up_questions) > 0:
            next_question = evaluation.follow_up_questions[0]
            action = "follow_up"
        elif self.session.current_question_number < self.session.total_questions:
            next_question_obj = await self.question_generator.generate_next_question(
                session_context=self.session,
                previous_responses=[user_response]
            )
            next_question = next_question_obj.question_text
            self.session.current_question_number += 1
            action = "next_question"
        else:
            next_question = None
            action = "complete"
            await self._complete_interview()
        
        return {
            "action": action,
            "next_question": next_question,
            "evaluation": evaluation,
            "progress": {
                "current": self.session.current_question_number,
                "total": self.session.total_questions
            }
        }
    
    async def _complete_interview(self):
        """Mark interview as complete"""
        self.session.status = InterviewStatus.COMPLETED
        self.session.completed_at = datetime.utcnow()
