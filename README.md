# 💼 AI Resume Analyzer

A smart career guidance tool that analyzes your resume against specific job roles, identifies skill gaps, and provides a personalized learning roadmap.

## ✨ Features

- **📄 PDF Resume Upload** — Upload your resume and get instant analysis
- **🎯 Role-Based Matching** — Compare against Data Analyst, Data Scientist, ML Engineer, and Software Engineer roles
- **📊 Compatibility Score** — Get a 0–100 score based on skill overlap
- **🧠 Skill Extraction** — Identifies technical skills present in your resume
- **❌ Missing Skill Detection** — See exactly which skills you need to learn
- **💡 Smart Suggestions** — 9 actionable tips to improve your resume
- **🛤️ Learning Roadmap** — Week-by-week study plan for each missing skill
- **🏢 Job Matching** — Match your resume against sample job descriptions
- **📥 Downloadable Report** — Export your full analysis as a text file

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| PDF Parsing | PyPDF2 |
| Charts | Matplotlib |
| Language | Python 3.9+ |

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone <repo-url>
cd resume-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501` in your browser.

## 📁 Project Structure

```
resume-analyzer/
├── app.py              # Streamlit frontend (UI, navigation, charts)
├── backend.py          # Core logic (parsing, scoring, matching)
├── jobs.json           # Sample job descriptions for matching
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 📖 How It Works

1. **Upload** your resume as a PDF file
2. **Select** your target job role
3. The app **parses** the PDF and extracts text
4. Skills are **matched** using regex word-boundary matching (prevents `java` from matching `javascript`)
5. A **score** is calculated: `(matched_skills / required_skills) × 100`
6. **Missing skills**, **suggestions**, and a **roadmap** are generated
7. **Download** the full report for your records

## 🎯 Supported Roles

| Role | Key Skills |
|---|---|
| Data Analyst | Python, SQL, Excel, Power BI, Statistics, Visualization, Tableau |
| Data Scientist | Python, ML, Deep Learning, NLP, Statistics, Pandas, NumPy, Scikit-learn |
| ML Engineer | Python, ML, Deep Learning, TensorFlow, PyTorch, MLOps, Docker |
| Software Engineer | Java, Python, DSA, OOPs, System Design, Git, SQL, API |
