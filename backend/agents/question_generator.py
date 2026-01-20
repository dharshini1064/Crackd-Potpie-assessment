from pydantic_ai import Agent
from typing import List
from .models import (
    InterviewQuestion, 
    InterviewType, 
    ExperienceLevel,
    InterviewSession,
    QuestionCategory
)
import os

# Question database
BEHAVIORAL_QUESTIONS = {
    "junior": [
        "Tell me about a time you had to learn a new technology quickly for a project.",
        "Describe a bug you found that was particularly difficult to track down.",
        "Give me an example of when you had to ask for help on a technical problem.",
        "Tell me about a project where you had to work with a team member who had different ideas.",
        "Describe a situation where you had to debug code written by someone else.",
    ],
    "mid": [
        "Tell me about a time you had to make a trade-off between speed and quality.",
        "Describe a situation where you disagreed with a technical decision and how you handled it.",
        "Give me an example of a project where you had to balance multiple stakeholders.",
        "Tell me about a time when you had to refactor legacy code.",
        "Describe how you handled a situation where requirements changed mid-project.",
    ],
    "senior": [
        "Tell me about a time you led a technical initiative that failed and what you learned.",
        "Describe how you mentored a junior engineer through a challenging technical problem.",
        "Give me an example of when you had to make an architectural decision with incomplete information.",
        "Tell me about a time you had to convince your team to adopt a new technology or practice.",
        "Describe a situation where you had to make a decision that affected the entire engineering organization.",
    ]
}

SYSTEM_DESIGN_PROBLEMS = {
    "junior": [
        "Design a URL shortener like bit.ly",
        "Design a simple chat application",
        "Design a rate limiter for an API",
        "Design a basic key-value store",
    ],
    "mid": [
        "Design Twitter's news feed",
        "Design a notification system that handles millions of users",
        "Design Dropbox's file syncing mechanism",
        "Design a web crawler",
        "Design Instagram's photo storage and delivery system",
    ],
    "senior": [
        "Design YouTube's video streaming infrastructure",
        "Design a distributed cache system like Redis",
        "Design Uber's backend with surge pricing and real-time matching",
        "Design a global CDN",
        "Design Netflix's recommendation system",
    ]
}

class QuestionGeneratorAgent:
    """Generates contextually relevant questions and intelligent follow-ups"""
    
    def __init__(self):
        self.agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=InterviewQuestion,
            system_prompt=self._get_system_prompt(),
            retries=3
        )
    
    def _get_system_prompt(self) -> str:
        return """You are an expert technical interviewer at a FAANG company.

Your role is to generate thoughtful, realistic interview questions that:
1. Match the candidate's experience level (junior/mid/senior)
2. Are commonly asked at top tech companies
3. Have clear evaluation criteria
4. Allow for intelligent follow-up questions

For behavioral questions:
- Use the STAR method framework
- Ask about real situations, not hypotheticals
- Focus on technical challenges, team dynamics, and impact

For system design questions:
- Start with real-world systems (Twitter, Uber, Netflix, etc.)
- Include scale requirements
- Allow for open-ended discussion

Generate questions that are clear, specific, and directly relevant to the role."""

    async def generate_opening_question(
        self,
        interview_type: InterviewType,
        experience_level: ExperienceLevel,
        focus_areas: List[str]
    ) -> InterviewQuestion:
        """Generate the first question of the interview"""
        
        # Use curated questions for consistency
        if interview_type == InterviewType.BEHAVIORAL:
            question_text = BEHAVIORAL_QUESTIONS[experience_level.value][0]
            category = QuestionCategory.TECHNICAL_CHALLENGE
        elif interview_type == InterviewType.SYSTEM_DESIGN:
            question_text = SYSTEM_DESIGN_PROBLEMS[experience_level.value][0]
            category = QuestionCategory.ARCHITECTURE
        else:
            question_text = "Explain what happens when you type a URL into a browser and press Enter. Explain it as if I'm a product manager with no technical background."
            category = QuestionCategory.TECHNICAL_CHALLENGE
        
        prompt = f"""Generate a structured InterviewQuestion object for this question:

Question: "{question_text}"

Interview Type: {interview_type.value}
Experience Level: {experience_level.value}
Focus Areas: {', '.join(focus_areas) if focus_areas else 'general'}

Provide:
- category: {category.value}
- difficulty: appropriate for {experience_level.value} (1-5 scale)
- context: why this question is being asked
- star_elements_expected or key_topics_to_probe (depending on type)
- follow_up_triggers: what would prompt follow-up questions
- model_answer_outline: what a strong answer would include

Return a complete InterviewQuestion object."""

        result = await self.agent.run(prompt)
        return result.data
    
    async def generate_next_question(
        self,
        session_context: InterviewSession,
        previous_responses: List[str]
    ) -> InterviewQuestion:
        """Generate the next main question, avoiding repetition"""
        
        # Get next question from database
        asked_count = len(session_context.questions_asked)
        
        if session_context.interview_type == InterviewType.BEHAVIORAL:
            questions_pool = BEHAVIORAL_QUESTIONS[session_context.experience_level.value]
            if asked_count < len(questions_pool):
                question_text = questions_pool[asked_count]
                category = self._infer_category(question_text)
            else:
                question_text = questions_pool[-1]  # Fallback
                category = QuestionCategory.TECHNICAL_CHALLENGE
                
        elif session_context.interview_type == InterviewType.SYSTEM_DESIGN:
            questions_pool = SYSTEM_DESIGN_PROBLEMS[session_context.experience_level.value]
            if asked_count < len(questions_pool):
                question_text = questions_pool[asked_count]
            else:
                question_text = questions_pool[-1]
            category = QuestionCategory.ARCHITECTURE
        else:
            technical_concepts = [
                "Explain how HTTPS encryption works",
                "Explain the difference between SQL and NoSQL databases",
                "Explain what Docker containers are and why they're useful",
            ]
            question_text = technical_concepts[min(asked_count, len(technical_concepts) - 1)]
            category = QuestionCategory.TECHNICAL_CHALLENGE
        
        prompt = f"""Generate a structured InterviewQuestion object for this question:

Question: "{question_text}"

Context:
- Interview Type: {session_context.interview_type.value}
- Experience Level: {session_context.experience_level.value}
- Questions already asked: {asked_count}
- This is question #{session_context.current_question_number + 1}

Provide complete InterviewQuestion details including category, difficulty, context, and evaluation criteria.

Return a complete InterviewQuestion object."""

        result = await self.agent.run(prompt)
        return result.data
    
    def _infer_category(self, question_text: str) -> QuestionCategory:
        """Infer question category from text"""
        question_lower = question_text.lower()
        
        if "disagree" in question_lower or "conflict" in question_lower:
            return QuestionCategory.CONFLICT
        elif "lead" in question_lower or "mentor" in question_lower:
            return QuestionCategory.LEADERSHIP
        elif "team" in question_lower:
            return QuestionCategory.TEAMWORK
        elif "fail" in question_lower:
            return QuestionCategory.FAILURE
        else:
            return QuestionCategory.TECHNICAL_CHALLENGE
