from datetime import datetime
from extensions import db

class CodingQuestion(db.Model):
    __tablename__ = 'coding_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), default='medium')  # easy, medium, hard
    question_type = db.Column(db.String(20), nullable=False)  # 'programming' or 'sql'
    test_cases = db.Column(db.JSON)  # List of test cases with input/output
    constraints = db.Column(db.Text)
    sample_input = db.Column(db.Text)
    sample_output = db.Column(db.Text)
    max_score = db.Column(db.Integer, default=25)
    time_limit = db.Column(db.Integer, default=2)  # seconds per test case
    memory_limit = db.Column(db.Integer, default=256)  # MB
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<CodingQuestion {self.id} - {self.title}>'


class CodingTest(db.Model):
    __tablename__ = 'coding_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    total_score = db.Column(db.Float, default=0)
    max_possible_score = db.Column(db.Integer, default=100)
    time_taken = db.Column(db.Integer)  # in seconds
    is_flagged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    submissions = db.relationship('CodingSubmission', backref='test', lazy='dynamic', cascade='all, delete-orphan')
    
    def calculate_total_score(self):
        """Calculate total score from all submissions"""
        total = 0
        for submission in self.submissions:
            if submission.score:
                total += submission.score
        self.total_score = total
        db.session.commit()
    
    def __repr__(self):
        return f'<CodingTest {self.id} - User {self.user_id}>'


class CodingSubmission(db.Model):
    __tablename__ = 'coding_submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('coding_tests.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('coding_questions.id'), nullable=False)
    code = db.Column(db.Text, nullable=False)
    language = db.Column(db.String(50), nullable=False)  # c, cpp, java, python2, python3, sql
    language_id = db.Column(db.Integer)  # Judge0 language ID
    status = db.Column(db.String(50))  # Accepted, Wrong Answer, Time Limit Exceeded, etc.
    score = db.Column(db.Float, default=0)
    test_cases_passed = db.Column(db.Integer, default=0)
    total_test_cases = db.Column(db.Integer, default=0)
    execution_time = db.Column(db.Float)  # in seconds
    memory_used = db.Column(db.Float)  # in MB
    output = db.Column(db.Text)
    error = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    question = db.relationship('CodingQuestion', backref='submissions')
    
    def __repr__(self):
        return f'<CodingSubmission {self.id} - Question {self.question_id}>'
