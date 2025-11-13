from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import login_required, current_user
from extensions import db
from models import User, Admin, AptitudeTest, CodingTest, NonTechnicalTest, MockInterview, ProctoringLog
from models import AptitudeQuestion, CodingQuestion, NonTechnicalQuestion
from services import PDFService
from config import Config
from sqlalchemy import func
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.before_request
@login_required
def before_request():
    """Ensure only admins can access these routes"""
    if not isinstance(current_user, Admin):
        flash('Access denied. Only admins can access this area.', 'error')
        return redirect(url_for('student.dashboard'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard based on role"""
    role = current_user.role
    
    # Get statistics
    total_students = User.query.count()
    total_tests_taken = AptitudeTest.query.filter(AptitudeTest.completed_at.isnot(None)).count()
    
    # Get department-wise stats
    dept_stats = db.session.query(
        User.department,
        func.count(User.id).label('student_count'),
        func.avg(AptitudeTest.score).label('avg_aptitude')
    ).outerjoin(AptitudeTest).group_by(User.department).all()
    
    # Get recent activities
    recent_tests = AptitudeTest.query.filter(
        AptitudeTest.completed_at.isnot(None)
    ).order_by(AptitudeTest.completed_at.desc()).limit(10).all()
    
    # Placement ready students
    all_students = User.query.all()
    placement_ready = [s for s in all_students if s.is_placement_ready()]
    
    return render_template('admin/dashboard.html',
                         role=role,
                         total_students=total_students,
                         total_tests_taken=total_tests_taken,
                         dept_stats=dept_stats,
                         recent_tests=recent_tests,
                         placement_ready=placement_ready)

@admin_bp.route('/students')
@login_required
def students():
    """View all students"""
    department = request.args.get('department')
    college = request.args.get('college')
    batch = request.args.get('batch')
    
    query = User.query
    
    if department:
        query = query.filter_by(department=department)
    if college:
        query = query.filter_by(college=college)
    if batch:
        query = query.filter_by(batch=batch)
    
    students = query.all()
    
    # Calculate scores for each student
    students_data = []
    for student in students:
        students_data.append({
            'student': student,
            'overall_score': student.get_overall_score(),
            'placement_ready': student.is_placement_ready()
        })
    
    return render_template('admin/students.html',
                         students=students_data,
                         colleges=Config.COLLEGES,
                         departments=Config.DEPARTMENTS)

@admin_bp.route('/student/<int:student_id>')
@login_required
def student_detail(student_id):
    """View detailed student performance"""
    student = User.query.get_or_404(student_id)
    
    # Get all test attempts
    aptitude_tests = student.aptitude_tests.order_by(AptitudeTest.created_at.desc()).all()
    coding_tests = student.coding_tests.order_by(CodingTest.created_at.desc()).all()
    non_technical_tests = student.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).all()
    mock_interviews = student.mock_interviews.order_by(MockInterview.created_at.desc()).all()
    
    # Get proctoring violations
    violations = student.proctoring_logs.all()
    
    return render_template('admin/student_detail.html',
                         student=student,
                         aptitude_tests=aptitude_tests,
                         coding_tests=coding_tests,
                         non_technical_tests=non_technical_tests,
                         mock_interviews=mock_interviews,
                         violations=violations)

@admin_bp.route('/analytics')
@login_required
def analytics():
    """View detailed analytics"""
    # Department-wise performance
    dept_performance = db.session.query(
        User.department,
        func.count(User.id).label('total_students'),
        func.avg(AptitudeTest.score).label('avg_aptitude'),
        func.avg(CodingTest.total_score).label('avg_coding'),
        func.avg(MockInterview.overall_score).label('avg_interview')
    ).outerjoin(AptitudeTest).outerjoin(CodingTest).outerjoin(MockInterview).group_by(User.department).all()
    
    # College-wise performance
    college_performance = db.session.query(
        User.college,
        func.count(User.id).label('total_students')
    ).group_by(User.college).all()
    
    # Batch-wise performance
    batch_performance = db.session.query(
        User.batch,
        func.count(User.id).label('total_students')
    ).group_by(User.batch).all()
    
    return render_template('admin/analytics.html',
                         dept_performance=dept_performance,
                         college_performance=college_performance,
                         batch_performance=batch_performance)

@admin_bp.route('/questions')
@login_required
def questions():
    """Manage questions"""
    question_type = request.args.get('type', 'aptitude')
    
    if question_type == 'aptitude':
        questions = AptitudeQuestion.query.all()
    elif question_type == 'coding':
        questions = CodingQuestion.query.all()
    elif question_type == 'non_technical':
        questions = NonTechnicalQuestion.query.all()
    else:
        questions = []
    
    return render_template('admin/questions.html',
                         questions=questions,
                         question_type=question_type,
                         departments=Config.DEPARTMENTS)

@admin_bp.route('/add-question', methods=['POST'])
@login_required
def add_question():
    """Add new question"""
    question_type = request.form.get('question_type')
    
    if question_type == 'aptitude':
        question = AptitudeQuestion(
            department=request.form.get('department'),
            question_text=request.form.get('question_text'),
            option_a=request.form.get('option_a'),
            option_b=request.form.get('option_b'),
            option_c=request.form.get('option_c'),
            option_d=request.form.get('option_d'),
            correct_answer=request.form.get('correct_answer'),
            explanation=request.form.get('explanation'),
            difficulty=request.form.get('difficulty', 'medium'),
            topic=request.form.get('topic'),
            created_by_ai=False
        )
        db.session.add(question)
    
    elif question_type == 'coding':
        import json
        test_cases_str = request.form.get('test_cases', '[]')
        try:
            test_cases = json.loads(test_cases_str)
        except:
            test_cases = []
        
        question = CodingQuestion(
            title=request.form.get('title'),
            description=request.form.get('description'),
            difficulty=request.form.get('difficulty', 'medium'),
            question_type=request.form.get('coding_type', 'programming'),
            test_cases=test_cases,
            constraints=request.form.get('constraints'),
            sample_input=request.form.get('sample_input'),
            sample_output=request.form.get('sample_output'),
            max_score=int(request.form.get('max_score', 25))
        )
        db.session.add(question)
    
    elif question_type == 'non_technical':
        question = NonTechnicalQuestion(
            department=request.form.get('department'),
            question_text=request.form.get('question_text'),
            max_score=int(request.form.get('max_score', 25))
        )
        db.session.add(question)
    
    db.session.commit()
    flash('Question added successfully!', 'success')
    return redirect(url_for('admin.questions', type=question_type))

@admin_bp.route('/export-report')
@login_required
def export_report():
    """Export batch report"""
    department = request.args.get('department')
    batch = request.args.get('batch')
    
    # Get students
    query = User.query
    if department:
        query = query.filter_by(department=department)
    if batch:
        query = query.filter_by(batch=batch)
    
    students = query.all()
    
    # Prepare data
    students_data = []
    for student in students:
        apt_test = student.aptitude_tests.order_by(AptitudeTest.created_at.desc()).first()
        coding_test = student.coding_tests.order_by(CodingTest.created_at.desc()).first()
        nt_test = student.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).first()
        interview = student.mock_interviews.order_by(MockInterview.created_at.desc()).first()
        
        students_data.append({
            'prn': student.prn,
            'name': student.name,
            'aptitude_score': apt_test.score if apt_test else 0,
            'technical_score': coding_test.total_score if coding_test else (nt_test.total_score if nt_test else 0),
            'interview_score': interview.overall_score if interview else 0,
            'overall_score': student.get_overall_score()
        })
    
    # Generate PDF
    pdf_buffer = PDFService.generate_batch_report(students_data, department or 'All', batch or 'All')
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'batch_report_{datetime.now().strftime("%Y%m%d")}.pdf',
        mimetype='application/pdf'
    )

@admin_bp.route('/proctoring-logs')
@login_required
def proctoring_logs():
    """View proctoring violations"""
    logs = ProctoringLog.query.order_by(ProctoringLog.timestamp.desc()).limit(100).all()
    
    return render_template('admin/proctoring_logs.html', logs=logs)
