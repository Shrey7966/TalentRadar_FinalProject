import pandas as pd
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer, util
import time

model = SentenceTransformer('all-MiniLM-L6-v2')

# Expanded skill keywords for better extraction
SKILL_KEYWORDS = [
    'python', 'java', 'javascript', 'c++', 'typescript', 'golang', 'rust', 'scala', 'kotlin', 'r',
    'aws', 'azure', 'gcp', 'google cloud', 'cloud', 'heroku',
    'docker', 'kubernetes', 'k8s', 'container', 'containerization',
    'sql', 'mysql', 'postgresql', 'mongodb', 'nosql', 'database', 'dynamodb',
    'react', 'vue', 'angular', 'nodejs', 'node.js', 'express', 'django',
    'machine learning', 'ml', 'deep learning', 'ai', 'artificial intelligence',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
    'data science', 'data analysis', 'analytics', 'pandas', 'numpy', 'scipy',
    'devops', 'ci/cd', 'jenkins', 'gitlab', 'github actions', 'circleci',
    'git', 'github', 'gitlab', 'bitbucket', 'version control',
    'linux', 'unix', 'windows', 'server', 'os', 'operating system',
    'api', 'rest', 'graphql', 'soap', 'microservices', 'serverless',
    'html', 'css', 'scss', 'webpack', 'npm', 'yarn', 'gulp', 'grunt',
    'kafka', 'rabbitmq', 'message queue', 'streaming', 'mqtt',
    'elasticsearch', 'redis', 'memcached', 'cache', 'caching',
    'agile', 'scrum', 'kanban', 'jira', 'asana',
    'aws lambda', 'aws ec2', 'aws s3', 's3',
    'firebase', 'supabase', 'prisma', 'orm',
    'testing', 'jest', 'pytest', 'unittest', 'tdd',
    'docker compose', 'terraform', 'ansible', 'infrastructure',
    'monitoring', 'logging', 'datadog', 'newrelic', 'splunk',
]

def extract_skills_from_job(job_title, description):
    """
    Extract skills from both job title and description using semantic similarity.
    Improved to catch more skills.
    """
    if not isinstance(description, str) or len(description) < 20:
        # Fallback: try to extract from title
        text = str(job_title) if isinstance(job_title, str) else ""
    else:
        text = job_title + " " + description
    
    if len(text) < 10:
        return []
    
    try:
        # Generate embedding for job text
        text_embedding = model.encode(text, convert_to_tensor=True)
        
        # Generate embeddings for all skill keywords
        skill_embeddings = model.encode(SKILL_KEYWORDS, convert_to_tensor=True)
        
        # Calculate semantic similarity
        similarities = util.pytorch_cos_sim(text_embedding, skill_embeddings)[0]
        
        # Find skills with high similarity (> 0.45 - lower threshold)
        detected_skills = []
        for idx, similarity in enumerate(similarities):
            if similarity > 0.45:  # Lowered from 0.5
                detected_skills.append(SKILL_KEYWORDS[idx])
        
        # Remove duplicates and related skills (keep most specific)
        return list(set(detected_skills))
    except:
        return []

print("\n" + "="*60)
print("COMPUTING EMBEDDINGS + SKILL EXTRACTION (5000 JOBS)")
print("="*60)

print("\n1. Loading jobs...")
df = pd.read_csv("data/linkedin_job_postings.csv")
df = df.sample(5000, random_state=42)
print(f"   ✓ Loaded {len(df)} jobs")

print("\n2. Cleaning data...")
df['job_title'] = df['job_title'].fillna('')
df['company'] = df['company'].fillna('')
df['job_location'] = df['job_location'].fillna('')
df['description'] = df['description'].fillna('')
print(f"   ✓ Data cleaned")

print("\n3. Loading SentenceTransformer model...")
print(f"   ✓ Model loaded")

print("\n4. Creating descriptions for embeddings...")
descriptions = (df['job_title'] + ' ' + df['company'] + ' ' + df['job_location']).tolist()
descriptions = [d if isinstance(d, str) and d.strip() else 'job posting' for d in descriptions]
print(f"   ✓ {len(descriptions)} descriptions ready")

print("\n5. Generating embeddings...")
start = time.time()
embeddings = model.encode(descriptions, show_progress_bar=True)
elapsed = time.time() - start
print(f"   ✓ Generated {len(embeddings)} embeddings in {elapsed:.2f}s")

print("\n6. Extracting skills from all job descriptions...")
jobs_data = []
skill_extraction_stats = {'with_skills': 0, 'without_skills': 0, 'avg_skills': 0}
all_skills = []

for idx in range(len(df)):
    row = df.iloc[idx]
    job_title = str(row.get('job_title', '')) if pd.notna(row.get('job_title')) else ''
    job_desc = str(row.get('description', '')) if pd.notna(row.get('description')) else ''
    
    # Extract skills
    skills = extract_skills_from_job(job_title, job_desc)
    
    if skills:
        skill_extraction_stats['with_skills'] += 1
    else:
        skill_extraction_stats['without_skills'] += 1
    
    all_skills.extend(skills)
    
    jobs_data.append({
        'job_id': idx,
        'job_title': job_title if job_title else 'Job',
        'company': str(row['company']) if pd.notna(row['company']) else 'Company',
        'job_location': str(row['job_location']) if pd.notna(row['job_location']) else 'Location',
        'skills': skills,
    })
    
    if (idx + 1) % 500 == 0:
        print(f"   Processed {idx + 1}/5000 jobs...")

print(f"\n   ✓ Skill Extraction Stats:")
print(f"     - Jobs with skills: {skill_extraction_stats['with_skills']}")
print(f"     - Jobs without skills: {skill_extraction_stats['without_skills']}")
print(f"     - Unique skills found: {len(set(all_skills))}")
print(f"     - Total skill mentions: {len(all_skills)}")

print("\n7. Saving cache...")
cache = {
    'embeddings': embeddings,
    'jobs': jobs_data,
    'model': 'all-MiniLM-L6-v2',
    'count': len(embeddings),
    'skill_stats': skill_extraction_stats
}
with open('embeddings_cache.pkl', 'wb') as f:
    pickle.dump(cache, f)
print(f"   ✓ Saved embeddings_cache.pkl")

print("\n" + "="*60)
print("✓ COMPLETE - 5000 jobs with improved skill extraction")
print("="*60 + "\n")