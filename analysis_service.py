from prompts import (
    create_skill_extraction_chain,
    create_job_requirements_chain,
    create_matching_analysis_chain
)
import json
import re


def clean_json_response(text: str) -> dict:
    """Extract JSON from LLM response (handles markdown formatting)"""
    try:
        # Try direct parse first
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        
        # Try to extract raw JSON object
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(0))
        
        raise ValueError(f"Could not parse JSON from response: {text}")


def analyze_resume_against_job(resume_content: str, job_description: str) -> dict:
    """
    Main analysis function. Returns comprehensive match analysis.
    """
    try:
        # Step 1: Extract skills from resume
        skill_chain = create_skill_extraction_chain()
        resume_analysis_raw = skill_chain.invoke(input={"resume_content" : resume_content})
        resume_analysis = clean_json_response(str(resume_analysis_raw.content))
        
        # Step 2: Extract requirements from job
        job_chain = create_job_requirements_chain()
        job_analysis_raw = job_chain.invoke(input={"job_description":job_description})
        job_analysis = clean_json_response(job_analysis_raw.content)
        
        # Step 3: Run matching analysis
        matching_chain = create_matching_analysis_chain()
        matching_input = {
            "resume_skills": json.dumps(resume_analysis),
            "job_requirements": json.dumps(job_analysis),
            "resume_experience": resume_analysis.get("years_experience", 0),
            "job_experience": job_analysis.get("experience_required", 0)
        }
        matching_analysis_raw = matching_chain.invoke(matching_input)
        matching_analysis = clean_json_response(matching_analysis_raw.content)
        
        return {
            "success": True,
            "resume_analysis": resume_analysis,
            "job_analysis": job_analysis,
            "matching_result": matching_analysis
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }