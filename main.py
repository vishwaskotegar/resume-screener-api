from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import Base, engine, get_db, Resume, JobDescription
from schema import AnalysisRequest, AnalysisResponse, JobDescriptionCreate
import database
from file_handler import extract_text_from_pdf, extract_text_from_txt, validate_resume_content
import json
import dotenv
from exceptions import ResumeProcessingError, JobProcessingError, AnalysisError

from slowapi import Limiter
from slowapi.util import get_remote_address



dotenv.load_dotenv()
# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Resume Screener API",
    description="AI-powered resume analysis using LLM",
    version="1.0.0"
)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/")
def index():
    return {
        "status": "running",
        "message" : "use /docs for testing workflow"
    }

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Resume Screener API is running",
        "version": "1.0.0"
    }


# Upload resume endpoint
@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a resume (PDF or TXT).
    Returns resume_id for use in analysis.
    """
    try:
        # Read file bytes
        content_bytes = await file.read()
        
        # Extract text based on file type
        if file.filename.endswith(".pdf"):
            content = extract_text_from_pdf(content_bytes)
        elif file.filename.endswith(".txt"):
            content = extract_text_from_txt(content_bytes)
        else:
            raise ResumeProcessingError("Only PDF and TXT files supported")
        
        # Validate content
        if not validate_resume_content(content):
            raise ResumeProcessingError("Resume file is empty or too short")
        
        # Store in database
        resume = Resume(filename=file.filename, content=content)
        db.add(resume)
        db.commit()
        db.refresh(resume)
        
        return {
            "resume_id": resume.id,
            "filename": file.filename,
            "content_length": len(content),
            "message": "Resume uploaded successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


# Create job description endpoint
@app.post("/create-job")
async def create_job(
    job: JobDescriptionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a job description for analysis.
    Returns job_id for use in analysis.
    """
    try:
        job_desc = JobDescription(
            title=job.title,
            description=job.description
        )
        db.add(job_desc)
        db.commit()
        db.refresh(job_desc)
        
        return {
            "job_id": job_desc.id,
            "title": job.title,
            "description_length": len(job.description),
            "message": "Job description created successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# List resumes endpoint (for testing)
@app.get("/resumes")
def list_resumes(db: Session = Depends(get_db)):
    """List all uploaded resumes"""
    resumes = db.query(Resume).all()
    return {
        "count": len(resumes),
        "resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "created_at": r.created_at
            }
            for r in resumes
        ]
    }


# List jobs endpoint (for testing)
@app.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    """List all job descriptions"""
    jobs = db.query(JobDescription).all()
    return {
        "count": len(jobs),
        "jobs": [
            {
                "id": j.id,
                "title": j.title,
                "created_at": j.created_at
            }
            for j in jobs
        ]
    }

from analysis_service import analyze_resume_against_job
from database import AnalysisResult

# Analysis endpoint
@app.post("/analyze")
@limiter.limit("10/minute")
async def analyze(
    request: Request,
    analysis: AnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze a resume against a job description.
    Requires resume_id and job_id (get these from upload endpoints).
    """
    try:
        # Fetch resume and job from database
        resume = db.query(Resume).filter(Resume.id == analysis.resume_id).first()
        job = db.query(JobDescription).filter(JobDescription.id == analysis.job_id).first()
        
        if not resume or not job:
            raise HTTPException(status_code=404, detail="Resume or job not found")
        
        # Run analysis
        analysis_result = analyze_resume_against_job(
            resume.content,
            job.description
        )
        
        if not analysis_result["success"]:
            raise AnalysisError(f"Analysis failed: {analysis_result['error']}")
        
        matching = analysis_result["matching_result"]
        
        # Store result in database
        result = AnalysisResult(
            resume_id=analysis.resume_id,
            job_id=analysis.job_id,
            match_score=matching.get("match_score", 0),
            matching_skills=json.dumps(matching.get("matching_skills", [])),
            skill_gaps=json.dumps(matching.get("skill_gaps", [])),
            improvement_suggestions=json.dumps(matching.get("improvement_suggestions", [])),
            experience_relevance=matching.get("experience_assessment", "")
        )
        db.add(result)
        db.commit()
        db.refresh(result)
        
        # Return analysis
        return {
            "analysis_id": result.id,
            "match_score": matching.get("match_score", 0),
            "matching_skills": matching.get("matching_skills", []),
            "skill_gaps": matching.get("skill_gaps", []),
            "improvement_suggestions": matching.get("improvement_suggestions", []),
            "experience_assessment": matching.get("experience_assessment", ""),
            "hire_recommendation": matching.get("hire_recommendation", "unknown"),
            "reasoning": matching.get("reasoning", "")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise AnalysisError(str(e))


# Get previous analysis results
@app.get("/analysis/{analysis_id}")
async def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    """Retrieve a previous analysis"""
    result = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        "analysis_id": result.id,
        "match_score": result.match_score,
        "matching_skills": json.loads(result.matching_skills),
        "skill_gaps": json.loads(result.skill_gaps),
        "improvement_suggestions": json.loads(result.improvement_suggestions),
        "experience_assessment": result.experience_relevance,
        "created_at": result.created_at
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)