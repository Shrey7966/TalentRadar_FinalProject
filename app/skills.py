import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Hard-coded tech skills (for bonus points if found)
TECH_SKILLS = {
    'python', 'java', 'javascript', 'typescript', 'c++', 'golang', 'rust',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes',
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis',
    'react', 'vue', 'angular', 'nodejs',
    'machine learning', 'deep learning', 'tensorflow', 'pytorch',
    'data science', 'pandas', 'numpy',
    'devops', 'ci/cd', 'git', 'github',
    'spring boot', 'spring', 'kafka',
}

def extract_skills_section(text):
    """Extract ONLY the Skills section from resume"""
    match = re.search(
        r'(?:Skills|SKILLS|skills|Skills:|CORE SKILLS|core skills)(.*?)(?:Experience|EXPERIENCE|experience:|Education|EDUCATION|education:|Projects|PROJECTS|Tools|TOOLS|Certifications|CERTIFICATIONS|Highlights|HIGHLIGHTS|$)',
        text,
        re.IGNORECASE | re.DOTALL
    )
    
    if match:
        return match.group(1)
    return ""

def extract_skills(resume_text):
    """Extract skills dynamically from Skills section"""
    
    if not resume_text or len(resume_text) < 30:
        return []
    
    # Get skills section
    skills_section = extract_skills_section(resume_text)
    
    if not skills_section or len(skills_section) < 5:
        return []
    
    skills_lower = skills_section.lower()
    detected_skills = []
    
    # ==========================================
    # STEP 1: Check for hard-coded tech skills
    # ==========================================
    tech_found = []
    for skill in TECH_SKILLS:
        if re.search(r'\b' + re.escape(skill) + r'\b', skills_lower):
            tech_found.append(skill)
    
    # If tech skills found, return only those (high confidence)
    if tech_found:
        return sorted(tech_found)
    
    # ==========================================
    # STEP 2: Extract dynamic domain-specific skills
    # ==========================================
    # Split by common delimiters
    skill_items = re.split(r'[,\n•\-|]', skills_lower)
    skill_items = [s.strip() for s in skill_items if s.strip()]
    
    # Define stop words
    stop_words = set(stopwords.words('english'))
    stop_words.update([
        'skills', 'skill', 'and', 'or', 'the', 'a', 'an', 'in', 'of', 'to', 'for',
        'with', 'on', 'at', 'by', 'from', 'based', 'use', 'using', 'used',
        'knowledge', 'experience', 'expertise', 'proficiency', 'ability',
        'excellent', 'strong', 'advanced', 'intermediate', 'basic',
    ])
    
    for item in skill_items:
        if not item:
            continue
        
        # Clean up
        item = item.strip().strip('•').strip('-').strip('*').strip()
        
        # Skip if too short or only stopwords
        if len(item) < 2:
            continue
        
        words = item.split()
        
        # Skip if ALL words are stopwords
        meaningful_words = [w for w in words if w not in stop_words]
        if not meaningful_words:
            continue
        
        # Skip if looks like a sentence (more than 5 words)
        if len(words) > 5:
            continue
        
        # Skip if contains numbers only
        if re.match(r'^[\d\s]+$', item):
            continue
        
        # Accept skill if:
        # - Multiple words (e.g., "dog walking", "color grading")
        # - Long single word (e.g., "cinematography")
        # - Contains at least one meaningful word
        if len(words) >= 2 or len(item) >= 8:
            detected_skills.append(item)
    
    # ==========================================
    # STEP 3: Clean and deduplicate
    # ==========================================
    # Remove duplicates while preserving order
    seen = set()
    unique_skills = []
    for skill in detected_skills:
        if skill not in seen:
            seen.add(skill)
            unique_skills.append(skill)
    
    # Return top 25 skills
    return unique_skills[:25]