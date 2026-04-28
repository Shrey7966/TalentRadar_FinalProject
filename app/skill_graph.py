import networkx as nx
from collections import defaultdict

class SkillGraph:
    def __init__(self):
        """Build skill relationship graph"""
        self.graph = nx.DiGraph()  # Directed graph (prerequisite relationships)
        self.skill_jobs = defaultdict(list)
        self._build_skill_relationships()
    
    def _build_skill_relationships(self):
        """Define skill relationships and learning paths"""
        
        # Skill relationships: (from_skill, to_skill, weight)
        # Weight = strength of relationship
        relationships = [
            # Programming fundamentals → Advanced
            ("python", "machine learning", 0.9),
            ("python", "data science", 0.9),
            ("java", "backend", 0.85),
            ("javascript", "frontend", 0.9),
            ("javascript", "react", 0.95),
            
            # Cloud & DevOps progression
            ("docker", "kubernetes", 0.85),
            ("aws", "cloud architecture", 0.8),
            ("docker", "devops", 0.8),
            ("kubernetes", "devops", 0.75),
            
            # Data Science progression
            ("sql", "data science", 0.85),
            ("python", "data analysis", 0.8),
            ("data science", "machine learning", 0.9),
            ("machine learning", "deep learning", 0.85),
            ("deep learning", "tensorflow", 0.9),
            ("deep learning", "pytorch", 0.9),
            
            # Web development progression
            ("html", "css", 0.7),
            ("css", "javascript", 0.75),
            ("javascript", "nodejs", 0.8),
            ("nodejs", "backend", 0.8),
            ("react", "nodejs", 0.6),
            
            # DevOps tools
            ("git", "devops", 0.7),
            ("linux", "devops", 0.8),
            ("docker", "ci/cd", 0.75),
            ("git", "ci/cd", 0.8),
            
            # Databases
            ("sql", "mysql", 0.9),
            ("sql", "postgresql", 0.9),
            ("mongodb", "data science", 0.6),
            
            # APIs & Microservices
            ("api", "backend", 0.8),
            ("api", "microservices", 0.85),
            ("nodejs", "microservices", 0.75),
            
            # Misc relationships
            ("git", "github", 0.95),
            ("cloud", "aws", 0.9),
            ("cloud", "azure", 0.9),
        ]
        
        # Add edges to graph
        for source, target, weight in relationships:
            self.graph.add_edge(source, target, weight=weight)
        
        print(f"✓ Skill graph built: {self.graph.number_of_nodes()} skills, {self.graph.number_of_edges()} relationships")
    
    def get_related_skills(self, skill, depth=2):
        """Find skills related to a given skill"""
        if skill not in self.graph:
            return []
        
        related = set()
        visited = {skill}
        queue = [(skill, 0)]
        
        while queue:
            current, current_depth = queue.pop(0)
            
            if current_depth < depth:
                # Get both incoming and outgoing edges
                for neighbor in self.graph.successors(current):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        related.add(neighbor)
                        queue.append((neighbor, current_depth + 1))
                
                for neighbor in self.graph.predecessors(current):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        related.add(neighbor)
                        queue.append((neighbor, current_depth + 1))
        
        return list(related)
    
    def get_learning_path(self, source_skill, target_skill):
        """Find shortest learning path from source to target skill"""
        if source_skill not in self.graph or target_skill not in self.graph:
            return []
        
        if source_skill == target_skill:
            return [source_skill]
        
        try:
            # Try to find path following edges (prerequisites)
            path = nx.shortest_path(self.graph, source_skill, target_skill)
            return path
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []
    
    def recommend_learning(self, current_skills, target_skills):
        """
        Recommend skills to learn to bridge gap from current to target skills
        
        Args:
            current_skills: List of skills candidate has
            target_skills: List of skills job requires
            
        Returns:
            Dict with missing skills and learning recommendations
        """
        current_set = set(current_skills)
        target_set = set(target_skills)
        
        # Direct missing skills
        missing_direct = list(target_set - current_set)
        
        if not missing_direct:
            return {
                'missing_skills': [],
                'recommended_skills': [],
                'learning_paths': {}
            }
        
        # Find recommended (related) skills
        recommended = set()
        for skill in missing_direct:
            related = self.get_related_skills(skill, depth=1)
            # Only recommend if candidate already has it
            candidate_related = [s for s in related if s in current_set]
            recommended.update(candidate_related)
        
        # Remove skills they already have
        recommended = recommended - current_set
        
        # Generate learning paths
        learning_paths = {}
        for missing_skill in missing_direct[:5]:  # Top 5
            # Find which current skill could lead to this missing skill
            for current_skill in current_set:
                path = self.get_learning_path(current_skill, missing_skill)
                if path and len(path) > 1:
                    learning_paths[missing_skill] = path
                    break
        
        return {
            'missing_skills': missing_direct,
            'recommended_skills': list(recommended),
            'learning_paths': learning_paths,
            'total_missing': len(missing_direct),
            'bridge_skills': len(recommended)
        }
    
    def get_stats(self):
        """Get graph statistics"""
        return {
            'total_skills': self.graph.number_of_nodes(),
            'total_relationships': self.graph.number_of_edges(),
            'avg_connections': 2 * self.graph.number_of_edges() / max(self.graph.number_of_nodes(), 1)
        }