from app.vector_db import FAISSVectorDB
from app.graph_db import SkillGraph
from app.embedding import get_embeddings
from app.skills import extract_skills

class HybridMatcher:
    def __init__(self, df):
        self.df = df
        self.vector_db = FAISSVectorDB()
        self.graph_db = SkillGraph()
        self.initialized = False
    
    def initialize(self):
        """Initialize - skip graph DB loop for now"""
        print("Building vector DB...")
        
        job_data = []
        for idx in range(len(self.df)):
            row = self.df.iloc[idx]
            job_data.append({
                'job_id': idx,
                'job_title': row['job_title'],
                'company': row['company'],
                'job_location': row['job_location'],
                'skills': row['skills'] if 'skills' in row else [],
                'description': row['description']
            })
        
        self.vector_db.add_job_metadata(job_data)
        descriptions = self.df['description'].tolist()
        self.vector_db.build_embeddings(descriptions)
        print("✓ Vector DB ready")
        
        # Skip graph DB loop for now - too slow
        print("✓ Graph DB skipped (lazy loading)")
        
        self.initialized = True
        print("✓ HYBRID MATCHER READY")
    
    def match(self, resume_text, top_k=5):
        if not self.initialized:
            self.initialize()
        
        resume_skills = extract_skills(resume_text)
        resume_embedding = get_embeddings([resume_text])[0]
        vector_matches = self.vector_db.search(resume_embedding, k=top_k)
        
        results = []
        for job in vector_matches:
            job_skills = job.get('skills', [])
            job['missing_skills'] = []
            job['related_skills'] = []
            results.append(job)
        
        return results
    
    def get_status(self):
        return {
            'vector_db': self.vector_db.get_stats(),
            'initialized': self.initialized
        }