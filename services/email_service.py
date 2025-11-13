from flask_mail import Message
from extensions import mail

class EmailService:
    @staticmethod
    def send_test_report(user_email, user_name, report_data):
        """Send test report via email"""
        try:
            msg = Message(
                subject='Your Interview Test Report - Nutan AI Evaluation System',
                sender='noreply@nutan.edu',
                recipients=[user_email]
            )
            
            msg.html = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2563eb;">Interview Test Report</h2>
                    <p>Dear {user_name},</p>
                    <p>Thank you for completing the interview evaluation test. Here are your results:</p>
                    
                    <div style="background: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="margin-top: 0;">Overall Performance</h3>
                        <p><strong>Overall Score:</strong> {report_data.get('overall_score', 0):.2f}%</p>
                    </div>
                    
                    <div style="margin: 20px 0;">
                        <h3>Round-wise Scores:</h3>
                        <ul>
                            <li><strong>Aptitude Test:</strong> {report_data.get('aptitude_score', 'Not Attempted')}</li>
                            <li><strong>Technical/Coding Test:</strong> {report_data.get('technical_score', 'Not Attempted')}</li>
                            <li><strong>HR Interview:</strong> {report_data.get('interview_score', 'Not Attempted')}</li>
                        </ul>
                    </div>
                    
                    <div style="background: #dbeafe; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="margin-top: 0;">Placement Status</h3>
                        <p><strong>Status:</strong> {report_data.get('placement_status', 'Under Review')}</p>
                    </div>
                    
                    <p>For detailed analysis, please login to your dashboard.</p>
                    
                    <p style="margin-top: 30px;">Best regards,<br>
                    <strong>Nutan AI Evaluation Team</strong></p>
                </div>
            </body>
            </html>
            """
            
            mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    @staticmethod
    def send_welcome_email(user_email, user_name):
        """Send welcome email to new user"""
        try:
            msg = Message(
                subject='Welcome to Nutan AI Interview Evaluation System',
                sender='noreply@nutan.edu',
                recipients=[user_email]
            )
            
            msg.html = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2563eb;">Welcome to Nutan AI Evaluation System!</h2>
                    <p>Dear {user_name},</p>
                    <p>Your account has been successfully created. You can now access the interview evaluation system.</p>
                    
                    <div style="background: #f3f4f6; padding: 15px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="margin-top: 0;">What's Next?</h3>
                        <ol>
                            <li>Login to your dashboard</li>
                            <li>Complete your profile</li>
                            <li>Start with the Aptitude Test</li>
                            <li>Progress through all rounds</li>
                        </ol>
                    </div>
                    
                    <p>Good luck with your evaluation!</p>
                    
                    <p style="margin-top: 30px;">Best regards,<br>
                    <strong>Nutan AI Evaluation Team</strong></p>
                </div>
            </body>
            </html>
            """
            
            mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Error sending welcome email: {e}")
            return False
