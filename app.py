# app.py
import streamlit as st
from resume_parser import extract_info
from ats_score import compute_ats_score
from report_generator import generate_pdf_report
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import base64
import io

st.set_page_config(page_title="AI Resume Analyzer Pro", page_icon="💼", layout="wide")

# Small padding tweak (place after set_page_config)
st.markdown('<style>div.block-container{padding-top:2rem;}</style>', unsafe_allow_html=True)

# ---------- Animated + Stylish CSS ----------
page_css = """
<style>
/* Background image and overlay */
[data-testid="stAppViewContainer"] {
    background-image: url("https://images.unsplash.com/photo-1521791055366-0d553872125f?auto=format&fit=crop&w=1600&q=80");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

/* semi-transparent sidebar */
[data-testid="stSidebar"] {
    background: rgba(8, 18, 35, 0.55);
    backdrop-filter: blur(6px);
    color: #fff;
}

/* main card */
.main-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.88), rgba(255,255,255,0.82));
    padding: 24px;
    border-radius: 18px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.25);
}

/* animations */
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px);} to { opacity:1; transform: translateY(0);} }
@keyframes glow { 0% { box-shadow: 0 0 6px rgba(33,150,243,0.6);} 50% { box-shadow: 0 0 20px rgba(33,150,243,0.25);} 100% { box-shadow: 0 0 6px rgba(33,150,243,0.6);} }

.stButton>button { 
    border-radius: 12px; 
    background: linear-gradient(90deg,#7b68ee,#00bcd4);
    color: white;
    padding: 10px 18px;
    font-weight: 600;
    animation: fadeInUp 0.8s ease-out;
}
.stButton>button:hover { transform: scale(1.03); }

h1, h2, h3 { text-shadow: 1px 1px 6px rgba(0,0,0,0.4); color: #06283D !important; }

/* metric glow */
[data-testid="stMetric"] { animation: glow 2.5s infinite; border-radius: 8px; padding: 8px; }

/* small responsive tweaks */
@media (max-width: 600px) {
    .main-card { padding: 12px; border-radius: 12px; }
}
</style>
"""
st.markdown(page_css, unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 💼 AI Resume Analyzer Pro")
    st.write("Upload your resume, paste the job skills (comma separated) and get an animated ATS report.")
    st.markdown("---")
    st.write("**Tips:**\n- Use commas to separate skills\n- Keep job skills short (e.g. `python, sql, django`)")

# ---------- Main layout ----------
st.markdown("<div class='main-card'>", unsafe_allow_html=True)
st.title("✨ AI Resume Analyzer — Animated Dashboard")

col1, col2 = st.columns([1, 2])

with col1:
    uploaded_file = st.file_uploader("📄 Upload Resume (PDF)", type=["pdf"])
    jd_text = st.text_area("📝 Paste Job Description Skills (comma separated)", placeholder="e.g. python, sql, django, aws")
    analyze = st.button("🚀 Analyze Resume")

with col2:
    st.write("### Preview / Output")
    placeholder = st.empty()

# ---------- When analyze pressed ----------
if analyze:
    if not uploaded_file:
        st.warning("Please upload a PDF resume first.")
    elif not jd_text.strip():
        st.warning("Please paste job description skills (comma separated).")
    else:
        # extract
        extracted = extract_info(uploaded_file)
        job_skills = [s.strip() for s in jd_text.split(",") if s.strip()]
        score, missing, matched = compute_ats_score(extracted.get("skills", []), job_skills)

        # Left column results
        st.subheader("📌 Extracted Information")
        st.write(f"**Name:** {extracted.get('name')}")
        st.write(f"**Email:** {extracted.get('email')}")
        st.write(f"**Phone:** {extracted.get('phone')}")
        st.write(f"**Detected Skills:** {', '.join(extracted.get('skills', [])) or 'None'}")

        st.markdown("---")
        st.subheader("📊 ATS Score (Animated)")
        # Animated progress via inline HTML
        pct = score
        progress_html = f"""
        <div style="width:100%; animation: fadeInUp 1s;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="font-size:18px; font-weight:700;">Score</div>
                <div style="font-size:20px; font-weight:800; color:#0a84ff;">{pct}%</div>
            </div>
            <div style="background:#e6e9ef; border-radius:18px; height:26px; margin-top:8px; overflow:hidden;">
                <div style="width:{pct}%; height:26px; border-radius:18px; background:linear-gradient(90deg,#7b68ee,#00bcd4); transition: width 1.6s ease;"></div>
            </div>
        </div>
        """
        st.markdown(progress_html, unsafe_allow_html=True)

        st.write("**Matched Skills:**", ", ".join(matched) if matched else "None")
        st.write("**Missing Skills:**", ", ".join(missing) if missing else "None — great match!")

        # Word Cloud
        st.markdown("---")
        st.subheader("☁ Word Cloud (Resume Keywords)")
        raw = extracted.get("raw_text", "") or ""
        if raw.strip():
            wc = WordCloud(width=800, height=300, background_color="white").generate(raw)
            fig, ax = plt.subplots(figsize=(10,4))
            ax.imshow(wc, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)
        else:
            st.info("No text extracted for WordCloud.")

        # Improvement tips (simple heuristics)
        st.markdown("---")
        st.subheader("💡 Suggestions")
        tips = []
        if score < 40:
            tips.append("Add more job-relevant keywords and skills in your resume.")
        if len(raw.split()) < 120:
            tips.append("Your resume looks short — expand achievements and quantify them.")
        if extracted.get("email") == "Not found":
            tips.append("Add a professional email address.")
        if not tips:
            tips.append("Great! Few improvements needed — consider adding measurable achievements.")
        for t in tips:
            st.markdown(f"- {t}")

        # Generate PDF report and download button
        st.markdown("---")
        st.subheader("📥 Download Report")
        pdf_path = generate_pdf_report(extracted, score, missing, matched)
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        st.download_button("📄 Download ATS Report (PDF)", data=pdf_bytes, file_name=pdf_path.split("/")[-1], mime="application/pdf")

st.markdown("</div>", unsafe_allow_html=True)
