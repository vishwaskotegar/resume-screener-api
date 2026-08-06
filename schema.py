from pydantic import BaseModel, Field, validator
from typing import List
from datetime import datetime


class ResumeUpload(BaseModel):
    filename: str
    content: str


class JobDescriptionCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=50, max_length=5000)
    
    @validator('description')
    def description_not_empty(cls, v):
        if len(v.strip()) < 50:
            raise ValueError('Description must be at least 50 characters')
        return v


class AnalysisRequest(BaseModel):
    resume_id: int
    job_id: int


class AnalysisResponse(BaseModel):
    id: int
    match_score: int
    matching_skills: List[str]
    skill_gaps: List[str]
    improvement_suggestions: List[str]
    experience_relevance: str
    created_at: datetime


class HealthCheck(BaseModel):
    status: str
    message: str