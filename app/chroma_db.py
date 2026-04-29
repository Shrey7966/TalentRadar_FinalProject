import chromadb
from sentence_transformers import SentenceTransformer

class ChromaVectorDB:
    def __init__(self, embeddings, jobs_data):
        """Initialize ChromaDB for vector search"""
        self.client = chromadb.Client()
        self.collection = self.client.create_collection(
            name="jobs",
            metadata={"hnsw:space": "cosine"}
        )
        self.jobs_data = jobs_data
        self.model = SentenceTransformer('all-mpnet-base-v2')
        
        print(f"\n✓ Adding {len(jobs_data)} jobs to ChromaDB...")
        for idx in range(len(jobs_data)):
            job = jobs_data[idx]
            # Handle both list and numpy array
            embedding = embeddings[idx]
            if not isinstance(embedding, list):
                embedding = embedding.tolist()
            
            self.collection.add(
                ids=[str(idx)],
                embeddings=[embedding],
                documents=[job['job_title']],
                metadatas=[{
                    "company": job['company'],
                    "location": job['job_location'],
                }]
            )
        
        print(f"✓ ChromaDB ready: {self.collection.count()} jobs indexed")
    
    def search(self, query_text, k=5):
        """Search for similar jobs"""
        query_embedding = self.model.encode(query_text)
        
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=k,
            include=["documents", "metadatas", "distances"]
        )
        
        formatted = []
        for i in range(len(results['ids'][0])):
            job_idx = int(results['ids'][0][i])
            distance = results['distances'][0][i]
            similarity = 1 / (1 + distance)
            
            job = self.jobs_data[job_idx].copy()
            job['match_score'] = round(similarity, 2)
            formatted.append(job)
        
        return formatted
    
    def get_stats(self):
        return {
            'total_jobs': self.collection.count(),
            'dimension': 768,
            'index_type': 'ChromaDB (HNSW Vector Index - all-mpnet-base-v2)'
        }