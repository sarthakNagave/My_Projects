from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from extensions import db
from models import User, Admin
from config import Config

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if isinstance(current_user, Admin):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('student.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type', 'student')
        
        if user_type == 'admin':
            admin = Admin.query.filter_by(email=email).first()
            if admin and admin.check_password(password):
                # Store admin with prefix to differentiate
                admin.id = f'admin_{admin.id}'
                login_user(admin, remember=True)
                return redirect(url_for('admin.dashboard'))
            else:
                flash('Invalid admin credentials', 'error')
        else:
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user, remember=True)
                return redirect(url_for('student.dashboard'))
            else:
                flash('Invalid student credentials', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('student.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        mobile = request.form.get('mobile')
        prn = request.form.get('prn')
        division = request.form.get('division')
        batch = request.form.get('batch')
        college = request.form.get('college')
        department = request.form.get('department')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(prn=prn).first():
            flash('PRN already registered', 'error')
            return redirect(url_for('auth.register'))
        
        # Create new user
        user = User(
            name=name,
            email=email,
            mobile=mobile,
            prn=prn,
            division=division,
            batch=batch,
            college=college,
            department=department
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', 
                         colleges=Config.COLLEGES,
                         departments=Config.DEPARTMENTS)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))
