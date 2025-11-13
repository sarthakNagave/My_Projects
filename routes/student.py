from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from extensions import db
from models import User, AptitudeTest, CodingTest, NonTechnicalTest, MockInterview, ProctoringLog
from services import PDFService, EmailService
from datetime import datetime

student_bp = Blueprint('student', __name__)

@student_bp.before_request
@login_required
def before_request():
    """Ensure only students can access these routes"""
    if isinstance(current_user, type(current_user)) and hasattr(current_user, 'role'):
        flash('Access denied. Admin cannot access student routes.', 'error')
        return redirect(url_for('admin.dashboard'))

@student_bp.route('/dashboard')
@login_required
def dashboard():
    """Student dashboard showing all test statuses"""
    # Get latest test attempts
    aptitude_test = current_user.aptitude_tests.order_by(AptitudeTest.created_at.desc()).first()
    coding_test = current_user.coding_tests.order_by(CodingTest.created_at.desc()).first()
    non_technical_test = current_user.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).first()
    mock_interview = current_user.mock_interviews.order_by(MockInterview.created_at.desc()).first()
    
    # Calculate overall score
    overall_score = current_user.get_overall_score()
    placement_ready = current_user.is_placement_ready()
    
    # Get proctoring violations
    violations_count = current_user.proctoring_logs.count()
    
    return render_template('student/dashboard.html',
                         aptitude_test=aptitude_test,
                         coding_test=coding_test,
                         non_technical_test=non_technical_test,
                         mock_interview=mock_interview,
                         overall_score=overall_score,
                         placement_ready=placement_ready,
                         violations_count=violations_count)

@student_bp.route('/profile')
@login_required
def profile():
    """View student profile"""
    return render_template('student/profile.html', user=current_user)

@student_bp.route('/results')
@login_required
def results():
    """View all test results"""
    aptitude_tests = current_user.aptitude_tests.order_by(AptitudeTest.created_at.desc()).all()
    coding_tests = current_user.coding_tests.order_by(CodingTest.created_at.desc()).all()
    non_technical_tests = current_user.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).all()
    mock_interviews = current_user.mock_interviews.order_by(MockInterview.created_at.desc()).all()
    
    return render_template('student/results.html',
                         aptitude_tests=aptitude_tests,
                         coding_tests=coding_tests,
                         non_technical_tests=non_technical_tests,
                         mock_interviews=mock_interviews)

@student_bp.route('/download-report')
@login_required
def download_report():
    """Download PDF report"""
    # Gather test data
    aptitude_test = current_user.aptitude_tests.order_by(AptitudeTest.created_at.desc()).first()
    coding_test = current_user.coding_tests.order_by(CodingTest.created_at.desc()).first()
    non_technical_test = current_user.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).first()
    mock_interview = current_user.mock_interviews.order_by(MockInterview.created_at.desc()).first()
    
    test_data = {
        'overall_score': current_user.get_overall_score(),
        'aptitude_score': aptitude_test.score if aptitude_test else None,
        'technical_score': coding_test.total_score if coding_test else (non_technical_test.total_score if non_technical_test else None),
        'interview_score': mock_interview.overall_score if mock_interview else None,
        'recommendations': 'Continue practicing and improving your skills in weak areas.'
    }
    
    # Generate PDF
    pdf_buffer = PDFService.generate_student_report(current_user, test_data)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'report_{current_user.prn}_{datetime.now().strftime("%Y%m%d")}.pdf',
        mimetype='application/pdf'
    )

@student_bp.route('/email-report')
@login_required
def email_report():
    """Email report to student"""
    aptitude_test = current_user.aptitude_tests.order_by(AptitudeTest.created_at.desc()).first()
    coding_test = current_user.coding_tests.order_by(CodingTest.created_at.desc()).first()
    non_technical_test = current_user.non_technical_tests.order_by(NonTechnicalTest.created_at.desc()).first()
    mock_interview = current_user.mock_interviews.order_by(MockInterview.created_at.desc()).first()
    
    report_data = {
        'overall_score': current_user.get_overall_score(),
        'aptitude_score': f"{aptitude_test.score:.2f}%" if aptitude_test else 'Not Attempted',
        'technical_score': f"{coding_test.total_score:.2f}%" if coding_test else (f"{non_technical_test.total_score:.2f}%" if non_technical_test else 'Not Attempted'),
        'interview_score': f"{mock_interview.overall_score:.2f}%" if mock_interview else 'Not Attempted',
        'placement_status': 'Ready for Placement' if current_user.is_placement_ready() else 'Needs Improvement'
    }
    
    if EmailService.send_test_report(current_user.email, current_user.name, report_data):
        flash('Report sent to your email successfully!', 'success')
    else:
        flash('Failed to send email. Please try again later.', 'error')
    
    return redirect(url_for('student.dashboard'))

@student_bp.route('/leaderboard')
@login_required
def leaderboard():
    """View department leaderboard"""
    # Get all students from same department
    students = User.query.filter_by(department=current_user.department).all()
    
    # Calculate scores and sort
    leaderboard_data = []
    for student in students:
        score = student.get_overall_score()
        if score > 0:  # Only include students who have attempted tests
            leaderboard_data.append({
                'name': student.name,
                'prn': student.prn,
                'score': score,
                'is_current_user': student.id == current_user.id
            })
    
    leaderboard_data.sort(key=lambda x: x['score'], reverse=True)
    
    # Add rank
    for i, student in enumerate(leaderboard_data):
        student['rank'] = i + 1
    
    return render_template('student/leaderboard.html', 
                         leaderboard=leaderboard_data,
                         department=current_user.department)
