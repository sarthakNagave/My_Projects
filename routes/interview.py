from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import MockInterview, InterviewQuestion, InterviewAnswer
from services import AIService
from datetime import datetime
from config import Config

interview_bp = Blueprint('interview', __name__)

@interview_bp.route('/start')
@login_required
def start():
    """Start mock HR interview"""
    # Create new interview
    interview = MockInterview(user_id=current_user.id)
    db.session.add(interview)
    db.session.commit()
    
    # Generate first question
    ai_service = AIService()
    questions_data = ai_service.generate_hr_questions(10)
    
    if not questions_data:
        flash('Failed to generate interview questions. Please try again.', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Save questions
    for i, q_data in enumerate(questions_data):
        question = InterviewQuestion(
            interview_id=interview.id,
            question_text=q_data.get('question', ''),
            question_number=i + 1,
            category=q_data.get('category', 'general')
        )
        db.session.add(question)
    
    db.session.commit()
    
    return redirect(url_for('interview.conduct', interview_id=interview.id))

@interview_bp.route('/conduct/<int:interview_id>')
@login_required
def conduct(interview_id):
    """Conduct interview"""
    interview = MockInterview.query.get_or_404(interview_id)
    
    # Verify ownership
    if interview.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Check if already completed
    if interview.completed_at:
        flash('Interview already completed', 'info')
        return redirect(url_for('interview.result', interview_id=interview_id))
    
    # Get questions
    questions = interview.questions.order_by(InterviewQuestion.question_number).all()
    
    return render_template('interview/conduct.html',
                         interview=interview,
                         questions=questions,
                         time_limit=Config.HR_INTERVIEW_TIME_LIMIT)

@interview_bp.route('/submit-answer/<int:interview_id>', methods=['POST'])
@login_required
def submit_answer(interview_id):
    """Submit answer for a question"""
    interview = MockInterview.query.get_or_404(interview_id)
    
    # Verify ownership
    if interview.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    question_id = data.get('question_id')
    answer_text = data.get('answer_text')
    audio_duration = data.get('audio_duration', 0)
    
    question = InterviewQuestion.query.get_or_404(question_id)
    
    # Evaluate answer using AI
    ai_service = AIService()
    evaluation = ai_service.evaluate_hr_answer(question.question_text, answer_text)
    
    # Save answer
    answer = InterviewAnswer(
        interview_id=interview.id,
        question_id=question.id,
        answer_text=answer_text,
        audio_duration=audio_duration,
        score=evaluation.get('total_score', 0),
        feedback=evaluation.get('feedback', '')
    )
    
    db.session.add(answer)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'score': evaluation.get('total_score', 0),
        'feedback': evaluation.get('feedback', '')
    })

@interview_bp.route('/complete/<int:interview_id>', methods=['POST'])
@login_required
def complete(interview_id):
    """Complete interview"""
    interview = MockInterview.query.get_or_404(interview_id)
    
    # Verify ownership
    if interview.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    time_taken = data.get('time_taken', 0)
    
    # Calculate scores
    answers = interview.answers.all()
    
    if answers:
        # Use AI to evaluate overall performance
        ai_service = AIService()
        
        # Aggregate all answers for overall evaluation
        all_qa = []
        for answer in answers:
            all_qa.append({
                'question': answer.question.question_text,
                'answer': answer.answer_text,
                'score': answer.score
            })
        
        # Calculate average scores
        total_score = sum(a.score for a in answers)
        avg_score = total_score / len(answers)
        
        interview.overall_score = avg_score
        interview.communication_score = avg_score  # Simplified
        interview.confidence_score = avg_score
        interview.clarity_score = avg_score
        interview.relevance_score = avg_score
    
    # Mark as completed
    interview.completed_at = datetime.utcnow()
    interview.time_taken = time_taken
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'redirect': url_for('interview.result', interview_id=interview_id)
    })

@interview_bp.route('/result/<int:interview_id>')
@login_required
def result(interview_id):
    """View interview results"""
    interview = MockInterview.query.get_or_404(interview_id)
    
    # Verify ownership
    if interview.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Get all answers
    answers = interview.answers.all()
    
    return render_template('interview/result.html',
                         interview=interview,
                         answers=answers)
