import networkx as nx
from collections import defaultdict

class SkillGraph:
    def __init__(self):
        self.graph = nx.Graph()
        self.skill_jobs = defaultdict(list)
        self.build_skill_hierarchy()
        
    def build_skill_hierarchy(self):
        """Build skill relationships from domain knowledge"""
        
        skill_edges = [
            ("python", "machine learning"),
            ("python", "data science"),
            ("java", "backend"),
            ("javascript", "frontend"),
            ("aws", "cloud"),
            ("azure", "cloud"),
            ("gcp", "cloud"),
            ("docker", "devops"),
            ("kubernetes", "devops"),
            ("devops", "cloud"),
            ("sql", "data science"),
            ("data science", "machine learning"),
            ("machine learning", "deep learning"),
            ("tensorflow", "deep learning"),
            ("pytorch", "deep learning"),
            ("react", "frontend"),
            ("node", "backend"),
            ("api", "backend"),
            ("api", "frontend"),
            ("git", "devops"),
            ("linux", "devops"),
            ("mysql", "data science"),
            ("mongodb", "data science"),
        ]
        
        self.graph.add_edges_from(skill_edges)
        print(f"✓ Built skill graph with {self.graph.number_of_nodes()} skills and {self.graph.number_of_edges()} relationships")
    
    def add_job_to_graph(self, job_id, skills):
        """Associate job with its required skills"""
        for skill in skills:
            self.skill_jobs[skill].append(job_id)
    
    def get_related_skills(self, skill, depth=2):
        """Get skills related to given skill"""
        if skill not in self.graph:
            return set()
        
        related = set()
        visited = {skill}
        queue = [(skill, 0)]
        
        while queue:
            current_skill, current_depth = queue.pop(0)
            
            if current_depth < depth:
                for neighbor in self.graph.neighbors(current_skill):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        related.add(neighbor)
                        queue.append((neighbor, current_depth + 1))
        
        return related
    
    def get_skill_path(self, skill1, skill2):
        """Find learning path from skill1 to skill2"""
        if skill1 not in self.graph or skill2 not in self.graph:
            return []
        
        try:
            path = nx.shortest_path(self.graph, skill1, skill2)
            return path
        except nx.NetworkXNoPath:
            return []
    
    def recommend_learning_path(self, resume_skills, job_skills):
        """Recommend what skills to learn to get job"""
        missing = set(job_skills) - set(resume_skills)
        
        if not missing:
            return {'direct_skills': [], 'related_skills': []}
        
        related_to_learn = set()
        for skill in missing:
            related = self.get_related_skills(skill, depth=1)
            related_to_learn.update(related)
        
        related_to_learn = related_to_learn - set(resume_skills)
        
        return {
            'direct_skills': list(missing),
            'related_skills': list(related_to_learn),
            'learning_paths': {
                skill: self.get_skill_path(list(resume_skills)[0] if resume_skills else 'python', skill)
                for skill in list(missing)[:3]
            }
        }
    
    def get_stats(self):
        """Get graph statistics"""
        return {
            'total_skills': self.graph.number_of_nodes(),
            'total_relationships': self.graph.number_of_edges(),
            'average_connections': 2 * self.graph.number_of_edges() / max(self.graph.number_of_nodes(), 1)
        }