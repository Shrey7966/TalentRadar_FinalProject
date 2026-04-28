import streamlit as st
import requests
import time

st.set_page_config(page_title="TalentRadar", layout="wide")

st.title("🚀 TalentRadar")
st.subheader("AI Resume → Job Matching System")

uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

if uploaded_file is not None:
    st.success("Resume uploaded successfully!")

    if st.button("Analyze Resume"):
        with st.spinner("Processing..."):

            files = {
                "file": ("resume.pdf", uploaded_file.getvalue(), "application/pdf")
            }

            try:
                # Measure matching time
                start_time = time.time()
                response = requests.post(
                    "http://127.0.0.1:8000/match",
                    files=files,
                    timeout=30
                )
                matching_time = time.time() - start_time

                if response.status_code == 200:
                    data = response.json()

                    # Display Resume Skills
                    st.subheader("🧠 Resume Skills")
                    st.write(", ".join(data["resume_skills"]))

                    # Display All Job Matches
                    st.subheader("🎯 Top Job Matches")
                    
                    if data["matches"]:
                        for i, job in enumerate(data["matches"], 1):
                            col1, col2 = st.columns([3, 1])
                            
                            with col1:
                                st.markdown(f"### {i}. {job['job_title']}")
                                st.write(f"**Company:** {job['company']}")
                                st.write(f"**Location:** {job['job_location']}")
                            
                            with col2:
                                st.metric("Match Score", f"{job['match_score']}")
                            
                            # Progress bar
                            st.progress(min(job['match_score'], 1.0))
                            
                            # Skills section
                            if job.get('skills'):
                                st.write(f"**Skills Required:** {', '.join(job['skills'])}")
                            
                            # MISSING SKILLS
                            if job.get('missing_skills'):
                                st.warning(f"⚠️ **Missing Skills:** {', '.join(job['missing_skills'])}")
                            
                            # RECOMMENDED SKILLS
                            if job.get('recommended_skills'):
                                st.info(f"💡 **Recommended to Learn:** {', '.join(job['recommended_skills'])}")
                            
                            # LEARNING PATHS
                            if job.get('learning_paths'):
                                st.write("**Learning Paths:**")
                                for skill, path in job['learning_paths'].items():
                                    if path:
                                        st.write(f"  • {skill}: {' → '.join(path)}")
                            
                            st.divider()
                    else:
                        st.warning("No matches found.")

                    # ============================================
                    # PERFORMANCE METRICS SECTION (NEW)
                    # ============================================
                    st.subheader("📊 Performance Metrics")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Matching Time", f"{matching_time:.3f}s")
                    
                    with col2:
                        st.metric("Skills Extracted", len(data.get("resume_skills", [])))
                    
                    with col3:
                        st.metric("Job Matches Found", len(data.get("matches", [])))
                    
                    with col4:
                        if data.get("matches"):
                            avg_score = sum([m['match_score'] for m in data['matches']]) / len(data['matches'])
                            st.metric("Avg Match Score", f"{avg_score:.3f}")
                    
                    # Get system stats from API
                    try:
                        status_response = requests.get(
                            "http://127.0.0.1:8000/status",
                            timeout=5
                        )
                        if status_response.status_code == 200:
                            status_data = status_response.json()
                            
                            # Vector DB Stats
                            st.write("**Vector Database:**")
                            vector_stats = status_data.get('vector_db', {})
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Jobs Indexed", vector_stats.get('jobs_loaded', 'N/A'))
                            
                            with col2:
                                st.metric("Embedding Dimension", vector_stats.get('dimension', 'N/A'))
                            
                            with col3:
                                st.metric("Index Type", vector_stats.get('type', 'N/A'))
                            
                            # Skill Graph Stats
                            st.write("**Skill Graph:**")
                            graph_stats = status_data.get('skill_graph', {})
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Total Skills", graph_stats.get('total_skills', 'N/A'))
                            
                            with col2:
                                st.metric("Relationships", graph_stats.get('relationships', 'N/A'))
                            
                            with col3:
                                st.metric("Avg Connections", f"{graph_stats.get('avg_connections', 0):.2f}")
                    
                    except:
                        st.warning("⚠️ Could not fetch system statistics")
                    
                    # Scalability estimate
                    st.write("**Scalability Estimate:**")
                    if vector_stats.get('dimension'):
                        dimension = vector_stats.get('dimension')
                        jobs = vector_stats.get('jobs_loaded', 1)
                        memory_per_job = dimension * 4 / (1024 * 1024)  # MB
                        total_memory = jobs * memory_per_job
                        max_jobs_1gb = int((1024) / memory_per_job)
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Current Memory Usage", f"{total_memory:.2f} MB")
                        
                        with col2:
                            st.metric("Memory per Job", f"{memory_per_job:.4f} MB")
                        
                        with col3:
                            st.metric("Est. Capacity (1GB)", f"{max_jobs_1gb:,} jobs")

                else:
                    st.error(f"API Error: {response.status_code}")

            except Exception as e:
                st.error(f"❌ Backend error: {e}")