from pydantic_ai import Agent
from .models import (
    ResponseEvaluation,
    STARAnalysis,
    SystemDesignAnalysis,
    InterviewType,
    ExperienceLevel
)

class ResponseEvaluatorAgent:
    """Analyzes user responses and decides on follow-up questions"""
    
    def __init__(self):
        self.behavioral_agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=ResponseEvaluation,
            system_prompt=self._get_behavioral_prompt()
        )
        
        self.system_design_agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=ResponseEvaluation,
            system_prompt=self._get_system_design_prompt()
        )
        
        self.star_agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=STARAnalysis,
            system_prompt="Analyze this response for STAR method completeness. Be thorough and specific."
        )
        
        self.design_agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=SystemDesignAnalysis,
            system_prompt="Analyze this system design response for completeness and depth."
        )
    
    def _get_behavioral_prompt(self) -> str:
        return """You are an expert interviewer evaluating behavioral responses using the STAR method.

STAR Framework:
- Situation: Clear context and background
- Task: Specific responsibility or challenge
- Action: Detailed steps taken (focus on "I" not "we")
- Result: Quantified outcome and impact

Evaluation Guidelines:
- Award high scores (8-10) when all STAR elements are present with specifics
- Award medium scores (5-7) when most elements present but lacking detail
- Award low scores (1-4) when vague or missing key elements

Follow-up Questions:
- Generate follow-ups to probe missing STAR elements
- Ask for quantified results if not provided
- Probe for specific actions ("you" vs "team")
- Request more context if situation is unclear

Be encouraging but honest. Give specific, actionable feedback.

IMPORTANT: Set needs_follow_up to true if any STAR element is missing or vague."""

    def _get_system_design_prompt(self) -> str:
        return """You are a senior engineer evaluating system design responses.

Evaluation Criteria:
1. Requirements Gathering: Did they ask clarifying questions?
2. High-Level Design: Clear architecture overview?
3. Component Breakdown: Detailed explanation of each part?
4. Trade-off Analysis: Discussed pros/cons of choices?
5. Scalability: Considered scale, performance, reliability?
6. Technical Depth: Specific technologies and why?

Score highly when:
- Candidate asks clarifying questions about scale, requirements
- Provides clear architecture with justification
- Discusses trade-offs (CAP theorem, SQL vs NoSQL, etc.)
- Shows depth on specific components

Follow-up Questions:
- Probe on specific technology choices: "Why X over Y?"
- Ask about failure scenarios: "What if this component fails?"
- Scale questions: "How would this handle 10x traffic?"
- Monitoring: "How would you know if this is working?"

Be technical but supportive. Encourage deeper thinking.

IMPORTANT: Set needs_follow_up to true if they haven't discussed trade-offs, scalability, or specific technologies."""

    async def evaluate_response(
        self,
        question: str,
        response: str,
        interview_type: InterviewType,
        experience_level: ExperienceLevel
    ) -> ResponseEvaluation:
        """Evaluate user's response and generate follow-ups"""
        
        # Choose appropriate agent
        agent = (self.behavioral_agent if interview_type == InterviewType.BEHAVIORAL 
                else self.system_design_agent)
        
        prompt = f"""Evaluate this interview response:

Question: {question}

Candidate Response: {response}

Candidate Level: {experience_level.value}

Provide:
1. Scores for completeness (0-10), clarity (0-10), technical_depth (0-10)
2. Specific strengths (what they did well) - list 2-4 items
3. Specific weaknesses/areas for improvement - list 2-4 items
4. Whether follow-up questions are needed (true/false)
5. If needed, 1-2 intelligent follow-up questions
6. Brief encouraging immediate_feedback (1-2 sentences to show the candidate)

Be specific in your feedback. Instead of "good explanation", say "Your explanation of the database choice clearly outlined the trade-offs between consistency and availability."

Return a structured ResponseEvaluation object."""

        result = await agent.run(prompt)
        evaluation = result.data
        
        # Add STAR analysis for behavioral interviews
        if interview_type == InterviewType.BEHAVIORAL:
            evaluation.star_analysis = await self._analyze_star(response)
        
        # Add design analysis for system design
        if interview_type == InterviewType.SYSTEM_DESIGN:
            evaluation.design_analysis = await self._analyze_design(response)
        
        return evaluation
    
    async def _analyze_star(self, response: str) -> STARAnalysis:
        """Deep STAR method analysis"""
        
        prompt = f"""Analyze this behavioral interview response for STAR method completeness:

Response: {response}

For each STAR element, determine:
- Is it present? (true/false)
- How clear/specific is it? (0-10 score)
- Specific feedback on what's good or missing

Situation: Is there clear context about when/where this happened?
Task: Is the specific challenge or responsibility defined?
Action: Are the candidate's specific actions detailed? (Look for "I" not "we")
Result: Is there a quantified outcome? Impact mentioned?

Calculate an overall_star_score (0-10) and list missing_elements.

Return a complete STARAnalysis object."""

        result = await self.star_agent.run(prompt)
        return result.data
    
    async def _analyze_design(self, response: str) -> SystemDesignAnalysis:
        """Deep system design analysis"""
        
        prompt = f"""Analyze this system design response:

Response: {response}

Evaluate:
- requirements_gathered: Did they ask about scale, users, requirements? (true/false)
- components_identified: List the components they mentioned (e.g., ["API", "Database", "Cache"])
- trade_offs_discussed: Did they discuss pros/cons of choices? (true/false)
- scalability_addressed: Did they consider how to scale? (true/false)
- specific_technologies_mentioned: List specific techs (e.g., ["PostgreSQL", "Redis", "Nginx"])
- depth_score: How deep did they go on technical details? (0-10)
- breadth_score: How many aspects did they cover? (0-10)
- missing_components: What key components did they miss? (e.g., ["Load Balancer", "Monitoring"])

Return a complete SystemDesignAnalysis object."""

        result = await self.design_agent.run(prompt)
        return result.data
