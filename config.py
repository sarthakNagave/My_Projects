import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///interview_system.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    
    # Judge0 Configuration
    JUDGE0_API_URL = os.environ.get('JUDGE0_API_URL') or 'https://judge0-ce.p.rapidapi.com'
    JUDGE0_API_KEY = os.environ.get('JUDGE0_API_KEY')
    JUDGE0_API_HOST = os.environ.get('JUDGE0_API_HOST') or 'judge0-ce.p.rapidapi.com'
    
    # Email Configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'smtp.gmail.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # Admin Configuration
    ADMIN_EMAILS = [
        'dattatraykarande07@gmail.com',
        'virajbhambhure@gmail.com',
        'omkar01@gmail.com',
        'pranavkale@gmail.com'
    ]
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD') or 'Nmit@ncer'
    
    # Proctoring Configuration
    PROCTORING_ENABLED = os.environ.get('PROCTORING_ENABLED', 'True').lower() == 'true'
    MAX_VIOLATIONS = int(os.environ.get('MAX_VIOLATIONS') or 5)
    CAPTURE_INTERVAL = int(os.environ.get('CAPTURE_INTERVAL') or 10)
    
    # Test Time Limits (in minutes)
    APTITUDE_TIME_LIMIT = int(os.environ.get('APTITUDE_TIME_LIMIT') or 60)
    CODING_TIME_LIMIT = int(os.environ.get('CODING_TIME_LIMIT') or 90)
    NON_TECHNICAL_TIME_LIMIT = int(os.environ.get('NON_TECHNICAL_TIME_LIMIT') or 60)
    HR_INTERVIEW_TIME_LIMIT = int(os.environ.get('HR_INTERVIEW_TIME_LIMIT') or 30)
    
    # Colleges
    COLLEGES = [
        'Nutan College of Engineering & Research (NCER)',
        'Nutan Maharashtra Institute of Technology (NMIT)'
    ]
    
    # Departments
    DEPARTMENTS = [
        'Computer Engineering (CS)',
        'Artificial Intelligence & Data Science (AI)',
        'Information Technology (IT)',
        'ENTC',
        'ENC',
        'Mechanical'
    ]
    
    # Technical Departments (for coding test)
    TECHNICAL_DEPARTMENTS = [
        'Computer Engineering (CS)',
        'Artificial Intelligence & Data Science (AI)',
        'Information Technology (IT)'
    ]
    
    # Admin Roles
    ADMIN_ROLES = ['SUPER ADMIN', 'HOD', 'PRINCIPAL', 'TPO']
