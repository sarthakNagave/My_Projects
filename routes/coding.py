from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import CodingQuestion, CodingTest, CodingSubmission
from services import Judge0Service
from datetime import datetime
from config import Config

coding_bp = Blueprint('coding', __name__)

@coding_bp.before_request
@login_required
def before_request():
    """Ensure only technical department students can access"""
    if current_user.department not in Config.TECHNICAL_DEPARTMENTS:
        flash('Coding test is only for technical departments', 'error')
        return redirect(url_for('student.dashboard'))

@coding_bp.route('/start')
@login_required
def start():
    """Start coding test"""
    # Check if questions exist
    questions = CodingQuestion.query.all()
    
    if len(questions) < 4:
        flash('Coding questions not available. Please contact admin.', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Create new test
    test = CodingTest(user_id=current_user.id)
    db.session.add(test)
    db.session.commit()
    
    return redirect(url_for('coding.test', test_id=test.id))

@coding_bp.route('/test/<int:test_id>')
@login_required
def test(test_id):
    """Take coding test"""
    test = CodingTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Check if already completed
    if test.completed_at:
        flash('Test already completed', 'info')
        return redirect(url_for('coding.result', test_id=test_id))
    
    # Get questions (3 programming + 1 SQL)
    programming_questions = CodingQuestion.query.filter_by(question_type='programming').limit(3).all()
    sql_questions = CodingQuestion.query.filter_by(question_type='sql').limit(1).all()
    
    questions = programming_questions + sql_questions
    
    return render_template('coding/test.html',
                         test=test,
                         questions=questions,
                         time_limit=Config.CODING_TIME_LIMIT)

@coding_bp.route('/submit-code/<int:test_id>', methods=['POST'])
@login_required
def submit_code(test_id):
    """Submit code for a question"""
    test = CodingTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    question_id = data.get('question_id')
    code = data.get('code')
    language = data.get('language')
    
    question = CodingQuestion.query.get_or_404(question_id)
    
    # Execute code using Judge0
    judge0 = Judge0Service()
    test_cases = question.test_cases or []
    
    if test_cases:
        result = judge0.run_test_cases(code, language, test_cases)
    else:
        result = judge0.execute_code(code, language)
    
    # Calculate score
    if 'error' in result:
        score = 0
        status = 'Error'
        test_cases_passed = 0
        total_test_cases = len(test_cases)
    else:
        test_cases_passed = result.get('passed', 0)
        total_test_cases = result.get('total', 0)
        score = (test_cases_passed / total_test_cases * question.max_score) if total_test_cases > 0 else 0
        status = 'Accepted' if test_cases_passed == total_test_cases else 'Partial'
    
    # Save submission
    submission = CodingSubmission(
        test_id=test.id,
        question_id=question.id,
        code=code,
        language=language,
        language_id=judge0.get_language_id(language),
        status=status,
        score=score,
        test_cases_passed=test_cases_passed,
        total_test_cases=total_test_cases,
        output=str(result.get('results', [])) if 'results' in result else result.get('stdout', ''),
        error=result.get('error', '')
    )
    
    db.session.add(submission)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'score': score,
        'status': status,
        'test_cases_passed': test_cases_passed,
        'total_test_cases': total_test_cases,
        'results': result.get('results', [])
    })

@coding_bp.route('/complete/<int:test_id>', methods=['POST'])
@login_required
def complete(test_id):
    """Complete coding test"""
    test = CodingTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    time_taken = data.get('time_taken', 0)
    
    # Mark as completed
    test.completed_at = datetime.utcnow()
    test.time_taken = time_taken
    test.calculate_total_score()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'redirect': url_for('coding.result', test_id=test_id)
    })

@coding_bp.route('/result/<int:test_id>')
@login_required
def result(test_id):
    """View coding test results"""
    test = CodingTest.query.get_or_404(test_id)
    
    # Verify ownership
    if test.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('student.dashboard'))
    
    # Get all submissions
    submissions = test.submissions.all()
    
    return render_template('coding/result.html',
                         test=test,
                         submissions=submissions)
