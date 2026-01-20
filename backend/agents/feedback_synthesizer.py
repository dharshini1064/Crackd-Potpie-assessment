from pydantic_ai import Agent
from typing import List, Optional
from .models import (
    FinalReport,
    ResponseEvaluation,
    InterviewSession,
    PerformanceTrend,
    ActionableRecommendation,
    QuestionScore
)
from datetime import datetime

class FeedbackSynthesizerAgent:
    """Generates comprehensive final report after interview completion"""
    
    def __init__(self):
        self.agent = Agent(
            'openrouter/google/gemini-flash-1.5-8b',
            result_type=FinalReport,
            system_prompt=self._get_system_prompt(),
            retries=2
        )
    
    def _get_system_prompt(self) -> str:
        return """You are a senior engineering manager providing interview feedback.

Your goal is to:
1. Give honest but encouraging assessment
2. Provide specific, actionable feedback
3. Help the candidate improve for their next real interview

Feedback Principles:
- Be specific: Don't say "good job", say "Your explanation of the trade-offs between microservices and monolith showed strong architectural thinking"
- Be constructive: Frame improvements as opportunities, not failures
- Be actionable: Give concrete steps they can take
- Be encouraging: Acknowledge effort and progress

Scoring Guidelines:
- 9-10: Interview-ready, would likely pass at target company
- 7-8: Strong foundation, needs minor refinements
- 5-6: Good effort, needs focused practice on specific areas
- 3-4: Significant gaps, needs substantial preparation
- 1-2: Just beginning, needs foundational work

Performance Levels:
- "Excellent" for 8.5-10
- "Good" for 6.5-8.4
- "Needs Work" for below 6.5

Always end with encouragement and a clear path forward."""

    async def generate_report(
        self,
        session: InterviewSession,
        evaluations: List[ResponseEvaluation],
        user_history: Optional[List[dict]] = None
    ) -> FinalReport:
        """Generate comprehensive final report"""
        
        if not evaluations:
            # Return a default report if no evaluations
            return self._create_default_report(session)
        
        # Calculate aggregate scores
        avg_completeness = sum(e.completeness_score for e in evaluations) / len(evaluations)
        avg_clarity = sum(e.clarity_score for e in evaluations) / len(evaluations)
        avg_depth = sum(e.technical_depth_score for e in evaluations) / len(evaluations)
        overall = (avg_completeness + avg_clarity + avg_depth) / 3
        
        # Calculate STAR score if behavioral
        star_score = None
        if session.interview_type.value == "behavioral":
            star_scores = [e.star_analysis.overall_star_score for e in evaluations if e.star_analysis]
            if star_scores:
                star_score = sum(star_scores) / len(star_scores)
        
        # Build context for report generation
        context = f"""Generate a comprehensive interview performance report.

Interview Details:
- Type: {session.interview_type.value}
- Level: {session.experience_level.value}
- Duration: {session.duration_minutes} minutes
- Questions: {len(evaluations)}

Performance Metrics:
- Average Completeness: {avg_completeness:.1f}/10
- Average Clarity: {avg_clarity:.1f}/10
- Average Technical Depth: {avg_depth:.1f}/10
- Overall Score: {overall:.1f}/10
{f"- STAR Method Score: {star_score:.1f}/10" if star_score else ""}

Individual Question Performance:
{self._format_evaluations(evaluations)}

Previous Performance:
{self._format_history(user_history) if user_history else "This is the candidate's first interview"}

Generate a report that:
1. Provides a 2-3 sentence executive_summary of overall performance
2. Lists top 3-5 strengths with specific examples from their responses
3. Lists 3-5 key_improvements with specific examples
4. Creates question_breakdown for each question with scores and feedback
5. Provides 3-5 actionable recommendations with priority (high/medium/low), area, specific_action, why_it_matters, and resources (links to articles/videos)
6. Includes an encouraging motivational_message (2-3 sentences)

Be specific and reference actual things they said in their responses.

Return a structured FinalReport object."""

        result = await self.agent.run(context)
        report = result.data
        
        # Enrich with calculated fields
        report.session_id = session.session_id
        report.completed_at = datetime.utcnow()
        report.average_completeness = avg_completeness
        report.average_clarity = avg_clarity
        report.average_technical_depth = avg_depth
        report.overall_score = overall
        report.star_method_score = star_score
        report.interview_type = session.interview_type
        report.experience_level = session.experience_level
        report.duration_minutes = session.duration_minutes
        report.questions_answered = len(evaluations)
        
        # Determine performance level
        if overall >= 8.5:
            report.performance_level = "Excellent"
        elif overall >= 6.5:
            report.performance_level = "Good"
        else:
            report.performance_level = "Needs Work"
        
        # Add performance trends if history exists
        if user_history:
            report.performance_trends = self._calculate_trends(
                current_score=overall,
                history=user_history
            )
        else:
            report.performance_trends = []
        
        return report
    
    def _format_evaluations(self, evaluations: List[ResponseEvaluation]) -> str:
        """Format evaluation data for prompt"""
        formatted = []
        for i, eval in enumerate(evaluations, 1):
            formatted.append(f"""
Question {i}:
- Completeness: {eval.completeness_score}/10
- Clarity: {eval.clarity_score}/10
- Depth: {eval.technical_depth_score}/10
- Strengths: {', '.join(eval.strengths[:2])}
- Improvements: {', '.join(eval.weaknesses[:2])}
""")
        return '\n'.join(formatted)
    
    def _format_history(self, history: List[dict]) -> str:
        """Format user's historical performance"""
        if not history:
            return "No previous interviews"
        
        recent = history[-3:]  # Last 3 interviews
        formatted = []
        for h in recent:
            formatted.append(f"- {h.get('date', 'Unknown date')}: Score {h.get('overall_score', 0)}/10")
        return '\n'.join(formatted)
    
    def _calculate_trends(
        self, 
        current_score: float, 
        history: List[dict]
    ) -> List[PerformanceTrend]:
        """Calculate performance trends over time"""
        trends = []
        
        if len(history) >= 2:
            previous_avg = sum(h.get('overall_score', 0) for h in history[-3:]) / len(history[-3:])
            delta = current_score - previous_avg
            
            trend = PerformanceTrend(
                metric="Overall Interview Performance",
                current_score=current_score,
                previous_average=previous_avg,
                trend="improving" if delta > 0.5 else "stable" if abs(delta) <= 0.5 else "declining"
            )
            trends.append(trend)
        
        return trends
    
    def _create_default_report(self, session: InterviewSession) -> FinalReport:
        """Create a default report when no evaluations are available"""
        return FinalReport(
            session_id=session.session_id,
            completed_at=datetime.utcnow(),
            overall_score=0.0,
            performance_level="Incomplete",
            executive_summary="Interview was not completed. No responses were recorded.",
            top_strengths=[],
            key_improvements=["Complete the interview to receive feedback"],
            question_breakdown=[],
            average_completeness=0.0,
            average_clarity=0.0,
            average_technical_depth=0.0,
            star_method_score=None,
            performance_trends=[],
            recommendations=[],
            motivational_message="Don't worry! Try again when you're ready. Practice makes perfect!",
            interview_type=session.interview_type,
            experience_level=session.experience_level,
            duration_minutes=session.duration_minutes,
            questions_answered=0
        )
