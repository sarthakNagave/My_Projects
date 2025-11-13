from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import NonTechnicalQuestion, NonTechnicalTest, NonTechnicalAnswer
from services import AIService
from datetime import datetime
from config import Config

non_technical_bp = Blueprint('non_technical', __name__)

@non_technical_bp.before_request
@login_required
def before_request():
    """Ensure only non-technical department students can access"""
    if current_user.department in Config.TECHNICAL_DEPARTMENTS:
        flash('Non-technical test is only for non-technical departments', 'error')
        return redirect(url_for('student.dashboard'))

@non_technical_bp.route('/start')
@login_required
def start():
    """Start non-technical test"""
    # Check if questions exist for this department
    questions = NonTechnicalQuestion.query.filter_by(department=current_user.department).limit(4).all()
    
    if len(questions) < 4:
        flash('Questions not available for your department. Please contact admin.', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Create new test
    test = NonTechnicalTest(user_id=current_user.id)
    db.session.add(test)
    db.session.commit()
    
    return redirect(url_for('non_technical.test', test_id=test.id))

@non_technical_bp.route('/test/<int:test_id>')
@login_required
def test(test_id):
    """Take non-technical test"""
    test = NonTechnicalTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Check if already completed
    if test.completed_at:
        flash('Test already completed', 'info')
        return redirect(url_for('non_technical.result', test_id=test_id))
    
    # Get questions
    questions = NonTechnicalQuestion.query.filter_by(department=current_user.department).limit(4).all()
    
    return render_template('non_technical/test.html',
                         test=test,
                         questions=questions,
                         time_limit=Config.NON_TECHNICAL_TIME_LIMIT)

@non_technical_bp.route('/submit/<int:test_id>', methods=['POST'])
@login_required
def submit(test_id):
    """Submit non-technical test"""
    test = NonTechnicalTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    answers_data = data.get('answers', {})
    time_taken = data.get('time_taken', 0)
    
    ai_service = AIService()
    
    # Process each answer
    for question_id, answer_text in answers_data.items():
        question = NonTechnicalQuestion.query.get(int(question_id))
        if not question:
            continue
        
        # Evaluate using AI
        evaluation = ai_service.evaluate_non_technical_answer(
            question.question_text,
            answer_text,
            question.max_score
        )
        
        # Save answer
        answer = NonTechnicalAnswer(
            test_id=test.id,
            question_id=question.id,
            answer_text=answer_text,
            score=evaluation.get('total_score', 0),
            clarity_score=evaluation.get('clarity_score', 0),
            accuracy_score=evaluation.get('accuracy_score', 0),
            relevance_score=evaluation.get('engineering_score', 0),
            feedback=evaluation.get('feedback', ''),
            evaluated_at=datetime.utcnow()
        )
        db.session.add(answer)
    
    # Mark test as completed
    test.completed_at = datetime.utcnow()
    test.time_taken = time_taken
    test.calculate_total_score()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'redirect': url_for('non_technical.result', test_id=test_id)
    })

@non_technical_bp.route('/result/<int:test_id>')
@login_required
def result(test_id):
    """View non-technical test results"""
    test = NonTechnicalTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Get all answers with feedback
    answers = test.answers.all()
    
    return render_template('non_technical/result.html',
                         test=test,
                         answers=answers)
