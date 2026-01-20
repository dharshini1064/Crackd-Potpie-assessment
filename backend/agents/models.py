from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import List, Optional

class InterviewType(str, Enum):
    BEHAVIORAL = "behavioral"
    SYSTEM_DESIGN = "system_design"
    TECHNICAL_COMMUNICATION = "technical_communication"

class ExperienceLevel(str, Enum):
    JUNIOR = "junior"  # 0-2 years
    MID = "mid"  # 3-5 years
    SENIOR = "senior"  # 6+ years

class InterviewStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"

class QuestionCategory(str, Enum):
    # Behavioral categories
    LEADERSHIP = "leadership"
    CONFLICT = "conflict_resolution"
    TECHNICAL_CHALLENGE = "technical_challenge"
    TEAMWORK = "teamwork"
    FAILURE = "failure"
    SUCCESS = "success"
    
    # System design categories
    SCALABILITY = "scalability"
    RELIABILITY = "reliability"
    ARCHITECTURE = "architecture"
    DATA_MODELING = "data_modeling"

class InterviewSession(BaseModel):
    session_id: str = Field(..., description="Unique session identifier")
    user_id: str
    interview_type: InterviewType
    experience_level: ExperienceLevel
    focus_areas: List[str] = Field(default_factory=list)
    duration_minutes: int = Field(default=30, ge=15, le=60)
    
    # State tracking
    status: InterviewStatus = InterviewStatus.NOT_STARTED
    current_question_number: int = 0
    total_questions: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Session metadata
    questions_asked: List[str] = Field(default_factory=list)
    topics_covered: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True

class InterviewQuestion(BaseModel):
    question_text: str = Field(..., description="The actual question to ask")
    category: QuestionCategory
    difficulty: int = Field(..., ge=1, le=5, description="1=easy, 5=very hard")
    context: str = Field(..., description="Why this question is being asked")
    
    # For behavioral questions
    star_elements_expected: Optional[List[str]] = Field(
        default=None,
        description="Which STAR elements should be in answer"
    )
    
    # For system design
    key_topics_to_probe: Optional[List[str]] = Field(
        default=None,
        description="Topics to ask follow-ups about"
    )
    
    follow_up_triggers: List[str] = Field(
        default_factory=list,
        description="What in the answer would trigger follow-ups"
    )
    
    model_answer_outline: str = Field(
        ..., 
        description="What a good answer would include"
    )

class STARAnalysis(BaseModel):
    situation_present: bool
    situation_clarity: float = Field(..., ge=0, le=10)
    situation_feedback: str
    
    task_present: bool
    task_clarity: float = Field(..., ge=0, le=10)
    task_feedback: str
    
    action_present: bool
    action_specificity: float = Field(..., ge=0, le=10)
    action_feedback: str
    
    result_present: bool
    result_quantified: bool
    result_impact: float = Field(..., ge=0, le=10)
    result_feedback: str
    
    overall_star_score: float = Field(..., ge=0, le=10)
    missing_elements: List[str]

class SystemDesignAnalysis(BaseModel):
    requirements_gathered: bool
    components_identified: List[str]
    trade_offs_discussed: bool
    scalability_addressed: bool
    specific_technologies_mentioned: List[str]
    depth_score: float = Field(..., ge=0, le=10)
    breadth_score: float = Field(..., ge=0, le=10)
    missing_components: List[str]

class ResponseEvaluation(BaseModel):
    # Quantitative scores
    completeness_score: float = Field(..., ge=0, le=10)
    clarity_score: float = Field(..., ge=0, le=10)
    technical_depth_score: float = Field(..., ge=0, le=10)
    
    # Qualitative analysis
    strengths: List[str] = Field(
        ..., 
        description="Specific things the candidate did well"
    )
    weaknesses: List[str] = Field(
        ..., 
        description="Specific areas for improvement"
    )
    
    # Follow-up logic
    needs_follow_up: bool = Field(
        ..., 
        description="Should we ask a follow-up question?"
    )
    follow_up_questions: List[str] = Field(
        default_factory=list,
        description="Intelligent follow-ups based on response"
    )
    
    # For behavioral interviews (STAR analysis)
    star_analysis: Optional[STARAnalysis] = None
    
    # For system design
    design_analysis: Optional[SystemDesignAnalysis] = None
    
    # Coaching tips
    immediate_feedback: str = Field(
        ..., 
        description="Brief encouraging feedback to show during interview"
    )

class QuestionScore(BaseModel):
    question_text: str
    category: str
    user_response_summary: str
    scores: dict
    strengths: List[str]
    improvements: List[str]

class PerformanceTrend(BaseModel):
    metric: str
    current_score: float
    previous_average: Optional[float]
    trend: str

class ActionableRecommendation(BaseModel):
    priority: str
    area: str
    specific_action: str
    why_it_matters: str
    resources: List[str]

class FinalReport(BaseModel):
    session_id: str
    completed_at: datetime
    
    # Overall performance
    overall_score: float = Field(..., ge=0, le=10)
    performance_level: str
    
    # Summary
    executive_summary: str = Field(
        ..., 
        description="2-3 sentence overview of performance"
    )
    
    # Detailed breakdown
    top_strengths: List[str] = Field(..., max_length=5)
    key_improvements: List[str] = Field(..., max_length=5)
    
    # Question-by-question
    question_breakdown: List[QuestionScore]
    
    # Metrics
    average_completeness: float
    average_clarity: float
    average_technical_depth: float
    star_method_score: Optional[float] = None
    
    # Trends
    performance_trends: List[PerformanceTrend]
    
    # Actionable next steps
    recommendations: List[ActionableRecommendation]
    
    # Encouragement
    motivational_message: str
    
    # Metadata
    interview_type: InterviewType
    experience_level: ExperienceLevel
    duration_minutes: int
    questions_answered: int
