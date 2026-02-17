from beanie import Document, Indexed
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

# 1. GRANULAR METRICS
class SkillMetric(BaseModel):
    name: str 
    score: int
    feedback: str

# 2. BEHAVIORAL ANALYSIS
class BehavioralTrait(BaseModel):
    label: str
    status: str
    observation: str

# 3. THE ENTERPRISE SCORECARD
class Scorecard(BaseModel):
    # Make these OPTIONAL to support old data
    overall_score: int = Field(default=0) 
    recommendation: str
    summary: str
    
    # Old fields (keep these for backward compatibility if needed, or map them)
    technical_score: Optional[int] = 0
    communication_score: Optional[int] = 0
    
    # New Advanced Fields (Default to empty lists)
    skill_breakdown: List[SkillMetric] = []
    behavioral_analysis: List[BehavioralTrait] = []
    
    key_strengths: List[str] = []
    areas_for_improvement: List[str] = []
    
    coaching_tips: List[str] = []

    # Allow extra fields (like 'strengths'/'weaknesses' from old schema) to exist without crashing
    class Config:
        extra = "allow" 

class InterviewMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Interview(Document):
    clerk_id: str = Indexed()
    candidate_id: str
    job_role: str
    status: str = "started"
    transcript: List[InterviewMessage] = []
    scorecard: Optional[Scorecard] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "interviews"

class Candidate(Document):
    clerk_id: str = Indexed(unique=True)
    name: str
    email: str
    resume_text: Optional[str] = None
    resume_filename: Optional[str] = None
    resume_uploaded_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "candidates"