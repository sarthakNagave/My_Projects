from datetime import datetime
from extensions import db

class ProctoringLog(db.Model):
    __tablename__ = 'proctoring_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    test_type = db.Column(db.String(50), nullable=False)  # aptitude, coding, non_technical, interview
    test_id = db.Column(db.Integer, nullable=False)
    violation_type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    image_data = db.Column(db.Text)  # Base64 encoded image
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high
    
    def __repr__(self):
        return f'<ProctoringLog {self.id} - User {self.user_id} - {self.violation_type}>'
