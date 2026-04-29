import streamlit as st
import requests
import time

st.set_page_config(page_title="TalentRadar", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
    body, .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%); color: #e2e8f0; }
    .main { background: transparent; }
    h1, h2, h3 { font-weight: 700; color: #f1f5f9; letter-spacing: -0.5px; }
    h1 { font-size: 2.8rem; margin-bottom: 5px; }
    h2 { font-size: 1.75rem; margin-top: 30px; margin-bottom: 20px; }
    
    .header-container {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(30, 41, 59, 0.9) 100%);
        border-bottom: 2px solid #3b82f6;
        padding: 50px 0;
        margin-bottom: 40px;
        text-align: center;
        backdrop-filter: blur(10px);
    }
    .header-container h1 { color: #f1f5f9; font-size: 3.2rem; margin-bottom: 8px; }
    .subtitle { color: #94a3b8; font-size: 1.15rem; font-weight: 400; }
    
    .tech-item { 
        display: inline-flex;
        flex-direction: column;
        align-items: center;
        gap: 8px;
        margin: 10px;
        padding: 12px;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 10px;
        min-width: 100px;
    }
    .tech-item:hover {
        border-color: #60a5fa;
        background: rgba(59, 130, 246, 0.15);
    }
    .tech-item img { width: 60px; height: 60px; object-fit: contain; }
    .tech-name { font-size: 0.8rem; font-weight: 600; color: #cbd5e1; text-align: center; }
    
    .job-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.7) 100%);
        border: 1.5px solid rgba(59, 130, 246, 0.4);
        border-radius: 14px;
        padding: 28px;
        margin: 20px 0;
    }
    .job-title { font-size: 1.5rem; font-weight: 700; color: #f1f5f9; }
    .job-company { color: #cbd5e1; font-size: 0.95rem; margin-top: 6px; font-weight: 500; }
    .match-badge { font-size: 2.2rem; font-weight: 700; padding: 8px 16px; background: rgba(59, 130, 246, 0.15); border-radius: 8px; }
    .match-excellent { color: #10b981; }
    .match-good { color: #f59e0b; }
    .match-fair { color: #ef4444; }
    
    .unique-feature {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0.08) 100%);
        border-left: 4px solid #3b82f6;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
    }
    
    .skill-tag { display: inline-block; background: rgba(59, 130, 246, 0.2); color: #93c5fd; padding: 6px 12px; border-radius: 20px; margin: 4px 4px 4px 0; font-size: 0.85rem; }
    .missing-tag { display: inline-block; background: rgba(239, 68, 68, 0.15); color: #fca5a5; padding: 6px 12px; border-radius: 20px; margin: 4px 4px 4px 0; font-size: 0.85rem; }
    .learn-tag { display: inline-block; background: rgba(16, 185, 129, 0.15); color: #86efac; padding: 6px 12px; border-radius: 20px; margin: 4px 4px 4px 0; font-size: 0.85rem; }
    
    .section-divider { height: 1px; background: linear-gradient(90deg, rgba(59, 130, 246, 0.3) 0%, transparent 100%); margin: 40px 0; }
    .stMetric { background: rgba(30, 41, 59, 0.6) !important; border: 1px solid rgba(59, 130, 246, 0.3) !important; padding: 16px !important; border-radius: 10px !important; }
    .stButton > button { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; border: none; border-radius: 8px; font-weight: 700; padding: 12px 32px; }
    .success-message { background: rgba(16, 185, 129, 0.1); color: #86efac; padding: 12px; border-radius: 8px; border-left: 4px solid #10b981; }
</style>
""", unsafe_allow_html=True)

TECH_LOGOS = {
    'python': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg',
    'java': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/java/java-original.svg',
    'javascript': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/javascript/javascript-original.svg',
    'typescript': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/typescript/typescript-original.svg',
    'kubernetes': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/kubernetes/kubernetes-plain.svg',
    'devops': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg',
    'aws': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/amazonwebservices/amazonwebservices-original.svg',
    'docker': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg',
    'react': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/react/react-original.svg',
    'mongodb': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/mongodb/mongodb-original.svg',
    'postgresql': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/postgresql/postgresql-original.svg',
    'mysql': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/mysql/mysql-original.svg',
    'git': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/git/git-original.svg',
    'github': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/github/github-original.svg',
    'golang': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/go/go-original.svg',
    'rust': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/rust/rust-original.svg',
    'spring boot': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/spring/spring-original.svg',
    'redis': 'https://cdn.jsdelivr.net/gh/devicons/devicon/icons/redis/redis-original.svg',
}

def get_tech_logo(skill):
    return TECH_LOGOS.get(skill.lower())

def calculate_readiness(resume_skills, job_skills, match_score):
    if not job_skills:
        skill_match = 0
    else:
        skill_match = len([s for s in job_skills if s in resume_skills]) / len(job_skills)
    readiness = (match_score * 0.6) + (skill_match * 0.4)
    if readiness > 0.80:
        return "Ready Now", "#10b981"
    elif readiness > 0.70:
        return "Strong Fit", "#3b82f6"
    elif readiness > 0.60:
        return "With Experience", "#f59e0b"
    else:
        return "Long-term Goal", "#ef4444"

def analyze_company_tier(company_name):
    fortune_500 = ['Google', 'Amazon', 'Microsoft', 'Apple', 'Meta', 'Tesla', 'IBM', 'Accenture']
    startups = ['startup', 'inc', 'labs', 'ai', 'tech', 'io']
    company_lower = company_name.lower()
    if any(f.lower() in company_lower for f in fortune_500):
        return "Fortune 500 - Prestige", "Elite Company"
    elif any(f in company_lower for f in startups):
        return "Startup - Fast Growth", "Growth Opportunity"
    else:
        return "Mid-size Company", "Stable Growth"

def role_progression(job_title):
    title_lower = job_title.lower()
    if 'senior' in title_lower or 'lead' in title_lower:
        return "Senior Role", "Leadership Track"
    elif 'junior' in title_lower or 'intern' in title_lower:
        return "Entry Level", "Learning Track"
    else:
        return "Mid-level Role", "Growth Track"

def location_advantage(location):
    high_cost = ['san francisco', 'new york', 'london', 'toronto', 'sydney']
    location_lower = location.lower()
    if any(city in location_lower for city in high_cost):
        return "High Salary Market", "50-70% Premium"
    else:
        return "Standard Market", "Baseline Rate"

st.markdown('<div class="header-container"><h1>TalentRadar</h1><p class="subtitle">AI-Powered Resume to Job Matching System</p></div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"], label_visibility="collapsed")

if uploaded_file:
    st.markdown("<div class='success-message'>✓ Resume uploaded successfully</div>", unsafe_allow_html=True)
    
    if st.button("Analyze Resume", use_container_width=True):
        with st.spinner("Processing your resume..."):
            try:
                start_time = time.time()
                response = requests.post("http://127.0.0.1:8000/match", files={"file": ("resume.pdf", uploaded_file.getvalue(), "application/pdf")}, timeout=30)
                elapsed = time.time() - start_time

                if response.status_code == 200:
                    data = response.json()
                    
                    st.markdown("## Your Technical Skills")
                    skills = data.get("resume_skills", [])
                    
                    if skills:
                        skills_html = ""
                        for skill in skills:
                            logo = get_tech_logo(skill)
                            if logo:
                                skills_html += f"<div class='tech-item'><img src='{logo}' alt='{skill}'><div class='tech-name'>{skill}</div></div>"
                            else:
                                skills_html += f"<div class='tech-item'><div style='font-size: 1.8rem;'>⭐</div><div class='tech-name'>{skill}</div></div>"
                        st.markdown(f"<div style='display: flex; flex-wrap: wrap;'>{skills_html}</div>", unsafe_allow_html=True)
                    else:
                        st.info("No skills detected")
                    
                    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
                    st.markdown("## Job Matches")
                    
                    if data["matches"]:
                        for i, job in enumerate(data["matches"], 1):
                            score = job['match_score']
                            score_class = "match-excellent" if score > 0.75 else ("match-good" if score > 0.6 else "match-fair")
                            
                            readiness_status, _ = calculate_readiness(data.get("resume_skills", []), job.get('skills', []), score)
                            company_tier, company_type = analyze_company_tier(job['company'])
                            role_level, role_track = role_progression(job['job_title'])
                            location_advantage_level, salary_premium = location_advantage(job['job_location'])
                            
                            st.markdown(f"""
                            <div class='job-card'>
                                <div style='display: flex; justify-content: space-between;'>
                                    <div>
                                        <div class='job-title'>#{i} {job['job_title']}</div>
                                        <div class='job-company'>{job['company']} · {job['job_location']}</div>
                                    </div>
                                    <div class='match-badge {score_class}'>{score}</div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.progress(min(score, 1.0))
                            
                            st.markdown(f"<div class='unique-feature'><strong>Career Readiness:</strong> {readiness_status}</div>", unsafe_allow_html=True)
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.markdown(f"**Company:** {company_type}\n{company_tier}")
                            with col2:
                                st.markdown(f"**Role:** {role_track}\n{role_level}")
                            with col3:
                                st.markdown(f"**Location:** {salary_premium}\n{location_advantage_level}")
                            
                            if job.get('skills'):
                                st.write("**Required Technologies:**")
                                st.markdown(' '.join([f"<span class='skill-tag'>{s}</span>" for s in job['skills'][:6]]), unsafe_allow_html=True)
                            
                            if job.get('missing_skills'):
                                st.markdown(' '.join([f"<span class='missing-tag'>{s}</span>" for s in job['missing_skills'][:4]]), unsafe_allow_html=True)
                            
                            if job.get('recommended_skills'):
                                st.markdown(' '.join([f"<span class='learn-tag'>{s}</span>" for s in job['recommended_skills'][:3]]), unsafe_allow_html=True)
                            
                            st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
                    
                    st.markdown("## Performance Metrics")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Processing Time", f"{elapsed:.3f}s")
                    with col2:
                        st.metric("Skills Found", len(skills))
                    with col3:
                        st.metric("Matches", len(data.get("matches", [])))
                    with col4:
                        if data.get("matches"):
                            avg = sum([m['match_score'] for m in data['matches']]) / len(data['matches'])
                            st.metric("Average Score", f"{avg:.3f}")
                    
                    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
                    st.markdown("## System Information")
                    try:
                        status = requests.get("http://127.0.0.1:8000/status", timeout=5).json()
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Jobs Indexed", status['vector_db']['jobs_loaded'])
                        with col2:
                            st.metric("Dimension", status['vector_db']['dimension'])
                        with col3:
                            st.metric("Database", "ChromaDB")
                    except:
                        pass

            except Exception as e:
                st.error(f"Error: {e}")