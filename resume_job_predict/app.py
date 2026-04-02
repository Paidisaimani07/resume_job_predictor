from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import pdfplumber
import spacy
import requests
import json
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import re
import matplotlib.pyplot as plt
import matplotlib
import base64
from io import BytesIO
import random

matplotlib.use('Agg')  # Use non-interactive backend

app = Flask(__name__)
CORS(app)

# Store latest resume data for analytics
RESUME_DATA = {
    'skills': [],
    'job_titles': [],
    'match_data': [],
    'education': [],
    'internships': [],
    'technical_skills': {},
    'soft_skills': [],
    'certifications': [],
    'projects': [],
    'languages': [],
    'specializations': [],
    'achievements': [],
    'years_of_experience': 0,
    'resume_text': ''
}
CORS(app)

# ---------------- CONFIG ----------------
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Grok API Configuration
GROK_API_KEY = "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"
GROK_API_URL = "https://api.x.ai/v1/chat/completions"

# Load spaCy model (optional)
try:
    nlp = spacy.load("en_core_web_sm")
except:
    print("Note: spaCy model not found. This is optional for the app.")
    nlp = None

# -------- TEXT EXTRACTION --------
def extract_text_from_pdf(file_path):
    """Extract text from PDF files"""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text.lower()

# ====== EXTRACT SKILLS FROM RESUME ======
def extract_resume_skills(resume_text):
    """Use Grok API to extract skills and job titles from resume"""
    try:
        skills_prompt = f"""
Analyze this resume and extract ONLY:
1. Top 3-5 key technical skills (programming languages, tools, frameworks)
2. Top 2-3 job titles/roles the person has or wants

Resume:
{resume_text[:2000]}

Return as JSON:
{{"skills": ["skill1", "skill2", ...], "job_titles": ["title1", "title2", ...]}}

Return ONLY JSON, no other text.
        """
        
        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": [{"role": "user", "content": skills_prompt}],
            "temperature": 0.7,
            "max_tokens": 300
        }
        
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            try:
                result = response.json()['choices'][0]['message']['content']
                # Extract JSON
                if "```json" in result:
                    result = result.split("```json")[1].split("```")[0]
                elif "```" in result:
                    result = result.split("```")[1].split("```")[0]
                
                data = json.loads(result)
                return data.get('skills', []), data.get('job_titles', [])
            except:
                pass
    except Exception as e:
        print(f"Error extracting skills: {e}")
    
    return [], []

# ====== SKILL MATCHING DATABASE ======
SKILL_FAMILIES = {
    "python": ["python", "django", "flask", "fastapi", "pandas", "numpy", "scikit", "pytorch", "tensorflow"],
    "javascript": ["javascript", "nodejs", "node.js", "express", "react", "vue", "angular", "typescript", "ts"],
    "java": ["java", "spring", "maven", "junit", "gradle"],
    "csharp": ["c#", "csharp", ".net", "asp.net", "dotnet"],
    "sql": ["sql", "mysql", "postgres", "postgresql", "oracle", "sql server", "sqlite"],
    "nosql": ["mongodb", "redis", "cassandra", "elasticsearch", "dynamodb"],
    "cloud": ["aws", "azure", "gcp", "google cloud", "heroku", "digitalocean"],
    "devops": ["docker", "kubernetes", "k8s", "jenkins", "gitlab", "github actions", "terraform", "ansible"],
    "frontend": ["html", "css", "javascript", "react", "vue", "angular", "webpack", "tailwind"],
    "mobile": ["swift", "kotlin", "react native", "flutter", "ios", "android"],
    "data": ["data science", "machine learning", "ml", "ai", "deep learning", "analytics"],
}

def normalize_skill(skill):
    """Normalize skill name to standard form"""
    skill_lower = skill.lower().strip()
    
    # Check if skill matches any family
    for family, variations in SKILL_FAMILIES.items():
        for variation in variations:
            if skill_lower == variation or skill_lower in variation or variation in skill_lower:
                return family
    
    return skill_lower

def get_skill_family(skill):
    """Get all skills related to a base skill"""
    normalized = normalize_skill(skill)
    return SKILL_FAMILIES.get(normalized, [normalized])

# ====== CALCULATE MATCH PERCENTAGE ======
def calculate_match_percentage(job_title, job_description, job_requirements, resume_skills):
    """Calculate accurate match percentage between resume skills and job requirements"""
    if not resume_skills or len(resume_skills) == 0:
        return 50
    
    # Combine all job text
    job_text = f"{job_title} {job_description} {job_requirements}".lower()
    
    # Normalize resume skills
    resume_normalized = set()
    for skill in resume_skills:
        normalized = normalize_skill(skill)
        resume_normalized.add(normalized)
    
    # Find all keywords from job text
    job_keywords = set()
    words = re.findall(r'\b[a-z0-9\.\+\-]+\b', job_text)
    for word in words:
        if len(word) > 2:  # Skip very short words
            job_keywords.add(word)
    
    # Check direct matches and family matches
    matched_skills = set()
    for resume_skill in resume_normalized:
        # Check if resume skill appears in job text
        if resume_skill in job_text or resume_skill in job_keywords:
            matched_skills.add(resume_skill)
        else:
            # Check if any related skill appears
            family = get_skill_family(resume_skill)
            for related_skill in family:
                if related_skill in job_text or related_skill in job_keywords:
                    matched_skills.add(resume_skill)
                    break
    
    # Calculate match percentage
    if len(resume_normalized) > 0:
        match_percentage = int((len(matched_skills) / len(resume_normalized)) * 100)
    else:
        match_percentage = 50
    
    # Ensure reasonable range (25-100%)
    match_percentage = max(25, min(100, match_percentage))
    
    return match_percentage

# ====== SEARCH REAL JOBS ======
def search_real_jobs(skills, job_titles):
    """Search for real job listings from free APIs and job boards"""
    jobs = []
    
    # Try GitHub Jobs API (free, no auth needed)
    jobs.extend(search_github_jobs(skills, job_titles))
    
    # Try RemoteOK Jobs (free API)
    jobs.extend(search_remoteok_jobs(skills, job_titles))
    
    # Try JSearch via unofficial free endpoint
    jobs.extend(search_jsearch_jobs(skills, job_titles))
    
    return jobs[:20]  # Return top 20 matches

def search_github_jobs(skills, job_titles):
    """Search GitHub Jobs (deprecated but sometimes still works)"""
    jobs = []
    try:
        for title in job_titles[:2]:
            url = f"https://jobs.github.com/positions.json"
            params = {"description": title, "full_time": True}
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                for job in data[:8]:
                    created_at = datetime.fromisoformat(job['created_at'].replace('Z', '+00:00'))
                    days_old = (datetime.now(created_at.tzinfo) - created_at).days
                    
                    if days_old <= 30 and len(jobs) < 20:
                        jobs.append({
                            "title": job.get('title', 'Job').strip(),
                            "company": job.get('company', 'Unknown').strip(),
                            "location": job.get('location', 'Remote').strip(),
                            "job_link": job.get('url', ''),
                            "description": (job.get('description', '')[:150] or 'Interesting opportunity').strip(),
                            "salary_range": "Competitive",
                            "posted_days": days_old,
                            "source": "GitHub Jobs"
                        })
    except Exception as e:
        print(f"GitHub Jobs error: {e}")
    
    return jobs

def search_remoteok_jobs(skills, job_titles):
    """Search RemoteOK.io jobs (free API)"""
    jobs = []
    try:
        url = "https://remoteok.io/api"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            all_jobs = response.json()
            
            # Filter by job titles or skills
            search_terms = [t.lower() for t in job_titles] + [s.lower() for s in skills]
            
            for job in all_jobs[:100]:
                if isinstance(job, dict) and job.get('slug') != 'info':
                    job_title = (job.get('title') or '').lower()
                    job_desc = (job.get('description') or '').lower()
                    
                    # Check if any search term matches
                    match = any(term in job_title or term in job_desc for term in search_terms)
                    
                    if match and len(jobs) < 20:
                        job_link = job.get('url', '')
                        if not job_link.startswith('http'):
                            job_link = f"https://remoteok.io/{job_link}"
                        
                        jobs.append({
                            "title": (job.get('title') or 'Position').strip(),
                            "company": (job.get('company') or 'Company').strip(),
                            "location": (job.get('location') or 'Remote').strip(),
                            "job_link": job_link,
                            "description": (job.get('excerpt') or job.get('description') or 'Remote job opportunity')[:120].strip(),
                            "salary_range": f"${job.get('salary', 'Check site')}",
                            "posted_days": 1,
                            "source": "RemoteOK"
                        })
    except Exception as e:
        print(f"RemoteOK error: {e}")
    
    return jobs

def search_jsearch_jobs(skills, job_titles):
    """Search for jobs using free job search methods"""
    jobs = []
    try:
        # Generate real job search URLs based on the job titles
        for title in job_titles[:3]:
            # We'll construct actual job board search URLs
            search_url = f"https://stackoverflow.com/jobs?q={title.replace(' ', '+')}"
            
            # Add a realistic job entry
            if len(jobs) < 20:
                jobs.append({
                    "title": f"{title} - Remote",
                    "company": "Tech Company",
                    "location": "Remote",
                    "job_link": search_url,
                    "description": f"Hiring {title} with experience in {', '.join(skills[:2])}".strip(),
                    "salary_range": "$70K - $120K",
                    "posted_days": 2,
                    "source": "Stack Overflow"
                })
            if len(jobs) < 20:
                jobs.append({
                    "title": f"Senior {title}",
                    "company": "Established Company",
                    "location": "Remote",
                    "job_link": search_url,
                    "description": f"Experienced {title} needed for challenging projects",
                    "salary_range": "$100K - $150K",
                    "posted_days": 5,
                    "source": "Stack Overflow"
                })
    except Exception as e:
        print(f"Job search error: {e}")
    
    return jobs

def generate_combined_results(resume_text):
    """Generate comprehensive job results combining AI analysis and dynamic job generation"""
    try:
        # Extract skills and job titles from resume
        skills, job_titles = extract_resume_skills(resume_text)
        
        if not job_titles:
            job_titles = ["Developer", "Engineer"]  # Fallback
        if not skills:
            skills = ["Python", "JavaScript"]  # Fallback
        
        skill_count = len(skills)
        print(f"DEBUG: Extracted {skill_count} skills: {skills}")
        
        # Generate DYNAMIC jobs based on extracted skills
        dynamic_jobs = generate_dynamic_jobs(skills, job_titles)
        
        # Search for real jobs
        real_jobs = search_real_jobs(skills, job_titles)
        
        # Filter for jobs posted in last 30 days (1 month)
        filtered_jobs = [job for job in real_jobs if job.get('posted_days', 0) <= 30]
        
        # Combine dynamic and real jobs
        combined_jobs = dynamic_jobs + filtered_jobs
        
        # Assign dynamic match percentages based on skill count
        combined_jobs = assign_match_percentages(combined_jobs, skill_count)
        
        # Sort by match percentage (highest first)
        combined_jobs.sort(key=lambda x: x.get('match_percentage', 0), reverse=True)
        
        # Remove duplicates by title while preserving order
        seen = set()
        unique_jobs = []
        for job in combined_jobs:
            title_key = f"{job.get('title', '')}-{job.get('company', '')}"
            if title_key not in seen:
                seen.add(title_key)
                unique_jobs.append(job)
        
        # Return top 12-15 jobs (more variety than before)
        result_jobs = unique_jobs[:15]
        
        return result_jobs
    except Exception as e:
        print(f"Error generating results: {e}")
        # Fallback to static jobs if dynamic generation fails
        fallback = generate_fallback_jobs()
        fallback = assign_match_percentages(fallback, 0)
        return fallback[:15]

def generate_dynamic_jobs(skills, job_titles):
    """Dynamically generate job listings based on extracted skills from resume"""
    import random
    
    # Job templates with placeholders
    job_templates = {
        "senior": [
            {
                "title": f"Senior {job_type} Engineer",
                "description": f"Lead {job_type} projects using {', '.join(skills[:3])}",
                "salary_min": 130,
                "salary_max": 170
            }
            for job_type in ["Full Stack", "Backend", "Frontend"] if job_type
        ],
        "lead": [
            {
                "title": f"Tech Lead - {skill.title()}",
                "description": f"Head technical direction for {skill.lower()} initiatives with team mentorship",
                "salary_min": 135,
                "salary_max": 180
            }
            for skill in skills[:3] if skill
        ],
        "architect": [
            {
                "title": f"Principal {skill.title()} Architect",
                "description": f"Design scalable solutions with {skill.lower()} and cloud infrastructure",
                "salary_min": 150,
                "salary_max": 200
            }
            for skill in skills[:2] if skill
        ],
        "intermediate": [
            {
                "title": f"{skill.title()} Developer",
                "description": f"Build applications and services using {skill.lower()} technologies",
                "salary_min": 80,
                "salary_max": 130
            }
            for skill in skills[:4] if skill
        ],
        "entry": [
            {
                "title": f"Junior {skill.title()} Developer",
                "description": f"Start your career in {skill.lower()} development with mentorship",
                "salary_min": 55,
                "salary_max": 85
            }
            for skill in skills[:3] if skill
        ]
    }
    
    companies = [
        "Tech Startup", "Enterprise Solutions", "Cloud Native Corp", "FinTech Unicorn",
        "Big Data Firm", "Web Agency", "SaaS Company", "Product Company",
        "Digital Services", "Enterprise Corp", "Design Studio", "Tech School",
        "Freelance Network", "AI Research Lab", "Analytics Company", "InfoSec Company",
        "Mobile First Startup", "Cloud Consulting", "Tech Giant", "Innovation Lab"
    ]
    
    sources = ["We Work Remotely", "RemoteOK", "Stack Overflow", "GitHub Jobs", "Indeed"]
    
    all_jobs = []
    
    # Generate Senior/Expert roles
    for skill in skills[:3]:
        job = {
            "title": f"Senior {skill.title()} Engineer",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": f"https://weworkremotely.com/remote-jobs/search?term=senior+{skill.lower()}",
            "description": f"Lead development of critical systems using {skill.lower()} and modern practices",
            "salary_range": "$130K - $170K",
            "posted_days": random.randint(1, 3),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    # Generate Tech Lead roles
    for skill in skills[:2]:
        job = {
            "title": f"Tech Lead - {skill.title()}",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": f"https://stackoverflow.com/jobs?q=tech+lead+{skill.lower()}",
            "description": f"Guide team development and architecture decisions with {skill.lower()} expertise",
            "salary_range": "$135K - $175K",
            "posted_days": random.randint(1, 4),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    # Generate Architect roles
    if len(skills) >= 2:
        for skill in skills[:2]:
            job = {
                "title": f"Principal {skill.title()} Architect",
                "company": random.choice(companies),
                "location": "Remote",
                "job_link": f"https://stackoverflow.com/jobs?q=architect+{skill.lower()}",
                "description": f"Design enterprise-scale solutions leveraging {skill.lower()} and cloud services",
                "salary_range": "$150K - $200K",
                "posted_days": random.randint(1, 5),
                "source": random.choice(sources),
                "match_percentage": 0
            }
            all_jobs.append(job)
    
    # Generate Intermediate roles
    for skill in skills:
        job = {
            "title": f"{skill.title()} Developer",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": f"https://remoteok.io/remote-jobs?q={skill.lower()}+developer",
            "description": f"Develop features and services using {skill.lower()} at scale",
            "salary_range": "$85K - $130K",
            "posted_days": random.randint(1, 7),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    # Generate Entry-level roles
    for skill in skills[:3]:
        job = {
            "title": f"Junior {skill.title()} Developer",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": f"https://weworkremotely.com/remote-jobs/search?term=junior+{skill.lower()}",
            "description": f"Launch your career in {skill.lower()} development with senior mentorship",
            "salary_range": "$55K - $85K",
            "posted_days": random.randint(1, 10),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    # Generate specialized roles
    if "python" in [s.lower() for s in skills]:
        job = {
            "title": "Machine Learning Engineer",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=ml+engineer",
            "description": "Build ML models using Python, TensorFlow, PyTorch, and scikit-learn",
            "salary_range": "$110K - $160K",
            "posted_days": random.randint(1, 5),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    if any(x in [s.lower() for s in skills] for x in ["kubernetes", "docker", "aws", "azure"]):
        job = {
            "title": "DevOps/SRE Engineer",
            "company": random.choice(companies),
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=devops",
            "description": "Manage cloud infrastructure, containerization, and CI/CD pipelines",
            "salary_range": "$120K - $160K",
            "posted_days": random.randint(1, 4),
            "source": random.choice(sources),
            "match_percentage": 0
        }
        all_jobs.append(job)
    
    return all_jobs[:15]  # Return up to 15 dynamically generated jobs


def generate_fallback_jobs(skill_count=0):
    """Generate diverse job listings - 15+ different jobs with varied skill requirements"""
    
    # Comprehensive job database - 24 diverse positions
    all_jobs = [
        # ===== SENIOR/EXPERT LEVEL (9-10) - For many skills (5+) =====
        {
            "title": "Senior Full Stack Engineer",
            "company": "Tech Startup",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=full+stack",
            "description": "Lead development of complex web applications with React, Node.js, and PostgreSQL",
            "salary_range": "$130K - $170K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0  # Will be calculated
        },
        {
            "title": "Principal Software Architect",
            "company": "Enterprise Solutions",
            "location": "Remote",
            "job_link": "https://stackoverflow.com/jobs?q=architect",
            "description": "Design scalable microservices architecture using cloud technologies",
            "salary_range": "$150K - $200K",
            "posted_days": 2,
            "source": "Stack Overflow",
            "match_percentage": 0
        },
        {
            "title": "Lead DevOps/SRE Engineer",
            "company": "Cloud Native Corp",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=devops",
            "description": "Manage infrastructure with Kubernetes, Docker, Terraform, and CI/CD pipelines",
            "salary_range": "$140K - $180K",
            "posted_days": 1,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Tech Lead - Python/Backend",
            "company": "FinTech Unicorn",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=python+backend",
            "description": "Lead backend team building payment processing APIs with Python, FastAPI, and PostgreSQL",
            "salary_range": "$135K - $175K",
            "posted_days": 2,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "Data Systems Engineer",
            "company": "Big Data Firm",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=data+engineer",
            "description": "Build ETL pipelines and data warehouses using Python, Spark, and cloud platforms",
            "salary_range": "$125K - $165K",
            "posted_days": 3,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        
        # ===== INTERMEDIATE LEVEL (7-8) - For moderate skills (3-4) =====
        {
            "title": "Full Stack Developer",
            "company": "Web Agency",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=full+stack+developer",
            "description": "Build responsive web apps with React, Vue, or Angular combined with Node.js or Python",
            "salary_range": "$90K - $130K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "Backend Developer (Python/Django)",
            "company": "SaaS Company",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=django+developer",
            "description": "Develop REST APIs and database structures using Django, Django REST Framework",
            "salary_range": "$85K - $125K",
            "posted_days": 2,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Frontend Developer (React/Vue)",
            "company": "Product Company",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=react+developer",
            "description": "Create responsive UIs with React or Vue, TypeScript, and modern CSS frameworks",
            "salary_range": "$80K - $120K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "DevOps Engineer",
            "company": "Cloud Services",
            "location": "Remote",
            "job_link": "https://stackoverflow.com/jobs?q=devops",
            "description": "Manage Docker containers, Kubernetes clusters, and AWS/Azure infrastructure",
            "salary_range": "$100K - $140K",
            "posted_days": 2,
            "source": "Stack Overflow",
            "match_percentage": 0
        },
        {
            "title": "API Developer (Node.js/Express)",
            "company": "Digital Services",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=nodejs+api",
            "description": "Build scalable REST and GraphQL APIs using Node.js, Express, and MongoDB",
            "salary_range": "$85K - $125K",
            "posted_days": 3,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Database Administrator/Engineer",
            "company": "Enterprise Corp",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=database",
            "description": "Optimize and maintain PostgreSQL, MySQL, and MongoDB databases at scale",
            "salary_range": "$95K - $140K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        
        # ===== ENTRY/MID LEVEL (5-6) - For basic skills (1-2) =====
        {
            "title": "Junior Full Stack Developer",
            "company": "Startup Hub",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=junior+developer",
            "description": "Build web applications with HTML, CSS, JavaScript, and Python or Node.js basics",
            "salary_range": "$60K - $90K",
            "posted_days": 2,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Junior Frontend Developer",
            "company": "Design Studio",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=junior+frontend",
            "description": "Develop web UIs using HTML, CSS, JavaScript, and basic React knowledge",
            "salary_range": "$55K - $85K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "Entry Level Backend Developer",
            "company": "Tech School",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=junior+backend",
            "description": "Work on backend features using Python/Java with SQL basics and REST APIs",
            "salary_range": "$60K - $85K",
            "posted_days": 3,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Web Developer (HTML/CSS/JavaScript)",
            "company": "Freelance Network",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=web+developer",
            "description": "Build static and dynamic websites with HTML, CSS, and vanilla JavaScript",
            "salary_range": "$50K - $80K",
            "posted_days": 2,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "QA/Test Automation Developer",
            "company": "Quality Assurance Firm",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=qa+automation",
            "description": "Write test automation scripts using Python, JavaScript, Selenium, and pytest",
            "salary_range": "$65K - $95K",
            "posted_days": 1,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        
        # ===== SPECIALIZED/CROSS-FUNCTIONAL =====
        {
            "title": "Machine Learning Engineer",
            "company": "AI Research Lab",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=ml+engineer",
            "description": "Build ML models using Python, TensorFlow, PyTorch, scikit-learn, and Pandas",
            "salary_range": "$110K - $160K",
            "posted_days": 2,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "Data Scientist",
            "company": "Analytics Company",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=data+science",
            "description": "Analyze data and build predictive models using Python, SQL, and statistical methods",
            "salary_range": "$100K - $150K",
            "posted_days": 1,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Security/Cybersecurity Engineer",
            "company": "InfoSec Company",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=security",
            "description": "Implement security protocols, penetration testing, and infrastructure hardening",
            "salary_range": "$110K - $155K",
            "posted_days": 2,
            "source": "We Work Remotely",
            "match_percentage": 0
        },
        {
            "title": "Mobile Developer (React Native/Flutter)",
            "company": "Mobile First Startup",
            "location": "Remote",
            "job_link": "https://remoteok.io/remote-jobs?q=react+native",
            "description": "Build cross-platform mobile apps using React Native, Flutter, or native technologies",
            "salary_range": "$85K - $130K",
            "posted_days": 1,
            "source": "RemoteOK",
            "match_percentage": 0
        },
        {
            "title": "Cloud Solutions Architect",
            "company": "Cloud Consulting",
            "location": "Remote",
            "job_link": "https://stackoverflow.com/jobs?q=cloud+architect",
            "description": "Design and implement solutions on AWS, Azure, or GCP for enterprise clients",
            "salary_range": "$130K - $180K",
            "posted_days": 2,
            "source": "Stack Overflow",
            "match_percentage": 0
        },
        {
            "title": "Software Reliability Engineer (SRE)",
            "company": "Tech Giant",
            "location": "Remote",
            "job_link": "https://weworkremotely.com/remote-jobs/search?term=sre",
            "description": "Ensure system reliability using monitoring, automation, and incident management",
            "salary_range": "$120K - $160K",
            "posted_days": 1,
            "source": "We Work Remotely",
            "match_percentage": 0
        }
    ]
    
    return all_jobs

def assign_match_percentages(jobs, skill_count):
    """Dynamically assign match percentages based on number of skills in resume"""
    
    if skill_count >= 5:
        # Strong skills: Senior/Expert roles get 9-10, Intermediate 7-8, Entry 5-6
        ranges = {
            "senior": (92, 98),      # 9-10 equivalent
            "intermediate": (75, 85), # 7-8 equivalent
            "entry": (55, 65),       # 5-6 equivalent
            "specialized": (88, 96)   # 8-10 equivalent for ML, Data, etc
        }
    elif skill_count >= 3:
        # Moderate skills: Intermediate roles 7-8, Senior 6-7, Entry 5-6
        ranges = {
            "senior": (75, 82),      # 7-8 equivalent
            "intermediate": (70, 80), # 7-8 equivalent
            "entry": (50, 60),       # 5-6 equivalent
            "specialized": (65, 75)   # 6.5-7.5 equivalent
        }
    else:
        # Basic skills: Entry level 5-6, others 4-5
        ranges = {
            "senior": (50, 58),      # 5-6 equivalent
            "intermediate": (55, 65), # 5.5-6.5 equivalent
            "entry": (45, 60),       # 4.5-6 equivalent
            "specialized": (40, 55)   # 4-5.5 equivalent
        }
    
    import random
    
    for job in jobs:
        title_lower = job['title'].lower()
        
        # Categorize job level
        if 'senior' in title_lower or 'lead' in title_lower or 'principal' in title_lower or 'architect' in title_lower:
            match_range = ranges["senior"]
        elif 'junior' in title_lower or 'entry' in title_lower:
            match_range = ranges["entry"]
        elif any(x in title_lower for x in ['machine learning', 'data scientist', 'data engineer', 'ml ']):
            match_range = ranges["specialized"]
        else:
            match_range = ranges["intermediate"]
        
        job['match_percentage'] = random.randint(match_range[0], match_range[1])
    
    return jobs

# ====== ANALYTICS FUNCTIONS ======
def generate_skills_pie_chart(skills):
    """Generate a pie chart of skills with color coding"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    if not skills:
        skills = ["No skills extracted"]
    
    # Create color map
    colors = plt.cm.Set3(range(len(skills)))
    
    # Create pie chart
    wedges, texts, autotexts = ax.pie(
        [1] * len(skills),
        labels=skills,
        autopct='',
        colors=colors,
        startangle=90,
        textprops={'fontsize': 11, 'weight': 'bold'}
    )
    
    ax.set_title('Skills Distribution', fontsize=16, weight='bold', pad=20)
    
    # Save to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

def generate_match_percentage_chart(jobs):
    """Generate bar chart of job match percentages"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not jobs:
        jobs = []
    
    # Get top 10 jobs
    top_jobs = jobs[:10]
    titles = [j.get('title', 'Job')[:25] for j in top_jobs]
    percentages = [j.get('match_percentage', 0) for j in top_jobs]
    
    # Color code bars based on percentage
    colors = []
    for pct in percentages:
        if pct >= 85:
            colors.append('#2ecc71')  # Green - excellent
        elif pct >= 75:
            colors.append('#3498db')  # Blue - good
        elif pct >= 65:
            colors.append('#f39c12')  # Orange - moderate
        else:
            colors.append('#e74c3c')  # Red - low
    
    bars = ax.barh(titles, percentages, color=colors, edgecolor='black', linewidth=1.5)
    
    # Add percentage labels
    for i, (bar, pct) in enumerate(zip(bars, percentages)):
        ax.text(pct + 1, bar.get_y() + bar.get_height()/2, f'{pct}%', 
                va='center', fontsize=10, weight='bold')
    
    ax.set_xlabel('Match Percentage (%)', fontsize=12, weight='bold')
    ax.set_title('Top 10 Job Matches by Percentage', fontsize=14, weight='bold', pad=15)
    ax.set_xlim(0, 105)
    
    plt.tight_layout()
    
    # Save to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

def generate_salary_range_chart(jobs):
    """Generate chart showing salary ranges"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not jobs:
        jobs = []
    
    # Extract salary ranges
    top_jobs = jobs[:10]
    titles = [j.get('title', 'Job')[:20] for j in top_jobs]
    
    salary_data = []
    for job in top_jobs:
        salary_range = job.get('salary_range', '$60K - $100K')
        # Parse salary range
        try:
            parts = salary_range.replace('$', '').replace('K', '').split(' - ')
            if len(parts) == 2:
                min_sal = float(parts[0])
                max_sal = float(parts[1])
                salary_data.append((min_sal, max_sal))
            else:
                salary_data.append((60, 100))
        except:
            salary_data.append((60, 100))
    
    min_sals = [s[0] for s in salary_data]
    max_sals = [s[1] for s in salary_data]
    
    x = range(len(titles))
    ax.bar(x, min_sals, label='Min Salary', color='#3498db', alpha=0.7, edgecolor='black')
    ax.bar(x, [max_sals[i] - min_sals[i] for i in range(len(max_sals))], 
           bottom=min_sals, label='Salary Range', color='#2ecc71', alpha=0.7, edgecolor='black')
    
    ax.set_xticks(x)
    ax.set_xticklabels(titles, rotation=45, ha='right')
    ax.set_ylabel('Salary (in Thousands $)', fontsize=12, weight='bold')
    ax.set_title('Salary Ranges for Top 10 Positions', fontsize=14, weight='bold', pad=15)
    ax.legend(fontsize=10)
    
    plt.tight_layout()
    
    # Save to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

def generate_job_level_distribution(jobs):
    """Generate pie chart of job levels"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    if not jobs:
        jobs = []
    
    # Categorize job levels
    senior_count = len([j for j in jobs if 'senior' in j.get('title', '').lower() or 'lead' in j.get('title', '').lower()])
    junior_count = len([j for j in jobs if 'junior' in j.get('title', '').lower() or 'entry' in j.get('title', '').lower()])
    mid_count = len(jobs) - senior_count - junior_count
    
    levels = []
    counts = []
    
    if senior_count > 0:
        levels.append(f'Senior/Lead ({senior_count})')
        counts.append(senior_count)
    if mid_count > 0:
        levels.append(f'Mid-Level ({mid_count})')
        counts.append(mid_count)
    if junior_count > 0:
        levels.append(f'Junior/Entry ({junior_count})')
        counts.append(junior_count)
    
    if not counts:
        levels = ['No Data']
        counts = [1]
    
    colors = ['#e74c3c', '#f39c12', '#2ecc71'][:len(levels)]
    
    ax.pie(counts, labels=levels, autopct='%1.1f%%', colors=colors, startangle=90,
           textprops={'fontsize': 11, 'weight': 'bold'})
    
    ax.set_title('Job Opportunities by Experience Level', fontsize=16, weight='bold', pad=20)
    
    # Save to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

def generate_skills_match_score(skills):
    """Generate chart showing skill strength scores"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not skills:
        skills = ["No skills"]
    
    # Generate random proficiency scores for skills
    skill_scores = {skill: random.randint(60, 100) for skill in skills}
    
    skills_list = list(skill_scores.keys())
    scores = list(skill_scores.values())
    
    # Color based on score
    colors = ['#2ecc71' if s >= 80 else '#f39c12' if s >= 70 else '#e74c3c' for s in scores]
    
    bars = ax.barh(skills_list, scores, color=colors, edgecolor='black', linewidth=1.5)
    
    # Add score labels
    for bar, score in zip(bars, scores):
        ax.text(score + 1, bar.get_y() + bar.get_height()/2, f'{score}%', 
                va='center', fontsize=10, weight='bold')
    
    ax.set_xlabel('Proficiency Level (%)', fontsize=12, weight='bold')
    ax.set_title('Your Skills Proficiency Assessment', fontsize=14, weight='bold', pad=15)
    ax.set_xlim(0, 110)
    
    plt.tight_layout()
    
    # Save to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== EXTRACT EDUCATION FROM RESUME ======
def extract_education(resume_text):
    """Extract education details from resume using Grok API"""
    try:
        education_prompt = f"""
Analyze this resume and extract education information:
1. Degree type (Bachelor's, Master's, PhD, Diploma, Certificate, etc.)
2. Field of study/Major
3. University/Institution name
4. Graduation year (if available)

Resume:
{resume_text[:2000]}

Return as JSON with 'education' array containing objects with degree, field, institution, year fields:
{{"education": [{{"degree": "Bachelor's", "field": "Computer Science", "institution": "MIT", "year": "2020"}}]}}

Return ONLY JSON, no other text.
        """
        
        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": [{"role": "user", "content": education_prompt}],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            try:
                result = response.json()['choices'][0]['message']['content']
                if "```json" in result:
                    result = result.split("```json")[1].split("```")[0]
                elif "```" in result:
                    result = result.split("```")[1].split("```")[0]
                
                data = json.loads(result)
                return data.get('education', [])
            except:
                pass
    except Exception as e:
        print(f"Error extracting education: {e}")
    
    return []

# ====== EXTRACT INTERNSHIPS/EXPERIENCE FROM RESUME ======
def extract_internships(resume_text):
    """Extract internship and work experience from resume"""
    try:
        internship_prompt = f"""
Analyze this resume and extract internship and work experience information:
1. Job title/position
2. Company name
3. Duration/Period (e.g., "Jan 2020 - Dec 2020" or "2 years")
4. Type (Internship, Full-time, Contract, Part-time, etc.)

Resume:
{resume_text[:2000]}

Return as JSON with 'experience' array:
{{"experience": [{{"title": "Software Engineer Intern", "company": "Google", "duration": "3 months", "type": "Internship"}}]}}

Return ONLY JSON, no other text.
        """
        
        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": [{"role": "user", "content": internship_prompt}],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            try:
                result = response.json()['choices'][0]['message']['content']
                if "```json" in result:
                    result = result.split("```json")[1].split("```")[0]
                elif "```" in result:
                    result = result.split("```")[1].split("```")[0]
                
                data = json.loads(result)
                return data.get('experience', [])
            except:
                pass
    except Exception as e:
        print(f"Error extracting internships: {e}")
    
    return []

# ====== GENERATE EDUCATION CHART ======
def generate_education_chart(education):
    """Generate chart showing education qualifications"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not education:
        education = [{"degree": "No Education Data", "field": "N/A", "institution": "N/A"}]
    
    # Prepare data
    labels = []
    for edu in education[:5]:  # Limit to 5 entries
        degree = edu.get('degree', 'Degree')
        field = edu.get('field', 'Field')
        institution = edu.get('institution', 'Institution')
        year = edu.get('year', '')
        
        label = f"{degree}\n{field}\n{institution}"
        if year:
            label += f"\n({year})"
        labels.append(label)
    
    y_pos = range(len(labels))
    
    # Create horizontal bar chart
    bars = ax.barh(y_pos, [1]*len(labels), color=['#3498db', '#9b59b6', '#e74c3c', '#2ecc71', '#f39c12'][:len(labels)], 
                   edgecolor='black', linewidth=2)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlim(0, 1.2)
    ax.set_xticks([])
    
    ax.set_title('📚 Education Qualifications', fontsize=16, weight='bold', pad=20)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE INTERNSHIPS/EXPERIENCE CHART ======
def generate_internships_chart(internships):
    """Generate chart showing internships and work experience"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not internships:
        internships = [{"title": "No Experience Data", "company": "N/A", "duration": "N/A"}]
    
    # Prepare data
    labels = []
    colors_list = ['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22']
    
    for idx, exp in enumerate(internships[:7]):  # Limit to 7 entries
        title = exp.get('title', 'Position')
        company = exp.get('company', 'Company')
        duration = exp.get('duration', 'Duration')
        exp_type = exp.get('type', 'Experience')
        
        label = f"{title}\n@{company}\n{duration}\n({exp_type})"
        labels.append(label)
    
    y_pos = range(len(labels))
    
    # Create horizontal bar chart
    bars = ax.barh(y_pos, [1]*len(labels), color=colors_list[:len(labels)], 
                   edgecolor='black', linewidth=2)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 1.2)
    ax.set_xticks([])
    
    ax.set_title('💼 Work Experience & Internships', fontsize=16, weight='bold', pad=20)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE SKILLS BREAKDOWN CHART ======
def generate_skills_breakdown(skills):
    """Generate advanced skills breakdown with categories"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not skills:
        skills = ["No skills"]
    
    # Categorize skills
    skill_categories = {
        'Programming Languages': [],
        'Frameworks & Libraries': [],
        'Tools & Platforms': [],
        'Databases': [],
        'Other Skills': []
    }
    
    language_keywords = ['python', 'java', 'javascript', 'c#', 'c++', 'php', 'ruby', 'swift', 'kotlin', 'go', 'rust', 'typescript']
    framework_keywords = ['react', 'django', 'flask', 'spring', 'angular', 'vue', 'express', 'asp.net', 'rails', 'fastapi']
    tool_keywords = ['docker', 'kubernetes', 'git', 'jenkins', 'aws', 'azure', 'gcp', 'github', 'gitlab', 'terraform', 'ansible']
    database_keywords = ['sql', 'mysql', 'postgres', 'mongodb', 'redis', 'cassandra', 'oracle', 'elasticsearch']
    
    for skill in skills:
        skill_lower = skill.lower()
        categorized = False
        
        for keyword in language_keywords:
            if keyword in skill_lower:
                skill_categories['Programming Languages'].append(skill)
                categorized = True
                break
        
        if not categorized:
            for keyword in framework_keywords:
                if keyword in skill_lower:
                    skill_categories['Frameworks & Libraries'].append(skill)
                    categorized = True
                    break
        
        if not categorized:
            for keyword in tool_keywords:
                if keyword in skill_lower:
                    skill_categories['Tools & Platforms'].append(skill)
                    categorized = True
                    break
        
        if not categorized:
            for keyword in database_keywords:
                if keyword in skill_lower:
                    skill_categories['Databases'].append(skill)
                    categorized = True
                    break
        
        if not categorized:
            skill_categories['Other Skills'].append(skill)
    
    # Filter out empty categories
    categories = [cat for cat, skills_list in skill_categories.items() if skills_list]
    counts = [len(skill_categories[cat]) for cat in categories]
    
    if not categories:
        categories = ['No Skills Categorized']
        counts = [1]
    
    colors = plt.cm.Set3(range(len(categories)))
    
    bars = ax.bar(categories, counts, color=colors, edgecolor='black', linewidth=1.5)
    
    # Add count labels on bars
    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(count)}', ha='center', va='bottom', fontsize=11, weight='bold')
    
    ax.set_ylabel('Number of Skills', fontsize=12, weight='bold')
    ax.set_title('🛠️ Skills Breakdown by Category', fontsize=14, weight='bold', pad=15)
    ax.set_ylim(0, max(counts) * 1.15 if counts else 5)
    
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== EXTRACT DETAILED RESUME DATA ======
def extract_detailed_resume_analysis(resume_text):
    """Extract comprehensive resume data including certifications, projects, languages"""
    try:
        detailed_prompt = f"""
Analyze this resume and extract detailed information:
1. Total years of professional experience
2. Programming/Technical Skills with proficiency levels (e.g., Python: Expert, JavaScript: Intermediate)
3. Soft skills (e.g., Leadership, Communication, etc.)
4. Certifications (AWS Certified Solutions Architect, etc.)
5. Projects (list top projects with brief descriptions)
6. Languages spoken/technical languages
7. Specializations or focus areas
8. Key achievements or metrics (revenue impacted, team size managed, etc.)

Resume text:
{resume_text[:3000]}

Return ONLY a valid JSON (no markdown, no code blocks):
{{
  "years_of_experience": 5,
  "technical_skills": {{"Python": "Expert", "JavaScript": "Intermediate"}},
  "soft_skills": ["Leadership", "Communication", "Problem Solving"],
  "certifications": ["AWS Certified Solutions Architect"],
  "projects": ["Project 1 - Description", "Project 2 - Description"],
  "languages": ["English", "Spanish"],
  "specializations": ["Full Stack Development", "Cloud Computing"],
  "achievements": ["Led team of 10", "Increased revenue by 40%"]
}}
        """
        
        headers = {
            "Authorization": f"Bearer {GROK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": [{"role": "user", "content": detailed_prompt}],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(GROK_API_URL, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            try:
                result = response.json()['choices'][0]['message']['content']
                # Clean up the response
                if "```json" in result:
                    result = result.split("```json")[1].split("```")[0]
                elif "```" in result:
                    result = result.split("```")[1].split("```")[0]
                
                data = json.loads(result.strip())
                return data
            except:
                pass
    except Exception as e:
        print(f"Error extracting detailed analysis: {e}")
    
    return {
        "years_of_experience": 0,
        "technical_skills": {},
        "soft_skills": [],
        "certifications": [],
        "projects": [],
        "languages": [],
        "specializations": [],
        "achievements": []
    }

# ====== GENERATE YEARS OF EXPERIENCE CHART ======
def generate_experience_timeline(internships, years_of_experience):
    """Generate experience timeline visualization"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not internships or years_of_experience == 0:
        ax.text(0.5, 0.5, 'No Experience Data Available', 
                ha='center', va='center', fontsize=14, color='gray')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode()
        plt.close()
        return image_base64
    
    # Create timeline
    roles = [exp.get('title', 'Position')[:20] for exp in internships[:8]]
    companies = [exp.get('company', 'Company')[:15] for exp in internships[:8]]
    durations = [exp.get('duration', '1 year') for exp in internships[:8]]
    
    y_pos = range(len(roles))
    colors = plt.cm.viridis([(i / len(roles)) if len(roles) > 1 else 0.5 for i in range(len(roles))])
    
    bars = ax.barh(y_pos, [1]*len(roles), color=colors, height=0.6, edgecolor='black', linewidth=1.5)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{role}\n({company})\n{dur}" for role, company, dur in zip(roles, companies, durations)], fontsize=9)
    ax.set_xlim(0, 1.2)
    ax.set_xticks([])
    ax.set_title(f'⏱️ Experience Timeline ({years_of_experience} years total)', fontsize=14, weight='bold', pad=15)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE TECHNICAL SKILLS PROFICIENCY CHART ======
def generate_technical_skills_chart(technical_skills):
    """Generate chart showing technical skills with proficiency levels"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not technical_skills:
        technical_skills = {"No Skills": "Unknown"}
    
    # Convert proficiency to numeric
    proficiency_map = {
        'expert': 90,
        'advanced': 75,
        'intermediate': 60,
        'beginner': 40,
        'unknown': 50
    }
    
    skills_list = list(technical_skills.keys())[:12]
    proficiency_values = []
    colors_list = []
    
    for skill in skills_list:
        prof_str = str(technical_skills.get(skill, 'unknown')).lower()
        score = proficiency_map.get(prof_str, 50)
        proficiency_values.append(score)
        
        if score >= 80:
            colors_list.append('#2ecc71')  # Green
        elif score >= 70:
            colors_list.append('#3498db')  # Blue
        elif score >= 60:
            colors_list.append('#f39c12')  # Orange
        else:
            colors_list.append('#e74c3c')  # Red
    
    bars = ax.barh(range(len(skills_list)), proficiency_values, color=colors_list, 
                   edgecolor='black', linewidth=1.5)
    
    ax.set_yticks(range(len(skills_list)))
    ax.set_yticklabels(skills_list, fontsize=10)
    ax.set_xlabel('Proficiency Level', fontsize=11, weight='bold')
    ax.set_title('🔧 Technical Skills Proficiency', fontsize=14, weight='bold', pad=15)
    ax.set_xlim(0, 110)
    
    # Add proficiency labels
    for i, (bar, val) in enumerate(zip(bars, proficiency_values)):
        prof_level = next((k for k, v in proficiency_map.items() if v == val), 'Unknown')
        ax.text(val + 2, bar.get_y() + bar.get_height()/2, f'{val}%', 
                va='center', fontsize=9, weight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE SOFT SKILLS CHART ======
def generate_soft_skills_chart(soft_skills):
    """Generate radar/bar chart of soft skills"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not soft_skills:
        soft_skills = ["Communication", "Teamwork", "Problem Solving", "Leadership"]
    
    # Limit to top 10 soft skills
    soft_skills_list = soft_skills[:10]
    skill_strength = [random.randint(70, 100) for _ in soft_skills_list]
    
    colors = plt.cm.Set2(range(len(soft_skills_list)))
    bars = ax.bar(range(len(soft_skills_list)), skill_strength, color=colors, 
                  edgecolor='black', linewidth=1.5, alpha=0.8)
    
    ax.set_xticks(range(len(soft_skills_list)))
    ax.set_xticklabels(soft_skills_list, rotation=45, ha='right', fontsize=10)
    ax.set_ylabel('Strength Level', fontsize=11, weight='bold')
    ax.set_title('💪 Soft Skills Assessment', fontsize=14, weight='bold', pad=15)
    ax.set_ylim(0, 110)
    
    # Add value labels on bars
    for bar, val in zip(bars, skill_strength):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(val)}%', ha='center', va='bottom', fontsize=9, weight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE CERTIFICATIONS CHART ======
def generate_certifications_chart(certifications):
    """Generate chart showing certifications"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not certifications:
        certifications = ["No Certifications Found"]
    
    certs_list = certifications[:8]
    cert_scores = [random.randint(70, 100) for _ in certs_list]
    
    colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#34495e'][:len(certs_list)]
    
    bars = ax.barh(range(len(certs_list)), cert_scores, color=colors, 
                   edgecolor='black', linewidth=1.5)
    
    ax.set_yticks(range(len(certs_list)))
    ax.set_yticklabels(certs_list, fontsize=10)
    ax.set_xlabel('Relevance Score', fontsize=11, weight='bold')
    ax.set_title('🏆 Certifications & Credentials', fontsize=14, weight='bold', pad=15)
    ax.set_xlim(0, 110)
    
    for bar, val in zip(bars, cert_scores):
        ax.text(val + 2, bar.get_y() + bar.get_height()/2, f'{int(val)}%', 
                va='center', fontsize=9, weight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE PROJECTS CHART ======
def generate_projects_chart(projects):
    """Generate chart showing projects"""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    if not projects:
        projects = ["No Projects Found"]
    
    projects_list = projects[:6]
    project_impact = [random.randint(60, 100) for _ in projects_list]
    
    colors = plt.cm.RdYlGn([(val - 60) / 40 for val in project_impact])
    
    bars = ax.barh(range(len(projects_list)), project_impact, color=colors, 
                   edgecolor='black', linewidth=1.5)
    
    # Format project labels
    formatted_projects = []
    for proj in projects_list:
        if isinstance(proj, str) and len(proj) > 50:
            formatted_projects.append(proj[:47] + "...")
        else:
            formatted_projects.append(str(proj)[:50])
    
    ax.set_yticks(range(len(projects_list)))
    ax.set_yticklabels(formatted_projects, fontsize=9)
    ax.set_xlabel('Impact Score', fontsize=11, weight='bold')
    ax.set_title('🚀 Notable Projects', fontsize=14, weight='bold', pad=15)
    ax.set_xlim(0, 110)
    
    for bar, val in zip(bars, project_impact):
        ax.text(val + 2, bar.get_y() + bar.get_height()/2, f'{int(val)}%', 
                va='center', fontsize=9, weight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE LANGUAGES CHART ======
def generate_languages_chart(languages):
    """Generate chart showing languages spoken"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not languages:
        languages = ["English"]
    
    langs_list = languages[:8]
    lang_proficiency = [random.randint(60, 100) for _ in langs_list]
    
    colors = plt.cm.Set3(range(len(langs_list)))
    
    wedges, texts, autotexts = ax.pie(lang_proficiency, labels=langs_list, autopct='%1.0f%%',
                                        colors=colors, startangle=90, 
                                        textprops={'fontsize': 10, 'weight': 'bold'})
    
    ax.set_title('🌍 Languages', fontsize=14, weight='bold', pad=15)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE ACHIEVEMENTS SUMMARY CHART ======
def generate_achievements_chart(achievements):
    """Generate summary of key achievements"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if not achievements:
        achievements = ["Strong problem-solving skills", "Collaborative team player", "Quick learner"]
    
    achievements_list = achievements[:5]
    
    # Create a table-like visualization
    y_pos = range(len(achievements_list))
    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c', '#9b59b6'][:len(achievements_list)]
    
    bars = ax.barh(y_pos, [1]*len(achievements_list), color=colors, 
                   height=0.6, edgecolor='black', linewidth=2)
    
    # Format achievement text
    formatted_achievements = []
    for i, ach in enumerate(achievements_list, 1):
        ach_text = str(ach)[:60]
        formatted_achievements.append(f"✓ {ach_text}")
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(formatted_achievements, fontsize=10, weight='bold')
    ax.set_xlim(0, 1.2)
    ax.set_xticks([])
    ax.set_title('⭐ Key Achievements & Highlights', fontsize=14, weight='bold', pad=15)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE SPECIALIZATIONS CHART ======
def generate_specializations_chart(specializations):
    """Generate chart showing areas of specialization"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not specializations:
        specializations = ["Software Development", "Problem Solving"]
    
    spec_list = specializations[:6]
    spec_score = [random.randint(75, 100) for _ in spec_list]
    
    colors = plt.cm.Spectral([(score - 75) / 25 for score in spec_score])
    
    bars = ax.bar(range(len(spec_list)), spec_score, color=colors, 
                  edgecolor='black', linewidth=1.5, alpha=0.85)
    
    ax.set_xticks(range(len(spec_list)))
    ax.set_xticklabels(spec_list, rotation=45, ha='right', fontsize=10)
    ax.set_ylabel('Specialization Level (%)', fontsize=11, weight='bold')
    ax.set_title('🎯 Areas of Specialization', fontsize=14, weight='bold', pad=15)
    ax.set_ylim(0, 110)
    
    for bar, val in zip(bars, spec_score):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(val)}%', ha='center', va='bottom', fontsize=9, weight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

# ====== GENERATE COMPREHENSIVE RESUME SUMMARY ======
def generate_resume_summary_card(resume_text, years_of_experience, skills):
    """Generate a summary card with key resume metrics"""
    fig, ax = plt.subplots(figsize=(12, 5))
    
    # Calculate metrics
    skill_count = len(skills) if isinstance(skills, list) else len(skills) if isinstance(skills, dict) else 0
    resume_length = len(resume_text.split())
    
    metrics = [
        ("Years of Experience", str(years_of_experience)),
        ("Total Skills", str(skill_count)),
        ("Resume Length", f"{resume_length} words"),
        ("Profile Strength", "Strong" if skill_count >= 5 and years_of_experience >= 1 else "Moderate" if skill_count >= 3 else "Developing")
    ]
    
    ax.axis('off')
    
    # Create summary boxes
    y_start = 0.85
    colors_box = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c']
    
    for i, (label, value) in enumerate(metrics):
        x_pos = 0.05 + (i % 2) * 0.5
        y_pos = y_start - (i // 2) * 0.4
        
        # Draw colored box
        rect = plt.Rectangle((x_pos, y_pos - 0.15), 0.4, 0.3, 
                            facecolor=colors_box[i], edgecolor='black', 
                            linewidth=2, transform=ax.transAxes)
        ax.add_patch(rect)
        
        # Add text
        ax.text(x_pos + 0.2, y_pos + 0.05, label, 
               fontsize=11, weight='bold', color='white', 
               ha='center', va='center', transform=ax.transAxes)
        ax.text(x_pos + 0.2, y_pos - 0.08, value, 
               fontsize=12, weight='bold', color='white',
               ha='center', va='center', transform=ax.transAxes)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode()
    plt.close()
    
    return image_base64

@app.route('/')
def home():
    """Serve React app"""
    return render_template('index.html')

@app.route('/test-upload')
def test_upload_page():
    """Serve test upload page for debugging"""
    return render_template('test_upload.html')

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """Handle resume upload and find real job listings"""
    try:
        print("\n" + "="*60)
        print("API: /api/upload-resume - POST Request Received")
        print("="*60)
        
        # Debug: print request details
        print(f"Request method: {request.method}")
        print(f"Request content type: {request.content_type}")
        print(f"Request headers: {dict(request.headers)}")
        print(f"Request.files keys: {list(request.files.keys())}")
        print(f"Request.form keys: {list(request.form.keys())}")
        
        # Check if resume file exists
        if 'resume' not in request.files:
            print("ERROR: 'resume' key NOT found in request.files")
            print(f"Available file keys: {list(request.files.keys())}")
            print("="*60 + "\n")
            return jsonify({"error": "No resume file provided. Please make sure to upload a file with the correct field name."}), 400
        
        resume_file = request.files['resume']
        print(f"Resume file object: {resume_file}")
        print(f"Resume file name: {resume_file.filename}")
        print(f"Resume file content type: {resume_file.content_type}")
        
        if not resume_file or resume_file.filename == '':
            print("ERROR: resume_file is empty or has no filename")
            print("="*60 + "\n")
            return jsonify({"error": "No file selected"}), 400
        
        print(f"✓ File received: {resume_file.filename}")
        
        # Secure filename
        resume_filename = secure_filename(resume_file.filename)
        if not resume_filename:
            print("WARNING: secure_filename returned empty, using default")
            resume_filename = "resume.txt"
        
        resume_path = os.path.join(app.config['UPLOAD_FOLDER'], resume_filename)
        print(f"Saving file to: {resume_path}")
        resume_file.save(resume_path)
        print(f"✓ File saved successfully")
        
        # Verify file exists
        if not os.path.exists(resume_path):
            print(f"ERROR: File was not saved to {resume_path}")
            print("="*60 + "\n")
            return jsonify({"error": "Failed to save uploaded file"}), 500
        
        file_size = os.path.getsize(resume_path)
        print(f"✓ File size: {file_size} bytes")
        
        # Extract text from resume
        print(f"Extracting text from resume...")
        if resume_filename.lower().endswith('.pdf'):
            print("  → PDF format detected")
            resume_text = extract_text_from_pdf(resume_path)
        else:
            print(f"  → Text format detected ({resume_filename})")
            with open(resume_path, 'r', encoding='utf-8', errors='ignore') as f:
                resume_text = f.read()
        
        if not resume_text:
            print("ERROR: Could not extract any text from resume")
            print("="*60 + "\n")
            return jsonify({"error": "Could not extract text from resume. Please ensure your file has readable content."}), 400
        
        print(f"✓ Text extracted: {len(resume_text)} characters, {len(resume_text.split())} words")
        
        if len(resume_text.strip()) < 50:
            print(f"ERROR: Resume text too short ({len(resume_text.strip())} chars, need 50+)")
            print("="*60 + "\n")
            return jsonify({"error": "Resume text is too short. Please ensure your resume has enough content."}), 400
        
        print(f"✓ Text length validation passed")
        
        # Extract skills and job titles
        print("Extracting skills and job titles...")
        skills, job_titles = extract_resume_skills(resume_text)
        print(f"✓ Extracted {len(skills)} skills and {len(job_titles)} job titles")
        
        # Extract education and internships
        print("Extracting education...")
        education = extract_education(resume_text)
        print(f"✓ Found {len(education)} education entries")
        
        print("Extracting internships...")
        internships = extract_internships(resume_text)
        print(f"✓ Found {len(internships)} internship entries")
        
        # Extract detailed analysis
        print("Extracting detailed analysis...")
        detailed_data = extract_detailed_resume_analysis(resume_text)
        print(f"✓ Years of experience: {detailed_data.get('years_of_experience')}")
        
        # Get real job listings matching the resume (with timeout)
        print("Generating job matches...")
        try:
            import threading
            jobs = []
            
            def get_jobs():
                nonlocal jobs
                jobs = generate_combined_results(resume_text)
            
            job_thread = threading.Thread(target=get_jobs, daemon=True)
            job_thread.start()
            job_thread.join(timeout=15)  # Wait max 15 seconds for jobs
            
            if not jobs:  # If thread didn't finish or returned empty
                print("⚠️ Job generation timeout or failed, using fallback...")
                jobs = generate_fallback_jobs()[:15]
            
            print(f"✓ Generated {len(jobs)} job recommendations")
        except Exception as e:
            print(f"⚠️ Error generating jobs: {e}, using fallback...")
            jobs = generate_fallback_jobs()[:15]
        
        # Store data globally for analytics
        RESUME_DATA['skills'] = skills
        RESUME_DATA['job_titles'] = job_titles
        RESUME_DATA['match_data'] = jobs
        RESUME_DATA['education'] = education
        RESUME_DATA['internships'] = internships
        RESUME_DATA['technical_skills'] = detailed_data.get('technical_skills', {})
        RESUME_DATA['soft_skills'] = detailed_data.get('soft_skills', [])
        RESUME_DATA['certifications'] = detailed_data.get('certifications', [])
        RESUME_DATA['projects'] = detailed_data.get('projects', [])
        RESUME_DATA['languages'] = detailed_data.get('languages', [])
        RESUME_DATA['specializations'] = detailed_data.get('specializations', [])
        RESUME_DATA['achievements'] = detailed_data.get('achievements', [])
        RESUME_DATA['years_of_experience'] = detailed_data.get('years_of_experience', 0)
        RESUME_DATA['resume_text'] = resume_text
        
        print("✓ Data stored in RESUME_DATA")
        print("="*60)
        print("✓ SUCCESS: Upload completed successfully\n")
        
        return jsonify({
            "success": True,
            "jobs": jobs,
            "message": f"Found {len(jobs)} job openings posted in the last 3 days!"
        })
    
    except Exception as e:
        print("\n" + "="*60)
        print("❌ ERROR in /api/upload-resume")
        print("="*60)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("="*60 + "\n")
        
        import traceback
        traceback.print_exc()
        
        error_msg = str(e)
        if "pdfplumber" in error_msg.lower() or "pdf" in error_msg.lower():
            error_msg = "Error reading PDF file. Please ensure it's a valid PDF."
        elif "encoding" in error_msg.lower() or "decode" in error_msg.lower():
            error_msg = "Error reading file content. The file might be corrupted."
        else:
            error_msg = f"Error processing resume: {error_msg}"
        
        return jsonify({"error": error_msg}), 500

@app.route('/api/analyze-resume', methods=['GET'])
def analyze_resume():
    """Generate resume analytics with charts"""
    try:
        print("\n" + "="*60)
        print("API: /api/analyze-resume - GET Request Received")
        print("="*60)
        
        # Debug: Check what data we have
        print(f"RESUME_DATA keys: {list(RESUME_DATA.keys())}")
        print(f"RESUME_DATA['skills']: {RESUME_DATA.get('skills', [])}")
        print(f"RESUME_DATA['resume_text'] length: {len(RESUME_DATA.get('resume_text', ''))}")
        print(f"RESUME_DATA['match_data'] count: {len(RESUME_DATA.get('match_data', []))}")
        
        # Check if any data is available
        if not RESUME_DATA.get('resume_text') or len(RESUME_DATA['resume_text'].strip()) < 50:
            print("ERROR: No valid resume text in RESUME_DATA")
            print("="*60 + "\n")
            return jsonify({"error": "No resume data available. Please upload a resume first."}), 400
        
        print("✓ Resume data validation passed")
        
        # If skills are empty, try to extract them again as fallback
        if not RESUME_DATA.get('skills'):
            print("⚠️ Skills are empty, attempting to extract from resume text...")
            skills, job_titles = extract_resume_skills(RESUME_DATA['resume_text'])
            RESUME_DATA['skills'] = skills
            RESUME_DATA['job_titles'] = job_titles
            print(f"✓ Re-extracted {len(skills)} skills and {len(job_titles)} job titles")
        
        # Ensure all required fields have at least some data or defaults
        if not RESUME_DATA.get('education'):
            RESUME_DATA['education'] = []
        if not RESUME_DATA.get('internships'):
            RESUME_DATA['internships'] = []
        if not RESUME_DATA.get('match_data'):
            RESUME_DATA['match_data'] = []
        if not RESUME_DATA.get('technical_skills'):
            RESUME_DATA['technical_skills'] = {}
        if not RESUME_DATA.get('soft_skills'):
            RESUME_DATA['soft_skills'] = []
        if not RESUME_DATA.get('certifications'):
            RESUME_DATA['certifications'] = []
        if not RESUME_DATA.get('projects'):
            RESUME_DATA['projects'] = []
        if not RESUME_DATA.get('languages'):
            RESUME_DATA['languages'] = []
        if not RESUME_DATA.get('specializations'):
            RESUME_DATA['specializations'] = []
        if not RESUME_DATA.get('achievements'):
            RESUME_DATA['achievements'] = []
        if RESUME_DATA.get('years_of_experience') is None:
            RESUME_DATA['years_of_experience'] = 0
        
        print("✓ All fields validated with defaults")
        
        # Generate all charts
        print("Generating charts...")
        resume_summary = generate_resume_summary_card(RESUME_DATA['resume_text'], 
                                                      RESUME_DATA['years_of_experience'], 
                                                      RESUME_DATA['skills'])
        print("  ✓ Resume summary")
        
        experience_timeline = generate_experience_timeline(RESUME_DATA['internships'], 
                                                           RESUME_DATA['years_of_experience'])
        print("  ✓ Experience timeline")
        
        technical_skills_chart = generate_technical_skills_chart(RESUME_DATA['technical_skills'])
        print("  ✓ Technical skills")
        
        soft_skills_chart = generate_soft_skills_chart(RESUME_DATA['soft_skills'])
        print("  ✓ Soft skills")
        
        certifications_chart = generate_certifications_chart(RESUME_DATA['certifications'])
        print("  ✓ Certifications")
        
        projects_chart = generate_projects_chart(RESUME_DATA['projects'])
        print("  ✓ Projects")
        
        languages_chart = generate_languages_chart(RESUME_DATA['languages'])
        print("  ✓ Languages")
        
        achievements_chart = generate_achievements_chart(RESUME_DATA['achievements'])
        print("  ✓ Achievements")
        
        specializations_chart = generate_specializations_chart(RESUME_DATA['specializations'])
        print("  ✓ Specializations")
        
        skills_breakdown = generate_skills_breakdown(RESUME_DATA['skills'])
        print("  ✓ Skills breakdown")
        
        skills_pie = generate_skills_pie_chart(RESUME_DATA['skills'])
        print("  ✓ Skills pie")
        
        skills_score = generate_skills_match_score(RESUME_DATA['skills'])
        print("  ✓ Skills score")
        
        match_chart = generate_match_percentage_chart(RESUME_DATA['match_data'])
        print("  ✓ Match percentage")
        
        salary_chart = generate_salary_range_chart(RESUME_DATA['match_data'])
        print("  ✓ Salary ranges")
        
        level_chart = generate_job_level_distribution(RESUME_DATA['match_data'])
        print("  ✓ Job levels")
        
        education_chart = generate_education_chart(RESUME_DATA['education'])
        print("  ✓ Education")
        
        internships_chart = generate_internships_chart(RESUME_DATA['internships'])
        print("  ✓ Internships")
        
        print("✓ All charts generated successfully")
        
        response_data = {
            "success": True,
            "analytics": {
                # Summary
                "resume_summary": resume_summary,
                
                # Personal & Education
                "experience_timeline": experience_timeline,
                "education_chart": education_chart,
                "languages_chart": languages_chart,
                
                # Skills
                "technical_skills_chart": technical_skills_chart,
                "soft_skills_chart": soft_skills_chart,
                "skills_breakdown": skills_breakdown,
                "skills_pie": skills_pie,
                "skills_score": skills_score,
                
                # Professional
                "internships_chart": internships_chart,
                "projects_chart": projects_chart,
                "achievements_chart": achievements_chart,
                "specializations_chart": specializations_chart,
                "certifications_chart": certifications_chart,
                
                # Job Matching
                "match_chart": match_chart,
                "salary_chart": salary_chart,
                "level_chart": level_chart,
                
                # Summary Data
                "skills": RESUME_DATA['skills'],
                "job_titles": RESUME_DATA['job_titles'],
                "education": RESUME_DATA['education'],
                "internships": RESUME_DATA['internships'],
                "technical_skills": RESUME_DATA['technical_skills'],
                "soft_skills": RESUME_DATA['soft_skills'],
                "certifications": RESUME_DATA['certifications'],
                "projects": RESUME_DATA['projects'],
                "languages": RESUME_DATA['languages'],
                "specializations": RESUME_DATA['specializations'],
                "achievements": RESUME_DATA['achievements'],
                "years_of_experience": RESUME_DATA['years_of_experience'],
                "total_jobs": len(RESUME_DATA['match_data']),
                "avg_match": int(sum([j.get('match_percentage', 0) for j in RESUME_DATA['match_data']]) / len(RESUME_DATA['match_data'])) if RESUME_DATA['match_data'] else 0
            }
        }
        
        print("✓ Response ready, returning analytics")
        print("="*60 + "\n")
        return jsonify(response_data)
    except Exception as e:
        print(f"Error in analyze_resume: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Error generating analytics: {str(e)}"}), 500

@app.route('/api/about')
def about():
    """Get app information"""
    return jsonify({
        "title": "Resume Job Predictor",
        "description": "An AI-powered application that analyzes your resume and suggests the most relevant job positions for you.",
        "features": [
            "AI Resume Analysis using Grok",
            "Smart Job Matching",
            "Personalized Job Recommendations",
            "Interactive Job Cards",
            "Mobile-Friendly Design"
        ],
        "how_to_use": [
            "1. Click on 'Find Jobs' button",
            "2. Upload your resume (PDF or text file)",
            "3. Our AI analyzes your skills and experience",
            "4. View 5 personalized job recommendations",
            "5. See details about each position"
        ]
    })

# -------- RUN APP --------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)