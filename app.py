from dotenv import load_dotenv
import streamlit as st
import os
import pdfplumber
import google.generativeai as genai

# ------------------------
# Load environment variables
# ------------------------
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ------------------------
# Extract text from PDF
# ------------------------
def extract_pdf_text(uploaded_file):
    if uploaded_file is not None:
        text = ""
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    else:
        raise FileNotFoundError("No file uploaded")

# ------------------------
# Detect if job is technical
# ------------------------
def detect_job_type(job_description):
    tech_keywords = [
        "developer", "engineer", "software", "data", "machine learning", "ai",
        "python", "java", "cloud", "frontend", "backend", "cybersecurity"
    ]
    jd_lower = job_description.lower()
    return "technical" if any(word in jd_lower for word in tech_keywords) else "non-technical"

# ------------------------
# Generate AI response using Gemini
# ------------------------
def get_gemini_response(job_desc, resume_text, prompt):
    combined_prompt = f"{prompt}\n\nJob Description:\n{job_desc}\n\nResume:\n{resume_text}"

    response = genai.chat.completions.create(
        model="gemini-1",  # valid model for v0.8.5
        messages=[{"author": "user", "content": combined_prompt}],
        temperature=0.2,
        max_output_tokens=500
    )
    
    return response.choices[0].content[0].text

# ------------------------
# Streamlit UI
# ------------------------
st.set_page_config(page_title="ATS Resume Expert", page_icon="📄")
st.header("📄 ATS Resume Expert")
st.write("Upload your resume (PDF) and paste a job description — the AI will evaluate compatibility and provide feedback.")

input_text = st.text_area("🧾 Job Description:", key="input")
uploaded_file = st.file_uploader("📤 Upload your Resume (PDF)", type=["pdf"])

if uploaded_file is not None:
    st.success("✅ PDF Uploaded Successfully")

submit1 = st.button("🧠 Analyze Resume Fit")
submit3 = st.button("📊 Get ATS Match Percentage")

# ------------------------
# Prompts
# ------------------------
technical_prompt = """
You are an experienced Technical HR Manager. Review the resume against the given job description.
Highlight technical strengths, weaknesses, and overall role suitability.
"""

non_technical_prompt = """
You are an experienced HR Manager. Review the resume against the given job description
for non-technical roles (like Accountant, HR, Marketing, or Sales). Provide key strengths,
weaknesses, and suitability.
"""

percentage_prompt = """
You are an advanced ATS (Applicant Tracking System). Evaluate the resume vs job description (any domain).
Return:
1. Match Percentage
2. Missing Keywords
3. Final Comments
"""

# ------------------------
# Actions
# ------------------------
if submit1:
    if uploaded_file and input_text.strip() != "":
        job_type = detect_job_type(input_text)
        selected_prompt = technical_prompt if job_type == "technical" else non_technical_prompt
        resume_text = extract_pdf_text(uploaded_file)
        response = get_gemini_response(input_text, resume_text, selected_prompt)
        st.subheader("🧩 Resume Evaluation:")
        st.write(response)
    else:
        st.warning("⚠️ Please upload a resume and enter a job description.")

elif submit3:
    if uploaded_file and input_text.strip() != "":
        resume_text = extract_pdf_text(uploaded_file)
        response = get_gemini_response(input_text, resume_text, percentage_prompt)
        st.subheader("📈 ATS Match Result:")
        st.write(response)
    else:
        st.warning("⚠️ Please upload a resume and enter a job description.")
