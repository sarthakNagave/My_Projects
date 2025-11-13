from datetime import datetime
from extensions import db

class AptitudeQuestion(db.Model):
    __tablename__ = 'aptitude_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)  # A, B, C, or D
    explanation = db.Column(db.Text)
    difficulty = db.Column(db.String(20), default='medium')  # easy, medium, hard
    topic = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_ai = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<AptitudeQuestion {self.id} - {self.department}>'


class AptitudeTest(db.Model):
    __tablename__ = 'aptitude_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    score = db.Column(db.Float)
    total_questions = db.Column(db.Integer, default=60)
    correct_answers = db.Column(db.Integer, default=0)
    wrong_answers = db.Column(db.Integer, default=0)
    unanswered = db.Column(db.Integer, default=0)
    time_taken = db.Column(db.Integer)  # in seconds
    is_flagged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    answers = db.relationship('AptitudeAnswer', backref='test', lazy='dynamic', cascade='all, delete-orphan')
    
    def calculate_score(self):
        """Calculate the test score"""
        self.correct_answers = self.answers.filter_by(is_correct=True).count()
        self.wrong_answers = self.answers.filter_by(is_correct=False).filter(AptitudeAnswer.selected_answer.isnot(None)).count()
        self.unanswered = self.total_questions - (self.correct_answers + self.wrong_answers)
        self.score = (self.correct_answers / self.total_questions) * 100 if self.total_questions > 0 else 0
        db.session.commit()
    
    def __repr__(self):
        return f'<AptitudeTest {self.id} - User {self.user_id}>'


class AptitudeAnswer(db.Model):
    __tablename__ = 'aptitude_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('aptitude_tests.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('aptitude_questions.id'), nullable=False)
    selected_answer = db.Column(db.String(1))  # A, B, C, or D
    is_correct = db.Column(db.Boolean)
    time_spent = db.Column(db.Integer)  # in seconds
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    question = db.relationship('AptitudeQuestion', backref='answers')
    
    def __repr__(self):
        return f'<AptitudeAnswer {self.id} - Test {self.test_id}>'
