from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import AptitudeQuestion, AptitudeTest, AptitudeAnswer
from services import AIService
from datetime import datetime
from config import Config
import random

aptitude_bp = Blueprint('aptitude', __name__)

@aptitude_bp.route('/start')
@login_required
def start():
    """Start aptitude test"""
    # Check if questions exist for this department
    questions = AptitudeQuestion.query.filter_by(department=current_user.department).all()
    
    if len(questions) < 60:
        flash('Generating questions for your department. Please wait...', 'info')
        return redirect(url_for('aptitude.generate_questions'))
    
    # Create new test
    test = AptitudeTest(user_id=current_user.id, total_questions=60)
    db.session.add(test)
    db.session.commit()
    
    # Select 60 random questions
    selected_questions = random.sample(questions, min(60, len(questions)))
    
    # Create answer records
    for question in selected_questions:
        answer = AptitudeAnswer(test_id=test.id, question_id=question.id)
        db.session.add(answer)
    
    db.session.commit()
    
    return redirect(url_for('aptitude.test', test_id=test.id))

@aptitude_bp.route('/generate-questions')
@login_required
def generate_questions():
    """Generate questions using AI"""
    ai_service = AIService()
    
    # Check if already generated
    existing = AptitudeQuestion.query.filter_by(department=current_user.department).count()
    if existing >= 60:
        flash('Questions already exist for your department.', 'info')
        return redirect(url_for('aptitude.start'))
    
    # Generate questions
    questions_data = ai_service.generate_aptitude_questions(current_user.department, 60)
    
    if not questions_data:
        flash('Failed to generate questions. Please try again.', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Save to database
    for q_data in questions_data:
        question = AptitudeQuestion(
            department=current_user.department,
            question_text=q_data.get('question', ''),
            option_a=q_data.get('option_a', ''),
            option_b=q_data.get('option_b', ''),
            option_c=q_data.get('option_c', ''),
            option_d=q_data.get('option_d', ''),
            correct_answer=q_data.get('correct_answer', 'A'),
            explanation=q_data.get('explanation', ''),
            difficulty=q_data.get('difficulty', 'medium'),
            topic=q_data.get('topic', ''),
            created_by_ai=True
        )
        db.session.add(question)
    
    db.session.commit()
    flash('Questions generated successfully!', 'success')
    return redirect(url_for('aptitude.start'))

@aptitude_bp.route('/test/<int:test_id>')
@login_required
def test(test_id):
    """Take aptitude test"""
    test = AptitudeTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Check if already completed
    if test.completed_at:
        flash('Test already completed', 'info')
        return redirect(url_for('aptitude.result', test_id=test_id))
    
    # Get all questions for this test
    answers = test.answers.all()
    questions_data = []
    
    for i, answer in enumerate(answers):
        question = answer.question
        questions_data.append({
            'id': answer.id,
            'number': i + 1,
            'question': question.question_text,
            'option_a': question.option_a,
            'option_b': question.option_b,
            'option_c': question.option_c,
            'option_d': question.option_d,
            'selected': answer.selected_answer
        })
    
    return render_template('aptitude/test.html',
                         test=test,
                         questions=questions_data,
                         time_limit=Config.APTITUDE_TIME_LIMIT)

@aptitude_bp.route('/submit/<int:test_id>', methods=['POST'])
@login_required
def submit(test_id):
    """Submit aptitude test"""
    test = AptitudeTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get submitted answers
    data = request.get_json()
    answers_data = data.get('answers', {})
    time_taken = data.get('time_taken', 0)
    
    # Update answers
    for answer in test.answers:
        answer_id = str(answer.id)
        if answer_id in answers_data:
            selected = answers_data[answer_id]
            answer.selected_answer = selected
            answer.is_correct = (selected == answer.question.correct_answer)
    
    # Mark test as completed
    test.completed_at = datetime.utcnow()
    test.time_taken = time_taken
    test.calculate_score()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'redirect': url_for('aptitude.result', test_id=test_id)
    })

@aptitude_bp.route('/result/<int:test_id>')
@login_required
def result(test_id):
    """View test results"""
    test = AptitudeTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Get detailed results
    answers = test.answers.all()
    results_data = []
    
    for i, answer in enumerate(answers):
        question = answer.question
        results_data.append({
            'number': i + 1,
            'question': question.question_text,
            'selected': answer.selected_answer,
            'correct': question.correct_answer,
            'is_correct': answer.is_correct,
            'explanation': question.explanation,
            'topic': question.topic
        })
    
    # Topic-wise analysis
    topic_stats = {}
    for answer in answers:
        topic = answer.question.topic or 'General'
        if topic not in topic_stats:
            topic_stats[topic] = {'correct': 0, 'total': 0}
        topic_stats[topic]['total'] += 1
        if answer.is_correct:
            topic_stats[topic]['correct'] += 1
    
    return render_template('aptitude/result.html',
                         test=test,
                         results=results_data,
                         topic_stats=topic_stats)
