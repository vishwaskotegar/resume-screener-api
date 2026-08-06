from langchain_core.prompts import PromptTemplate

from langchain_openai import ChatOpenAI
import json

# Initialize LLM
def get_llm():
    return ChatOpenAI(
        model="gpt-4o-mini",  # Or gpt-3.5-turbo for cheaper testing
        temperature=0.7,
        api_key=None  # Will read from OPENAI_API_KEY env var
    )


# Prompt 1: Extract key skills from resume
SKILL_EXTRACTION_PROMPT = PromptTemplate(
    input_variables=["resume_content"],
    template="""You are a professional resume analyst. Extract ALL technical and soft skills from this resume.

RESUME:
{resume_content}

Return a JSON object with this structure ONLY (no other text):
{{
  "technical_skills": ["skill1", "skill2", ...],
  "soft_skills": ["skill1", "skill2", ...],
  "years_experience": <number>,
  "experience_summary": "Brief summary of experience"
}}"""
)


# Prompt 2: Extract key requirements from job description
JOB_REQUIREMENTS_PROMPT = PromptTemplate(
    input_variables=["job_description"],
    template="""You are a job analyst. Extract key requirements from this job description.

JOB DESCRIPTION:
{job_description}

Return a JSON object with this structure ONLY (no other text):
{{
  "required_skills": ["skill1", "skill2", ...],
  "nice_to_have_skills": ["skill1", "skill2", ...],
  "experience_required": <number>,
  "key_responsibilities": ["resp1", "resp2", ...],
  "seniority_level": "junior|mid|senior"
}}"""
)


# Prompt 3: Main matching analysis
MATCHING_ANALYSIS_PROMPT = PromptTemplate(
    input_variables=["resume_skills", "job_requirements", "resume_experience", "job_experience"],
    template="""You are an expert hiring manager. Analyze the match between a resume and a job.

RESUME SKILLS: {resume_skills}
RESUME EXPERIENCE (years): {resume_experience}

JOB REQUIRED SKILLS: {job_requirements}
JOB REQUIRED EXPERIENCE (years): {job_experience}

Analyze and return ONLY this JSON structure (no other text):
{{
  "match_score": <0-100>,
  "matching_skills": ["skill1", "skill2", ...],
  "skill_gaps": ["skill1", "skill2", ...],
  "experience_assessment": "Brief assessment",
  "improvement_suggestions": [
    "action1 to improve match",
    "action2 to improve match",
    ...
  ],
  "hire_recommendation": "strong_yes|yes|maybe|no",
  "reasoning": "Brief explanation"
}}"""
)


# Chain builders
def create_skill_extraction_chain():
    llm = get_llm()
    return SKILL_EXTRACTION_PROMPT | llm


def create_job_requirements_chain():
    llm = get_llm()
    return JOB_REQUIREMENTS_PROMPT | llm


def create_matching_analysis_chain():
    llm = get_llm()
    return MATCHING_ANALYSIS_PROMPT | llm