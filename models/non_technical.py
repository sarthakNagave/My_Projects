from datetime import datetime
from extensions import db

class NonTechnicalQuestion(db.Model):
    __tablename__ = 'non_technical_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    question_text = db.Column(db.Text, nullable=False)
    max_score = db.Column(db.Integer, default=25)
    rubric = db.Column(db.JSON)  # Scoring rubric for AI evaluation
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<NonTechnicalQuestion {self.id} - {self.department}>'


class NonTechnicalTest(db.Model):
    __tablename__ = 'non_technical_tests'
    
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
    answers = db.relationship('NonTechnicalAnswer', backref='test', lazy='dynamic', cascade='all, delete-orphan')
    
    def calculate_total_score(self):
        """Calculate total score from all answers"""
        total = 0
        for answer in self.answers:
            if answer.score:
                total += answer.score
        self.total_score = total
        db.session.commit()
    
    def __repr__(self):
        return f'<NonTechnicalTest {self.id} - User {self.user_id}>'


class NonTechnicalAnswer(db.Model):
    __tablename__ = 'non_technical_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('non_technical_tests.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('non_technical_questions.id'), nullable=False)
    answer_text = db.Column(db.Text, nullable=False)
    score = db.Column(db.Float)
    clarity_score = db.Column(db.Float)
    accuracy_score = db.Column(db.Float)
    relevance_score = db.Column(db.Float)
    feedback = db.Column(db.Text)
    evaluated_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    question = db.relationship('NonTechnicalQuestion', backref='answers')
    
    def __repr__(self):
        return f'<NonTechnicalAnswer {self.id} - Question {self.question_id}>'
