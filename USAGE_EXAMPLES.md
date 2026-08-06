# Resume Screener API - Usage Examples

## Quick Start with cURL

### 1. Health Check

```cmd
curl https://your-api.railway.app/health
```

### 2. Upload a Resume

```cmd
curl -X POST https://your-api.railway.app/upload-resume -F "file=@your_resume.pdf"

:: Response:
:: { "resume_id": 1, "filename": "your_resume.pdf", "message": "Resume uploaded successfully" }
```

### 3. Create Job Description

```cmd
curl -X POST https://your-api.railway.app/create-job -H "Content-Type: application/json" -d "{\"title\": \"Senior Backend Engineer\", \"description\": \"5+ years Python, FastAPI, microservices. AWS and Docker required.\"}"

:: Response:
:: { "job_id": 1, "title": "Senior Backend Engineer", "message": "Job description created successfully" }
```

### 4. Run Analysis

```cmd
curl -X POST https://your-api.railway.app/analyze -H "Content-Type: application/json" -d "{\"resume_id\": 1, \"job_id\": 1}"

:: Response:
:: { "analysis_id": 1, "match_score": 85, "matching_skills": ["Python","FastAPI","PostgreSQL","Docker","AWS"], "skill_gaps": ["Kubernetes","Rust"], "hire_recommendation": "yes" }
```

## Python Client Example

```python
import requests
import json

BASE_URL = "https://your-api.railway.app"

# 1. Upload resume
with open("resume.pdf", "rb") as f:
    resp = requests.post(
        f"{BASE_URL}/upload-resume",
        files={"file": f}
    )
    resume_id = resp.json()["resume_id"]

# 2. Create job
job_data = {
    "title": "Backend Engineer",
    "description": "5+ years Python, FastAPI, PostgreSQL"
}
resp = requests.post(
    f"{BASE_URL}/create-job",
    json=job_data
)
job_id = resp.json()["job_id"]

# 3. Analyze
analysis_data = {
    "resume_id": resume_id,
    "job_id": job_id
}
resp = requests.post(
    f"{BASE_URL}/analyze",
    json=analysis_data
)
result = resp.json()

print(f"Match Score: {result['match_score']}")
print(f"Matching Skills: {result['matching_skills']}")
print(f"Skill Gaps: {result['skill_gaps']}")
```
