from datetime import datetime
from extensions import db

class MockInterview(db.Model):
    __tablename__ = 'mock_interviews'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    overall_score = db.Column(db.Float)
    communication_score = db.Column(db.Float)
    confidence_score = db.Column(db.Float)
    clarity_score = db.Column(db.Float)
    relevance_score = db.Column(db.Float)
    feedback = db.Column(db.Text)
    time_taken = db.Column(db.Integer)  # in seconds
    is_flagged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    questions = db.relationship('InterviewQuestion', backref='interview', lazy='dynamic', cascade='all, delete-orphan')
    answers = db.relationship('InterviewAnswer', backref='interview', lazy='dynamic', cascade='all, delete-orphan')
    
    def calculate_overall_score(self):
        """Calculate overall interview score"""
        scores = []
        if self.communication_score:
            scores.append(self.communication_score)
        if self.confidence_score:
            scores.append(self.confidence_score)
        if self.clarity_score:
            scores.append(self.clarity_score)
        if self.relevance_score:
            scores.append(self.relevance_score)
        
        self.overall_score = sum(scores) / len(scores) if scores else 0
        db.session.commit()
    
    def __repr__(self):
        return f'<MockInterview {self.id} - User {self.user_id}>'


class InterviewQuestion(db.Model):
    __tablename__ = 'interview_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('mock_interviews.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_number = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(100))  # behavioral, situational, general, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<InterviewQuestion {self.id} - Interview {self.interview_id}>'


class InterviewAnswer(db.Model):
    __tablename__ = 'interview_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('mock_interviews.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('interview_questions.id'), nullable=False)
    answer_text = db.Column(db.Text, nullable=False)  # Transcribed speech
    audio_duration = db.Column(db.Float)  # in seconds
    score = db.Column(db.Float)
    feedback = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    question = db.relationship('InterviewQuestion', backref='answers')
    
    def __repr__(self):
        return f'<InterviewAnswer {self.id} - Question {self.question_id}>'
