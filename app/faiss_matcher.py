import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

class FAISSMatcher:
    def __init__(self, embeddings, jobs_data):
        """
        Initialize FAISS index with pre-computed embeddings
        
        Args:
            embeddings: numpy array of shape (5000, 384)
            jobs_data: list of job dictionaries
        """
        self.embeddings = np.array(embeddings).astype('float32')
        self.jobs_data = jobs_data
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Create FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(self.embeddings)
        
        print(f"✓ FAISS Index created: {self.index.ntotal} vectors, dimension {dimension}")
    
    def search(self, query_text, k=5):
        """
        Search for top k similar jobs using FAISS
        
        Args:
            query_text: resume text
            k: number of results
            
        Returns:
            list of matched jobs with scores
        """
        # Generate query embedding
        query_embedding = self.model.encode(query_text)
        query_vector = np.array([query_embedding]).astype('float32')
        
        # Search FAISS index
        distances, indices = self.index.search(query_vector, k)
        
        # Convert L2 distance to similarity score (0-1)
        results = []
        for i, idx in enumerate(indices[0]):
            distance = distances[0][i]
            # Convert L2 distance to similarity: similarity = 1 / (1 + distance)
            similarity = 1.0 / (1.0 + distance)
            
            job = self.jobs_data[idx].copy()
            job['match_score'] = round(float(similarity), 2)
            job['distance'] = round(float(distance), 4)
            results.append(job)
        
        return results
    
    def get_stats(self):
        return {
            'total_jobs': self.index.ntotal,
            'dimension': self.embeddings.shape[1],
            'index_type': 'FAISS IndexFlatL2'
        }