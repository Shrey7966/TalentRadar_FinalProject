import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import pickle
import time

print("\n" + "="*60)
print("COMPUTING EMBEDDINGS FOR 5000 JOBS")
print("="*60)

# Load dataset
print("\n1. Loading dataset...")
df = pd.read_csv('data/linkedin_job_postings.csv')
df = df.sample(n=5000, random_state=42)
print(f"   ✓ Loaded {len(df)} jobs")

# Create embedding text from available columns
print("\n2. Creating embedding text...")
df['embedding_text'] = (
    df['job_title'].fillna('') + ' ' +
    df['company'].fillna('') + ' ' +
    df['job_location'].fillna('') + ' ' +
    df['job_level'].fillna('') + ' ' +
    df['job_type'].fillna('')
)

# Load model
print("\n3. Loading SentenceTransformer model (all-mpnet-base-v2)...")
model = SentenceTransformer('all-mpnet-base-v2')

# Generate embeddings
print("\n4. Generating embeddings for 5000 jobs...")
start_time = time.time()
embeddings = model.encode(
    df['embedding_text'].tolist(),
    show_progress_bar=True
)
elapsed = time.time() - start_time
print(f"   ✓ Generated {len(embeddings)} embeddings in {elapsed:.2f}s")
print(f"   ✓ Embedding dimension: {embeddings.shape[1]}")

# Prepare jobs data
print("\n5. Preparing jobs data...")
jobs_data = []
for idx, row in df.iterrows():
    job = {
        'job_title': row['job_title'],
        'company': row['company'],
        'job_location': row['job_location'],
        'job_level': row['job_level'],
        'job_type': row['job_type'],
        'skills': []  # Empty skills (not in dataset)
    }
    jobs_data.append(job)

# Save cache
print("\n6. Saving embeddings cache...")
cache = {
    'embeddings': embeddings.tolist(),
    'jobs': jobs_data,
    'model': 'all-mpnet-base-v2',
    'dimension': embeddings.shape[1]
}

with open('embeddings_cache.pkl', 'wb') as f:
    pickle.dump(cache, f)

print(f"   ✓ Saved embeddings_cache.pkl")
print(f"   ✓ Cache size: {len(cache['jobs'])} jobs")

print("\n" + "="*60)
print("✓ EMBEDDINGS COMPUTED SUCCESSFULLY")
print("="*60 + "\n")