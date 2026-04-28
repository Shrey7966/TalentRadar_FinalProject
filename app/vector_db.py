import faiss
import numpy as np
import pickle
import os
from app.embedding import get_embeddings

class FAISSVectorDB:
    def __init__(self, dimension=384):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.metadata = []
        self.embeddings_cache = {}
        
    def add_job_metadata(self, job_data):
        """Just store metadata, don't compute embeddings yet"""
        self.metadata.extend(job_data)
        print(f"✓ Added {len(job_data)} jobs to index (metadata only)")
    
    def build_embeddings(self, descriptions):
        """Build embeddings only when needed"""
        print("Building embeddings...")
        embeddings = get_embeddings(descriptions)
        embeddings = np.array(embeddings).astype('float32')
        self.index.add(embeddings)
        print(f"✓ Built embeddings for {len(embeddings)} jobs")
    
    def search(self, query_embedding, k=5):
        if self.index.ntotal == 0:
            return []
        
        query = np.array([query_embedding]).astype('float32')
        distances, indices = self.index.search(query, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata):
                distance = float(distances[0][i])
                similarity = 1 / (1 + distance)
                job = self.metadata[idx]
                job['match_score'] = similarity
                results.append(job)
        
        return results
    
    def get_stats(self):
        return {
            'total_jobs': len(self.metadata),
            'indexed_jobs': self.index.ntotal,
            'dimension': self.dimension
        }