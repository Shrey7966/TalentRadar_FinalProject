import numpy as np
from sentence_transformers import SentenceTransformer

class VectorMatcher:
    def __init__(self, embeddings, jobs_data):
        """
        Simple vector matcher without FAISS library.
        Works reliably on any platform.
        """
        self.embeddings = np.array(embeddings).astype('float32')
        self.jobs_data = jobs_data
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print(f"✓ Vector Matcher initialized: {len(self.jobs_data)} jobs, dimension {self.embeddings.shape[1]}")
    
    def search(self, query_text, k=5):
        """
        Find top k similar jobs using cosine similarity.
        No FAISS - pure numpy implementation.
        """
        # Generate query embedding
        query_embedding = self.model.encode(query_text)
        query_vector = np.array([query_embedding]).astype('float32')
        
        # Calculate cosine similarity with all jobs
        # cosine_similarity = (A · B) / (|A| × |B|)
        dot_product = np.dot(self.embeddings, query_vector.T).flatten()
        
        norm_jobs = np.linalg.norm(self.embeddings, axis=1)
        norm_query = np.linalg.norm(query_vector)
        
        cosine_similarities = dot_product / (norm_jobs * norm_query + 1e-8)
        
        # Get top k indices
        top_indices = np.argsort(cosine_similarities)[::-1][:k]
        
        # Format results
        results = []
        for idx in top_indices:
            job = self.jobs_data[idx].copy()
            job['match_score'] = round(float(cosine_similarities[idx]), 2)
            results.append(job)
        
        return results
    
    def get_stats(self):
        return {
            'total_jobs': len(self.jobs_data),
            'dimension': self.embeddings.shape[1],
            'index_type': 'Pure NumPy Cosine Similarity'
        }