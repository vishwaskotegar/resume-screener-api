# Resume Screener API

AI-powered resume analysis using LLM and semantic matching. Analyzes resumes against job descriptions and returns detailed match scores, skill gaps, and improvement suggestions.

## Live Demo

**API Endpoint:** [https://resume-screener-api-production.up.railway.app](https://resume-screener-api-production.up.railway.app)

**Interactive Docs:** [https://resume-screener-api-production.up.railway.app](https://resume-screener-api-production.up.railway.app/docs)

## Features

- 📄 **Resume Upload**: Support for PDF and TXT formats
- 🤖 **AI-Powered Analysis**: Uses OpenAI GPT-4 with LangChain
- 🎯 **Match Scoring**: Quantified resume-to-job fit (0-100)
- 🛠️ **Skill Gap Analysis**: Identifies missing skills and experience
- 💡 **Improvement Suggestions**: Actionable steps to improve match
- 📊 **Persistent Storage**: SQLite database for analysis history
- 🚀 **Production Ready**: Deployed on Railway with auto-scaling

## Architecture

```
┌─────────────────────┐
│   Frontend/Client   │
└──────────┬──────────┘
           │
┌──────────▼──────────────────┐
│   FastAPI Backend           │
│  - File upload              │
│  - Request validation       │
│  - Response formatting      │
└──────────┬──────────────────┘
           │
┌──────────▼──────────────────┐
│   LangChain + LLM Pipeline  │
│  - Skill extraction         │
│  - Requirements parsing     │
│  - Match analysis           │
└──────────┬──────────────────┘
           │
┌──────────▼──────────────────┐
│   OpenAI GPT-4 API          │
│  - Resume understanding     │
│  - Job requirement parsing  │
│  - Match reasoning          │
└──────────┬──────────────────┘
           │
┌──────────▼──────────────────┐
│   SQLite Database           │
│  - Resumes                  │
│  - Job descriptions         │
│  - Analysis results         │
└─────────────────────────────┘
```

## API Endpoints

### 1. Health Check

```http
GET /health

Response:
{
  "status": "healthy",
  "message": "Resume Screener API is running",
  "version": "1.0.0"
}
```

### 2. Upload Resume

```http
POST /upload-resume

Content-Type: multipart/form-data
Body: file (PDF or TXT)

Response:
{
  "resume_id": 1,
  "filename": "john_doe_resume.pdf",
  "content_length": 2500,
  "message": "Resume uploaded successfully"
}
```

### 3. Create Job Description

```http
POST /create-job

Content-Type: application/json
Body: {
  "title": "Senior Backend Engineer",
  "description": "Looking for 5+ years Python experience..."
}

Response:
{
  "job_id": 1,
  "title": "Senior Backend Engineer",
  "description_length": 450,
  "message": "Job description created successfully"
}
```

### 4. Analyze Resume

```http
POST /analyze

Content-Type: application/json
Body: {
  "resume_id": 1,
  "job_id": 1
}

Response:
{
  "analysis_id": 1,
  "match_score": 78,
  "matching_skills": ["Python", "FastAPI", "SQL", "Docker"],
  "skill_gaps": ["Kubernetes", "AWS"],
  "improvement_suggestions": [
    "Add Kubernetes experience to resume",
    "Highlight AWS projects"
  ],
  "experience_assessment": "5 years of relevant backend experience",
  "hire_recommendation": "yes",
  "reasoning": "Strong match for seniority level and core skills"
}
```

## Tech Stack

- **Backend Framework:** FastAPI
- **LLM Orchestration:** LangChain
- **LLM Provider:** OpenAI (GPT-4o-mini)
- **Database:** SQLite + SQLAlchemy ORM
- **File Processing:** pdfplumber
- **Deployment:** Railway.app
- **Testing:** pytest
- **Containerization:** Docker

## Installation & Local Development

### Prerequisites

- Python 3.11+
- OpenAI API key

### Setup

```cmd
:: Clone repository
git clone <repo-url>
cd resume-screener-api

:: Create the virtual environment and install dependencies from pyproject.toml
uv venv
.venv\Scripts\activate
uv sync

:: Create .env file (see below - create it in your editor, not via terminal)

:: Run migrations / create tables
uv run python -c "from database import Base, engine; Base.metadata.create_all(bind=engine)"

:: Start server
uv run python main.py
:: Server running at http://localhost:8000
```

**Create the `.env` file** in your editor (VS Code / Notepad) in the project folder, with this content:

```
OPENAI_API_KEY=sk-your-key-here
DATABASE_URL=sqlite:///./resume_screener.db
```

(On Windows, don't create `.env` via `echo` in cmd - editors handle it cleanly and avoid stray spaces or encoding issues.)

### Running Tests

```cmd
uv run pytest test_main.py -v
```

## Usage Examples

### Example 1: Complete Workflow

On Windows, the cleanest way to run the full workflow is the **Python client** below (it avoids cmd's quote-escaping and doesn't need `jq`). Save it as `test_workflow.py` and run `uv run python test_workflow.py`:

```python
import requests

BASE = "http://localhost:8000"

# 1. Upload resume
with open("resume.pdf", "rb") as f:
    resume_id = requests.post(f"{BASE}/upload-resume", files={"file": f}).json()["resume_id"]

# 2. Create job
job_id = requests.post(f"{BASE}/create-job", json={
    "title": "Backend Engineer",
    "description": "5+ years Python, FastAPI, PostgreSQL"
}).json()["job_id"]

# 3. Analyze
result = requests.post(f"{BASE}/analyze", json={"resume_id": resume_id, "job_id": job_id}).json()
print(result)
```

(If you'd rather use curl directly in cmd, run the three calls one at a time from the earlier examples and copy the `resume_id` / `job_id` by hand from each response - cmd has no clean equivalent of the Linux `$(...)` + `jq` capture used on Mac/Linux.)

## Performance & Costs

- **Analysis time:** ~3-5 seconds per resume
- **OpenAI API cost:** ~$0.03 per analysis (with GPT-3.5-turbo)
- **Database:** Stores unlimited analyses (SQLite file-based)

## Future Enhancements

- [ ] Batch resume analysis
- [ ] Comparison reports (multiple candidates)
- [ ] Resume formatting suggestions
- [ ] Interview question generator
- [ ] Salary prediction based on match
- [ ] Email notifications
- [ ] User authentication & personal dashboards
- [ ] Support for multiple resume formats (DOCX, JSON)
- [ ] Real-time analysis with WebSockets
- [ ] Analytics dashboard
- [ ] PostgreSQL for production scalability

## Deployment

### Railway.app (Current)

- Auto-deploys from GitHub
- Environment variables in Railway dashboard
- Free tier includes 500 runtime hours/month
- Upgrade to paid for more

### Other Options

- Heroku (using Procfile)
- AWS Lambda + RDS
- Docker on any VPS

## API Rate Limits

- 10 analyses per minute (to protect OpenAI costs)
- 100 resume uploads per day
- 100 job creations per day

## Error Handling

All errors return JSON with status code and message:

```json
{
  "detail": "Resume or job not found"
}
```

Common status codes:

- 200: Success
- 400: Invalid request
- 404: Resource not found
- 500: Server error

## Contributing

Contributions welcome! Please:

1. Fork repository
2. Create feature branch
3. Add tests
4. Submit pull request

## Author

Built as a portfolio project demonstrating:

- Backend API design (FastAPI)
- LLM integration (LangChain + OpenAI)
- Database design (SQLAlchemy)
- Deployment (Docker + Railway)
- Production best practices (testing, error handling, validation)
