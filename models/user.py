from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    mobile = db.Column(db.String(15), nullable=False)
    prn = db.Column(db.String(50), unique=True, nullable=False, index=True)
    division = db.Column(db.String(10), nullable=False)
    batch = db.Column(db.String(20), nullable=False)
    college = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    aptitude_tests = db.relationship('AptitudeTest', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    coding_tests = db.relationship('CodingTest', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    non_technical_tests = db.relationship('NonTechnicalTest', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    mock_interviews = db.relationship('MockInterview', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    proctoring_logs = db.relationship('ProctoringLog', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_overall_score(self):
        """Calculate overall performance score"""
        scores = []
        
        # Aptitude score
        apt_test = self.aptitude_tests.order_by(AptitudeTest.created_at.desc()).first()
        if apt_test and apt_test.score is not None:
            scores.append(apt_test.score)
        
        # Coding score
        coding_test = self.coding_tests.order_by(CodingTest.created_at.desc()).first()
        if coding_test and coding_test.total_score is not None:
            scores.append(coding_test.total_score)
        
        # Non-technical score
        nt_test = self.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).first()
        if nt_test and nt_test.total_score is not None:
            scores.append(nt_test.total_score)
        
        # Interview score
        interview = self.mock_interviews.order_by(MockInterview.created_at.desc()).first()
        if interview and interview.overall_score is not None:
            scores.append(interview.overall_score)
        
        return sum(scores) / len(scores) if scores else 0
    
    def is_placement_ready(self):
        """Check if student is ready for placement"""
        return self.get_overall_score() >= 60
    
    def __repr__(self):
        return f'<User {self.email}>'


class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # SUPER ADMIN, HOD, PRINCIPAL, TPO
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Admin {self.email} - {self.role}>'
