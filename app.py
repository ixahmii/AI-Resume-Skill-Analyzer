import streamlit as st
import PyPDF2
import json
import re

# Load domain-skill mapping

with open("domains_skills.json", "r") as f:
    DOMAINS_SKILLS = json.load(f)

# Text cleaning

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# Analyze resume

def analyze_resume(text):
    text = clean_text(text)
    results = {}
    for domain, skills in DOMAINS_SKILLS.items():
        matched = [skill for skill in skills if skill in text]
        missing = [skill for skill in skills if skill not in text]
        score = round(len(matched) / len(skills) * 100, 2)  # % match
        results[domain] = {
            "score": score,
            "matched_skills": matched,
            "missing_skills": missing
        }
    return results


# Rank domains

def rank_domains(results, top_n=3):
    ranked = sorted(results.items(), key=lambda x: x[1]["score"], reverse=True)
    return ranked[:top_n]

# Streamlit UI

st.title("Global PDF Resume Analyzer")

uploaded_file = st.file_uploader("Upload Resume PDF", type="pdf")

if uploaded_file:
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""

    if not text.strip():
        st.warning("Could not extract text from PDF. Try another file.")
    else:
        results = analyze_resume(text)
        top_domains = rank_domains(results)

        st.subheader("Top Domain Matches")
        for idx, (domain, info) in enumerate(top_domains, 1):
            st.markdown(f"**{idx}. {domain}** - Match: {info['score']}%")
            st.write(f"Matched Skills: {info['matched_skills']}")
            st.write(f"Missing Skills: {info['missing_skills']}")
            st.write("---")
