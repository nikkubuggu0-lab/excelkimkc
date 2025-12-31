import pandas as pd
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import io
from datetime import datetime
import streamlit as st

UPLOAD_DIR = "uploads"
REPORTS_DIR = "reports"

# Create directories
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

def save_uploaded_file(uploaded_file):
    """Save uploaded file securely"""
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

def create_pdf_report(result):
    """Create professional PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("📊 AI Excel Report - Generated Automatically", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Summary
    summary_data = [
        ['Metric', 'Value'],
        ['Rows', result['summary']['rows']],
        ['Columns', result['summary']['columns']],
        ['Missing Fixed', result['summary']['missing']]
    ]
    summary_table = Table(summary_data)
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Insights
    story.append(Paragraph("💡 AI Insights", styles['Heading2']))
    for insight in result['insights'][:5]:
        p = Paragraph(f"• {insight}", styles['Normal'])
        story.append(p)
        story.append(Spacer(1, 6))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def get_user_usage(user_id):
    """Helper for main app"""
    from database import get_user
    user = get_user(user_id)
    return user['daily_usage'] if user else 0
