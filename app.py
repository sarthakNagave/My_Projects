import os
from flask import Flask, render_template, redirect, url_for
from flask_login import login_required, current_user
from config import Config
from extensions import db, login_manager, migrate, mail

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # Login manager configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Import models
    from models import User, Admin
    
    @login_manager.user_loader
    def load_user(user_id):
        # Check if it's a student or admin
        if user_id.startswith('admin_'):
            admin_id = int(user_id.replace('admin_', ''))
            return Admin.query.get(admin_id)
        else:
            return User.query.get(int(user_id))
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.aptitude import aptitude_bp
    from routes.coding import coding_bp
    from routes.non_technical import non_technical_bp
    from routes.interview import interview_bp
    from routes.admin import admin_bp
    from routes.api import api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(aptitude_bp, url_prefix='/aptitude')
    app.register_blueprint(coding_bp, url_prefix='/coding')
    app.register_blueprint(non_technical_bp, url_prefix='/non-technical')
    app.register_blueprint(interview_bp, url_prefix='/interview')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Home route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if isinstance(current_user, Admin):
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('student.dashboard'))
        return render_template('index.html')
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create admin accounts if they don't exist
        from models import Admin
        for email in Config.ADMIN_EMAILS:
            admin = Admin.query.filter_by(email=email).first()
            if not admin:
                admin = Admin(email=email, role='SUPER ADMIN')
                admin.set_password(Config.ADMIN_PASSWORD)
                db.session.add(admin)
        
        db.session.commit()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
