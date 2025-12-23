import streamlit as st
import spacy
import fitz  
import docx
import re
import json
import os

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file):
    text = ""
    pdf = fitz.open(stream=file.read(), filetype="pdf")
    for page in pdf:
        text += page.get_text()
    return text

def extract_text_from_docx(file):
    doc = docx.Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_email(text):
    match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    return match.group() if match else "Not Found"

def extract_phone(text):
    match = re.search(r"\+?\d[\d\s-]{8,13}\d", text)
    return match.group() if match else "Not Found"

def extract_name(text):
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Not Found"

def extract_skills(text):
    skills_db = [
        "python", "java", "c", "c++", "sql", "html", "css", "javascript",
        "flask", "django", "streamlit", "machine learning",
        "data analysis", "numpy", "pandas", "excel", "power bi"
    ]
    text = text.lower()
    return list({skill for skill in skills_db if skill in text})

def extract_education(text):
    keywords = ["b.tech", "m.tech", "bachelor", "master", "degree", "college", "university"]
    return [line.strip() for line in text.split("\n") if any(k in line.lower() for k in keywords)]

def extract_experience(text):
    keywords = ["experience", "intern", "project", "company", "worked"]
    return [line.strip() for line in text.split("\n") if any(k in line.lower() for k in keywords)]

st.set_page_config(page_title="Smart Resume Parser")

st.title("📄 Smart Resume Parser")
st.write("Upload a resume (PDF or DOCX) to extract details.")

uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx"])

if uploaded_file:
    if uploaded_file.type == "application/pdf":
        resume_text = extract_text_from_pdf(uploaded_file)
    else:
        resume_text = extract_text_from_docx(uploaded_file)

    data = {
        "Name": extract_name(resume_text),
        "Email": extract_email(resume_text),
        "Phone": extract_phone(resume_text),
        "Skills": extract_skills(resume_text),
        "Education": extract_education(resume_text),
        "Experience": extract_experience(resume_text)
    }

    st.subheader("✅ Extracted Information")
    st.json(data)

    os.makedirs("output", exist_ok=True)
    with open("output/parsed_data.json", "w") as f:
        json.dump(data, f, indent=4)

    st.success("Saved to output/parsed_data.json")
