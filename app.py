import streamlit as st
import requests

API_BASE = "https://resume-screener-api-production.up.railway.app"

st.set_page_config(page_title="Resume Screener", page_icon="📄", layout="centered")

st.title("📄 AI Resume Screener")
st.write("Upload a resume, paste a job description, and get an AI-powered match analysis.")

st.header("1. Upload your resume")
resume_file = st.file_uploader("Resume (PDF or TXT)", type=["pdf", "txt"])

st.header("2. Paste the job description")
job_title = st.text_input("Job title", placeholder="e.g. Backend Engineer")
job_description = st.text_area(
    "Job description",
    height=200,
    placeholder="Paste the full job description here..."
)

st.header("3. Analyze")

if st.button("Analyze match", type="primary"):
    # Basic validation before we call the API
    if resume_file is None:
        st.error("Please upload a resume first.")
    elif not job_title or not job_description:
        st.error("Please fill in both the job title and description.")
    else:
        try:
            with st.spinner("Analyzing... this takes a few seconds"):
                # 1. Upload the resume
                files = {"file": (resume_file.name, resume_file.getvalue())}
                upload_resp = requests.post(f"{API_BASE}/upload-resume", files=files)
                upload_resp.raise_for_status()
                resume_id = upload_resp.json()["resume_id"]

                # 2. Create the job
                job_payload = {"title": job_title, "description": job_description}
                job_resp = requests.post(f"{API_BASE}/create-job", json=job_payload)
                job_resp.raise_for_status()
                job_id = job_resp.json()["job_id"]

                # 3. Run the analysis
                analyze_payload = {"resume_id": resume_id, "job_id": job_id}
                analyze_resp = requests.post(f"{API_BASE}/analyze", json=analyze_payload)
                analyze_resp.raise_for_status()
                result = analyze_resp.json()

            # If we got here, it worked - show results (next step)
            st.session_state["result"] = result

        except requests.exceptions.RequestException as e:
            st.error(f"Something went wrong talking to the API: {e}")

# Show results if we have them
if "result" in st.session_state:
    result = st.session_state["result"]

    st.divider()
    st.header("Results")

    # Match score as a big metric
    score = result.get("match_score", 0)
    st.metric("Match Score", f"{score}/100")
    st.progress(score / 100)

    # Hire recommendation
    rec = result.get("hire_recommendation", "unknown")
    st.write(f"**Recommendation:** {rec}")

    # Two columns: matching skills vs gaps
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("✅ Matching skills")
        for skill in result.get("matching_skills", []):
            st.write(f"- {skill}")
    with col2:
        st.subheader("❌ Skill gaps")
        for gap in result.get("skill_gaps", []):
            st.write(f"- {gap}")

    # Suggestions
    st.subheader("💡 Suggestions to improve")
    for tip in result.get("improvement_suggestions", []):
        st.write(f"- {tip}")