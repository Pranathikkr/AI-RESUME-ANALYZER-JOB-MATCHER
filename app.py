"""
app.py — Streamlit Frontend for AI Resume Analyzer V2
Features Plotly Radar Charts, LLM outputs, and an ATS Structural Checker UI.
"""

import streamlit as st
import plotly.graph_objects as go
import time

from backend import extract_text, check_ats_compatibility, analyze_with_gemini

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Resume AI Agent V2",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ───────────────────────────────────────────────────────────────────

# ─── OBSIDIAN GLASS CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap');
    
    /* Reset & Fonts */
    html, body, [class*="css"] { 
        font-family: 'IBM Plex Sans', sans-serif; 
        background-color: #09090b !important;
        color: #f4f4f5 !important;
    }
    
    header { visibility: hidden; } /* Hide streamlit header */
    
    /* Main Background */
    .stApp {
        background-color: #09090b;
        background-image: 
            radial-gradient(circle at 15% 50%, rgba(99, 102, 241, 0.08), transparent 25%),
            radial-gradient(circle at 85% 30%, rgba(0, 242, 254, 0.08), transparent 25%);
    }

    /* Headings (Space Grotesk) */
    h1, h2, h3, .hero-title {
        font-family: 'Space Grotesk', sans-serif !important;
    }

    .hero-title {
        text-align: center;
        font-size: 4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366F1 0%, #00F2FE 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: -1.5px;
    }
    .hero-subtitle {
        text-align: center;
        font-size: 1.1rem;
        color: #a1a1aa;
        margin-bottom: 3rem;
        font-family: 'IBM Plex Sans', sans-serif;
    }
    
    /* Glassmorphic Bento Cards */
    div.stTextArea > div > div > textarea, 
    div[data-testid="stFileUploader"] {
        background-color: #18181b !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 24px !important;
        padding: 20px;
        color: #e4e4e7 !important;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5) !important;
        backdrop-filter: blur(10px);
    }
    
    /* Primary Call to Action Button */
    div.stButton > button {
        background: linear-gradient(135deg, #3131c0 0%, #00F2FE 100%) !important;
        color: #09090b !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 100px !important;
        padding: 1rem 2rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 0 20px rgba(0, 242, 254, 0.3) !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 0 30px rgba(0, 242, 254, 0.6) !important;
    }
    
    /* Score & Data Accents */
    .score-big {
        text-align: center;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 6rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 0 40px rgba(0, 242, 254, 0.4);
    }

    /* Concept Pills */
    .skill-pill {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 30px;
        margin: 4px;
        font-size: 0.85rem;
        font-weight: 600;
        font-family: 'Space Grotesk', sans-serif;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .skill-matched {
        background: rgba(0, 242, 254, 0.1);
        color: #00F2FE;
        border: 1px solid rgba(0, 242, 254, 0.3);
    }
    .skill-missing {
        background: rgba(255, 71, 87, 0.05);
        color: #ff4757;
        border: 1px solid rgba(255, 71, 87, 0.2);
    }
    
    /* AI Results Cards container */
    .rewrite-card {
        background: rgba(24, 24, 27, 0.8);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.05);
        border-left: 4px solid #6366F1;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(9, 9, 11, 0.95);
        border-right: 1px solid rgba(255,255,255,0.02);
        backdrop-filter: blur(20px);
    }
    [data-testid="stSidebar"] * {
        font-family: 'IBM Plex Sans', sans-serif;
    }
</style>
""", unsafe_allow_html=True)


# ─── INBUILT API KEY ──────────────────────────────────────────────────────────────
try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except FileNotFoundError:
    api_key = ""

if not api_key:
    st.sidebar.error("⚠️ API Key is missing from the inbuilt secrets file.")
    
st.sidebar.markdown("---")
menu = st.sidebar.radio("Navigation", ["🏠 New Analysis", "ℹ️ How it works"])


# ═══════════════════════════════════════════════════════════════════════════════════
#  ANALYSIS PAGE
# ═══════════════════════════════════════════════════════════════════════════════════

if menu == "🏠 New Analysis":
    st.markdown('<div class="hero-title">Semantic Resume AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Enterprise-Grade Applicant Tracking & Gap Analysis</div>', unsafe_allow_html=True)

    # ── INPUTS ────────────────────────────────────────────────────────────────
    col_in1, col_in2 = st.columns(2)
    
    with col_in1:
        job_desc = st.text_area(
            "📋 Paste the Target Job Description here", 
            height=200,
            placeholder="e.g. Seeking a Senior Python developer with AWS and Docker experience..."
        )
        
    with col_in2:
        file = st.file_uploader("📄 Upload Your Resume (PDF)", type="pdf")
        if file:
            st.success("PDF Uploaded Successfully!")

    # ── RUN ANALYSIS ──────────────────────────────────────────────────────────
    if st.button("🚀 Run Deep Semantic Analysis", use_container_width=True, type="primary"):
        if not file:
            st.error("Please upload a resume.")
            st.stop()
        if not job_desc.strip():
            st.error("Please paste a job description.")
            st.stop()
        if not api_key:
            st.error("Please enter a Google Gemini API Key in the sidebar.")
            st.stop()

        with st.spinner("🤖 AI is reading your resume and analyzing semantics. Please wait..."):
            
            # --- ATS Check
            ats_warnings = check_ats_compatibility(file)
            
            # --- Text Extraction
            try:
                resume_text = extract_text(file)
            except ValueError as e:
                st.error(f"❌ PDF Error: {str(e)}")
                st.stop()
                
            # --- LLM Analysis
            try:
                ai_results = analyze_with_gemini(resume_text, job_desc, api_key)
            except Exception as e:
                st.error(f"❌ {str(e)}")
                st.stop()
                
            st.toast("✅ Analysis Complete!")
            time.sleep(1)

        # ─── DASHBOARD RESULTS ───────────────────────────────────────────────────
        
        st.markdown("---")
        
        # Display ATS Warnings if any
        if ats_warnings:
            for w in ats_warnings:
                st.warning(w)

        # Top Metric Row
        score = ai_results.get("match_score", 0)
        color = "#2ed573" if score >= 80 else "#ffa502" if score >= 50 else "#ff4757"
        
        st.markdown(f'<p class="score-big" style="color:{color};">{score}%</p>', unsafe_allow_html=True)
        st.markdown(f'<p style="text-align:center; color:#a0aec0; font-size: 1.2rem;">{ai_results.get("summary", "")}</p>', unsafe_allow_html=True)
        st.progress(score / 100)
        
        st.markdown("---")

        # ── RADAR CHART & SKILLS ────────────────────────────────────────────────
        col_chart, col_skills = st.columns([1.2, 1])
        
        with col_chart:
            st.markdown("### 🕸️ Semantic Fit Analysis")
            
            # Build Radar Chart using strictly JSON values
            matched_hard = len(ai_results.get("matched_hard_skills", []))
            miss_hard = len(ai_results.get("missing_hard_skills", []))
            total_hard = matched_hard + miss_hard if matched_hard + miss_hard > 0 else 1
            
            matched_soft = len(ai_results.get("matched_soft_skills", []))
            miss_soft = len(ai_results.get("missing_soft_skills", []))
            total_soft = matched_soft + miss_soft if matched_soft + miss_soft > 0 else 1
            
            hard_score = (matched_hard / total_hard) * 100
            soft_score = (matched_soft / total_soft) * 100
            
            # categories for spider chart
            categories = ['Core Match', 'Hard Skills', 'Soft Skills', 'Format Quality', 'Core Match']
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=[score, hard_score, soft_score, 90 if not ats_warnings else 40, score],  # closed loop
                theta=categories,
                fill='toself',
                fillcolor='rgba(79, 172, 254, 0.4)',
                line=dict(color='#00f2fe', width=3),
                name='Applicant Profile'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], color="#a0aec0", gridcolor="#333"),
                    angularaxis=dict(color="#fff", gridcolor="#333")
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=40, r=40, t=20, b=20),
                height=350
            )
            st.plotly_chart(fig, use_container_width=True)
            
            st.info(f"**Market Competitor Analysis:** {ai_results.get('competitor_analysis', '')}")

        with col_skills:
            st.markdown("### ✅ Matched Concepts")
            all_matched = ai_results.get("matched_hard_skills", []) + ai_results.get("matched_soft_skills", [])
            if all_matched:
                pills = "".join(f'<span class="skill-pill skill-matched">{s.title()}</span>' for s in all_matched)
                st.markdown(pills, unsafe_allow_html=True)
            else:
                st.markdown("<p style='color:#a0aec0;'>No critical concepts matched.</p>", unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("### ❌ Missing Concepts")
            all_missing = ai_results.get("missing_hard_skills", []) + ai_results.get("missing_soft_skills", [])
            if all_missing:
                pills = "".join(f'<span class="skill-pill skill-missing">{s.title()}</span>' for s in all_missing)
                st.markdown(pills, unsafe_allow_html=True)
            else:
                st.success("No critical gaps identified! 🎉")
                
        # ── AI BULLET REWRITER ──────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### ✍️ AI Bullet Point Optimizer (STAR Method)")
        st.markdown("We identified weak bullet points in your resume. Here is how you should rewrite them to be metric-driven:")
        
        rewrites = ai_results.get("bullet_improvements", [])
        if rewrites:
            for item in rewrites:
                st.markdown(f"""
                <div class="rewrite-card">
                    <p style="color:#a0aec0; margin-bottom: 5px;"><strong>Original:</strong> {item.get('original', '')}</p>
                    <p style="color:#2ed573; font-size: 1.1rem; font-weight: 500; margin-bottom: 5px;"><strong>Rewrite:</strong> {item.get('rewritten', '')}</p>
                    <p style="font-size:0.85rem; color:#888;"><em>Reasoning: {item.get('reasoning', '')}</em></p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("Your bullet points look fantastic. No AI rewrites needed.")
            
        # ── AI LEARNING ROADMAP ─────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### 🛤️ AI Learning Roadmap")
        roadmap_steps = ai_results.get("learning_roadmap", [])
        if roadmap_steps:
            st.markdown("To close your skill gaps for this specific job, follow this customized plan:")
            for step in roadmap_steps:
                st.info(f"👉 {step}")
        else:
            st.success("You are perfectly qualified. No learning roadmap needed for this role! 🚀")

# ═══════════════════════════════════════════════════════════════════════════════════
#  ABOUT PAGE
# ═══════════════════════════════════════════════════════════════════════════════════

elif menu == "ℹ️ How it works":
    st.markdown('<div class="hero-title" style="font-size:2rem;">True AI Career Engine</div>', unsafe_allow_html=True)
    st.markdown("")
    
    st.markdown("""
    ### Why this is different
    Most resume tools use simple "Keyword Searching" (Regex). If the job asks for "Machine Learning" and your resume says "Built a Neural Network", basic tools say you failed.
    
    This app uses **Google Gemini 1.5 Flash (LLM)** to *semantically* understand what you've built.
    
    ### ⚙️ V2 Engine Features
    1. **Structural ATS Checking**: Pre-scans your PDF to flag multi-column/image-heavy layouts that break Applicant Tracking Systems.
    2. **True Semantic Fit**: The AI reads the entire Job Description text, extracts implicit requirements, and matches them intelligently against your history.
    3. **STAR Bullet Optimizer**: Identifies weak, vague statements in your resume and generates metric-driven rewrites using the STAR formula.
    4. **Comparative Heatmap**: Generates a Plotly Radar Chart visually mapping your Hard Skills and Soft Skills against the exact job.
    """)
    st.info("💡 To run this app, simply generate a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey).")