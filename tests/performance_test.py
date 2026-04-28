import time
import requests
import json
from pathlib import Path

class PerformanceTest:
    def __init__(self, api_url="http://127.0.0.1:8000"):
        self.api_url = api_url
        self.results = {}
    
    def test_api_startup_time(self):
        """Measure API startup time"""
        print("\n" + "="*60)
        print("TEST 1: API Response Time")
        print("="*60)
        
        try:
            start = time.time()
            response = requests.get(f"{self.api_url}/status", timeout=5)
            elapsed = time.time() - start
            
            if response.status_code == 200:
                print(f"✓ API Status: {response.status_code}")
                print(f"✓ Response Time: {elapsed:.4f} seconds")
                self.results['api_response_time'] = elapsed
                return True
            else:
                print(f"✗ API Error: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def test_vector_db_stats(self):
        """Get Vector DB statistics"""
        print("\n" + "="*60)
        print("TEST 2: Vector Database Statistics")
        print("="*60)
        
        try:
            response = requests.get(f"{self.api_url}/status", timeout=5)
            data = response.json()
            
            vector_stats = data.get('vector_db', {})
            print(f"✓ Jobs Loaded: {vector_stats.get('jobs_loaded', 'N/A')}")
            print(f"✓ Embedding Dimension: {vector_stats.get('dimension', 'N/A')}")
            print(f"✓ Index Type: {vector_stats.get('type', 'N/A')}")
            
            self.results['vector_db_jobs'] = vector_stats.get('jobs_loaded', 0)
            return True
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def test_skill_graph_stats(self):
        """Get Skill Graph statistics"""
        print("\n" + "="*60)
        print("TEST 3: Skill Graph Statistics")
        print("="*60)
        
        try:
            response = requests.get(f"{self.api_url}/status", timeout=5)
            data = response.json()
            
            graph_stats = data.get('skill_graph', {})
            print(f"✓ Total Skills: {graph_stats.get('total_skills', 'N/A')}")
            print(f"✓ Relationships: {graph_stats.get('relationships', 'N/A')}")
            print(f"✓ Avg Connections: {graph_stats.get('avg_connections', 'N/A')}")
            
            self.results['skill_graph_skills'] = graph_stats.get('total_skills', 0)
            self.results['skill_graph_relationships'] = graph_stats.get('relationships', 0)
            return True
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def test_matching_performance(self, resume_path):
        """Test resume matching performance"""
        print("\n" + "="*60)
        print("TEST 4: Resume Matching Performance")
        print("="*60)
        
        try:
            with open(resume_path, 'rb') as f:
                files = {'file': ('resume.pdf', f, 'application/pdf')}
                
                start = time.time()
                response = requests.post(
                    f"{self.api_url}/match",
                    files=files,
                    timeout=60
                )
                elapsed = time.time() - start
            
            if response.status_code == 200:
                data = response.json()
                num_matches = len(data.get('matches', []))
                num_skills = len(data.get('resume_skills', []))
                
                print(f"✓ Matching Time: {elapsed:.4f} seconds")
                print(f"✓ Resume Skills Extracted: {num_skills}")
                print(f"✓ Job Matches Found: {num_matches}")
                
                self.results['matching_time'] = elapsed
                self.results['skills_extracted'] = num_skills
                self.results['matches_found'] = num_matches
                
                # Print top match details
                if num_matches > 0:
                    top_match = data['matches'][0]
                    print(f"\n  Top Match: {top_match['job_title']}")
                    print(f"  Score: {top_match['match_score']}")
                    print(f"  Company: {top_match['company']}")
                
                return True
            else:
                print(f"✗ API Error: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def test_scalability(self):
        """Test system scalability metrics"""
        print("\n" + "="*60)
        print("TEST 5: Scalability Analysis")
        print("="*60)
        
        try:
            response = requests.get(f"{self.api_url}/status", timeout=5)
            data = response.json()
            
            jobs_loaded = data['vector_db']['jobs_loaded']
            dimension = data['vector_db']['dimension']
            
            # Calculate memory estimate
            # Each embedding: dimension * 4 bytes (float32)
            memory_per_job = dimension * 4  # bytes
            total_memory_mb = (jobs_loaded * memory_per_job) / (1024 * 1024)
            
            print(f"✓ Jobs Indexed: {jobs_loaded}")
            print(f"✓ Embedding Dimension: {dimension}")
            print(f"✓ Estimated Memory Usage: {total_memory_mb:.2f} MB")
            print(f"✓ Memory per Job: {memory_per_job} bytes")
            
            # Scalability estimate
            max_jobs_1gb = int((1024 * 1024 * 1024) / memory_per_job)
            print(f"✓ Estimated Capacity (1GB): {max_jobs_1gb:,} jobs")
            
            self.results['estimated_memory_mb'] = total_memory_mb
            self.results['scalability_1gb'] = max_jobs_1gb
            
            return True
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def test_accuracy_metrics(self, resume_path):
        """Test matching accuracy"""
        print("\n" + "="*60)
        print("TEST 6: Matching Accuracy Metrics")
        print("="*60)
        
        try:
            with open(resume_path, 'rb') as f:
                files = {'file': ('resume.pdf', f, 'application/pdf')}
                response = requests.post(
                    f"{self.api_url}/match",
                    files=files,
                    timeout=60
                )
            
            if response.status_code == 200:
                data = response.json()
                matches = data.get('matches', [])
                
                scores = [m['match_score'] for m in matches]
                avg_score = sum(scores) / len(scores) if scores else 0
                max_score = max(scores) if scores else 0
                min_score = min(scores) if scores else 0
                
                print(f"✓ Match Scores: {scores}")
                print(f"✓ Average Score: {avg_score:.4f}")
                print(f"✓ Best Match: {max_score:.4f}")
                print(f"✓ Worst Match: {min_score:.4f}")
                print(f"✓ Score Range: {max_score - min_score:.4f}")
                
                self.results['avg_match_score'] = avg_score
                self.results['best_match_score'] = max_score
                self.results['worst_match_score'] = min_score
                
                return True
            else:
                print(f"✗ API Error: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def generate_report(self):
        """Generate performance report"""
        print("\n" + "="*60)
        print("PERFORMANCE TEST REPORT")
        print("="*60)
        
        print("\n📊 KEY METRICS:")
        for key, value in self.results.items():
            if isinstance(value, float):
                print(f"  • {key}: {value:.4f}")
            else:
                print(f"  • {key}: {value}")
        
        # Summary
        print("\n✓ SUMMARY:")
        print(f"  • API Response Time: {self.results.get('api_response_time', 'N/A')} sec")
        print(f"  • Matching Time: {self.results.get('matching_time', 'N/A')} sec")
        print(f"  • Jobs Indexed: {self.results.get('vector_db_jobs', 'N/A')}")
        print(f"  • Skills in Graph: {self.results.get('skill_graph_skills', 'N/A')}")
        print(f"  • Average Match Score: {self.results.get('avg_match_score', 'N/A')}")
        
        return self.results

# Run tests
if __name__ == "__main__":
    tester = PerformanceTest()
    
    # Find resume file
    resume_paths = list(Path('.').glob('**/*.pdf'))
    resume_path = resume_paths[0] if resume_paths else None
    
    print("\n🚀 TALENTRADAR PERFORMANCE TEST SUITE")
    print("="*60)
    
    # Run all tests
    tester.test_api_startup_time()
    tester.test_vector_db_stats()
    tester.test_skill_graph_stats()
    tester.test_scalability()
    
    if resume_path:
        print(f"\nUsing resume: {resume_path}")
        tester.test_matching_performance(resume_path)
        tester.test_accuracy_metrics(resume_path)
    else:
        print("\n⚠️ No resume PDF found - skipping matching tests")
    
    # Generate report
    results = tester.generate_report()
    
    # Save report
    with open('performance_report.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n✓ Report saved to performance_report.json")
    print("="*60)