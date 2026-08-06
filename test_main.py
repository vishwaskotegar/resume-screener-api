import pytest
from fastapi.testclient import TestClient
from main import app
from database import Base, engine, SessionLocal, get_db

# Setup test database
@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            db = SessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


# Tests
def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_upload_resume_txt(client):
    with open("test_resume.txt", "rb") as f:
        response = client.post(
            "/upload-resume",
            files={"file": ("test.txt", f)}
        )
    assert response.status_code == 200
    assert "resume_id" in response.json()


def test_create_job(client):
    response = client.post(
        "/create-job",
        json={
            "title": "Python Developer",
            "description": "Looking for Python developer with 3+ years experience in backend development"
        }
    )
    assert response.status_code == 200
    assert "job_id" in response.json()


def test_list_resumes(client):
    response = client.get("/resumes")
    assert response.status_code == 200
    assert "count" in response.json()