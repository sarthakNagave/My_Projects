from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO
from datetime import datetime

class PDFService:
    @staticmethod
    def generate_student_report(user, test_data):
        """Generate comprehensive PDF report for student"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1e40af'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        elements.append(Paragraph("Interview Evaluation Report", title_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Student Information
        elements.append(Paragraph("Student Information", heading_style))
        student_data = [
            ['Name:', user.name],
            ['PRN:', user.prn],
            ['Email:', user.email],
            ['College:', user.college],
            ['Department:', user.department],
            ['Division:', user.division],
            ['Batch:', user.batch],
            ['Report Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        student_table = Table(student_data, colWidths=[2*inch, 4*inch])
        student_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e5e7eb')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        elements.append(student_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Overall Performance
        elements.append(Paragraph("Overall Performance", heading_style))
        overall_score = test_data.get('overall_score', 0)
        performance_data = [
            ['Overall Score', f"{overall_score:.2f}%"],
            ['Placement Status', 'Ready' if overall_score >= 60 else 'Needs Improvement']
        ]
        
        performance_table = Table(performance_data, colWidths=[3*inch, 3*inch])
        performance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        elements.append(performance_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Round-wise Performance
        elements.append(Paragraph("Round-wise Performance", heading_style))
        
        rounds_data = [['Round', 'Score', 'Status']]
        
        # Aptitude
        apt_score = test_data.get('aptitude_score')
        if apt_score is not None:
            rounds_data.append(['Aptitude Test', f"{apt_score:.2f}%", 'Completed'])
        else:
            rounds_data.append(['Aptitude Test', 'N/A', 'Not Attempted'])
        
        # Technical/Coding
        tech_score = test_data.get('technical_score')
        if tech_score is not None:
            rounds_data.append(['Technical Test', f"{tech_score:.2f}%", 'Completed'])
        else:
            rounds_data.append(['Technical Test', 'N/A', 'Not Attempted'])
        
        # Interview
        interview_score = test_data.get('interview_score')
        if interview_score is not None:
            rounds_data.append(['HR Interview', f"{interview_score:.2f}%", 'Completed'])
        else:
            rounds_data.append(['HR Interview', 'N/A', 'Not Attempted'])
        
        rounds_table = Table(rounds_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
        rounds_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')])
        ]))
        elements.append(rounds_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Recommendations
        if test_data.get('recommendations'):
            elements.append(Paragraph("Recommendations", heading_style))
            recommendations_text = test_data.get('recommendations', 'Keep practicing and improving your skills.')
            elements.append(Paragraph(recommendations_text, styles['Normal']))
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
    
    @staticmethod
    def generate_batch_report(students_data, department, batch):
        """Generate batch-wise performance report"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        # Title
        elements.append(Paragraph(f"Batch Performance Report", title_style))
        elements.append(Paragraph(f"Department: {department} | Batch: {batch}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary table
        table_data = [['PRN', 'Name', 'Aptitude', 'Technical', 'Interview', 'Overall']]
        
        for student in students_data:
            table_data.append([
                student.get('prn', 'N/A'),
                student.get('name', 'N/A'),
                f"{student.get('aptitude_score', 0):.1f}",
                f"{student.get('technical_score', 0):.1f}",
                f"{student.get('interview_score', 0):.1f}",
                f"{student.get('overall_score', 0):.1f}"
            ])
        
        table = Table(table_data, colWidths=[1.2*inch, 1.8*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')])
        ]))
        elements.append(table)
        
        doc.build(elements)
        buffer.seek(0)
        return buffer
