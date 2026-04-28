from fastapi import FastAPI, UploadFile, File
import shutil
import pickle
import os
import time
from app.resume_parser import extract_resume_text
from app.skills import extract_skills
from app.vector_matcher import VectorMatcher
from app.skill_graph import SkillGraph

app = FastAPI()

vector_matcher = None
skill_graph = None
initialized = False

@app.on_event("startup")
async def startup():
    global vector_matcher, skill_graph, initialized
    
    print("\n" + "="*60)
    print("STARTUP: Loading TalentRadar System")
    print("="*60)
    
    try:
        print("\n1. Loading embeddings cache...")
        with open('embeddings_cache.pkl', 'rb') as f:
            cache = pickle.load(f)
        embeddings = cache['embeddings']
        jobs_data = cache['jobs']
        print(f"   ✓ Loaded {len(embeddings)} embeddings")
        print(f"   ✓ Loaded {len(jobs_data)} jobs")
        
        print("\n2. Building Vector Matcher...")
        vector_matcher = VectorMatcher(embeddings, jobs_data)
        
        print("\n3. Building Skill Graph...")
        skill_graph = SkillGraph()
        
        initialized = True
        print("\n" + "="*60)
        print("✓ TALENTIDAR SYSTEM READY")
        print("✓ Vector DB + Skill Graph initialized")
        print("="*60 + "\n")
        
    except FileNotFoundError:
        print("\n✗ ERROR: embeddings_cache.pkl not found")
        print("   Run: python compute_embeddings.py")
    except Exception as e:
        print(f"\n✗ STARTUP ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

@app.get("/")
def home():
    return {"message": "TalentRadar API", "status": "ready" if initialized else "loading"}

@app.get("/status")
def status():
    if not initialized:
        return {"status": "loading", "ready": False}
    
    vector_stats = vector_matcher.get_stats()
    graph_stats = skill_graph.get_stats()
    
    return {
        "status": "ready",
        "vector_db": {
            "jobs_loaded": vector_stats['total_jobs'],
            "dimension": vector_stats['dimension'],
            "type": vector_stats['index_type']
        },
        "skill_graph": {
            "total_skills": graph_stats['total_skills'],
            "relationships": graph_stats['total_relationships'],
            "avg_connections": round(graph_stats['avg_connections'], 2)
        }
    }

@app.post("/match")
async def match_resume(file: UploadFile = File(...)):
    if not initialized:
        return {"error": "System initializing... Please wait."}, 503
    
    print(f"\n>>> MATCH REQUEST: {file.filename}")
    
    try:
        timestamp = int(time.time() * 1000)
        file_location = f"temp_{timestamp}_{file.filename}"
        
        # Save file
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Extract resume content
        print("   1. Extracting resume text...")
        resume_text = extract_resume_text(file_location)
        
        print("   2. Extracting resume skills...")
        resume_skills = extract_skills(resume_text)
        print(f"      Found {len(resume_skills)} skills: {resume_skills}")
        
        # Vector search
        print("   3. Searching vector database...")
        matches = vector_matcher.search(resume_text, k=5)
        print(f"      Found {len(matches)} job matches")
        
        # Enhance with graph DB recommendations
        print("   4. Generating skill recommendations using Graph DB...")
        formatted_matches = []
        for match in matches:
            job_skills = match.get('skills', [])
            
            # Get learning recommendations
            learning_rec = skill_graph.recommend_learning(resume_skills, job_skills)
            
            formatted_matches.append({
                'job_title': match.get('job_title', 'N/A'),
                'company': match.get('company', 'N/A'),
                'job_location': match.get('job_location', 'N/A'),
                'match_score': match.get('match_score', 0),
                'skills': job_skills,
                'missing_skills': learning_rec.get('missing_skills', []),
                'recommended_skills': learning_rec.get('recommended_skills', []),
                'learning_paths': learning_rec.get('learning_paths', {}),
                'total_missing': learning_rec.get('total_missing', 0),
            })
        
        # Cleanup temp file
        try:
            os.remove(file_location)
        except:
            pass
        
        print(f"   ✓ Processing complete\n")
        
        return {
            "resume_skills": resume_skills,
            "matches": formatted_matches,
            "system": "FAISS Vector DB + NetworkX Skill Graph"
        }
        
    except Exception as e:
        print(f"   ✗ ERROR: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}, 500